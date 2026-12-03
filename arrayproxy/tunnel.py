from __future__ import annotations

import asyncio
import contextlib
import hashlib
import html
import ipaddress
import logging
import re
import socket
import ssl
import time
from dataclasses import dataclass, field
from urllib.parse import urlencode

from . import wire
from .config import Config
from .identity import Identity
from .stats import Stats

log = logging.getLogger("arrayproxy.tunnel")

USER_AGENT = "arrayproxy/1.0"

RE_REALM = re.compile(r'name\s*=\s*"realm"[^>]*value\s*=\s*"([^"]*)"', re.I)
RE_REALM_ALT = re.compile(r'value\s*=\s*"([^"]*)"[^>]*name\s*=\s*"realm"', re.I)
RE_CSRF = re.compile(r'name\s*=\s*"CSRF"[^>]*value\s*=\s*"([^"]*)"', re.I)
RE_CSRF_ALT = re.compile(r'value\s*=\s*"([^"]*)"[^>]*name\s*=\s*"CSRF"', re.I)
RE_ACTION = re.compile(r'<form[^>]*action\s*=\s*"([^"]*)"', re.I)
RE_METHOD_DEF = re.compile(r"_AN_aaa_defmethod_idx\s*=\s*(\d+)")
RE_AAA_METHODS = re.compile(r"_AN_aaa_method\s*=\s*new\s+Array\(([^)]*)\)")
RE_JSESSION = re.compile(r"JSESSIONID=([^;\s]+)")


class LoginError(Exception):
    pass


@dataclass
class GatewayPaths:
    prefix: str

    def url(self, path: str) -> str:
        return f"{self.prefix.rstrip('/')}/{path.lstrip('/')}"


@dataclass
class Stream:
    conn: int
    dst_ip: str
    dst_port: int
    queue: asyncio.Queue[bytes | None] = field(default_factory=asyncio.Queue)
    closed: bool = False
    created: float = field(default_factory=time.monotonic)
    last_rx: float = field(default_factory=time.monotonic)
    bytes_up: int = 0
    bytes_down: int = 0

    def age(self) -> float:
        return time.monotonic() - self.created

    def feed(self, data: bytes) -> None:
        if not self.closed:
            self.queue.put_nowait(data)

    def eof(self) -> None:
        if not self.closed:
            self.closed = True
            self.queue.put_nowait(None)


class TunnelClient:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.gw = GatewayPaths(cfg.proxy_prefix)
        self.profile = wire.Profile.by_name(cfg.profile)
        self.reader: asyncio.StreamReader | None = None
        self.writer: asyncio.StreamWriter | None = None
        self.cookies: dict[str, str] = {}
        self.streams: dict[int, Stream] = {}
        self._next_conn = 1
        self._write_lock = asyncio.Lock()
        self._reader_task: asyncio.Task | None = None
        self._ka_task: asyncio.Task | None = None
        self._closed = asyncio.Event()
        self.connected = asyncio.Event()
        self.stats = Stats()
        self.stats.gateway = f"{cfg.gateway_host}:{cfg.gateway_port}"
        self.stats.profile = cfg.profile
        self.stats.state = "connecting"
        self.identity = Identity.build(
            cfg.hwid_mode,
            cfg.clientid or "seed",
            mac=cfg.hwid_mac,
            template=cfg.hwid_template,
            hostname=cfg.hostname,
        )

    def _ssl_ctx(self) -> ssl.SSLContext:
        if not self.cfg.tls_verify:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            log.warning("TLS verification DISABLED -- do not do this on an untrusted network")
            return ctx
        ctx = ssl.create_default_context(cafile=self.cfg.tls_ca_file)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.check_hostname = True
        ctx.verify_mode = ssl.CERT_REQUIRED

        return ctx

    async def _pin_check(self) -> None:
        if not self.cfg.pin_sha256 or not self.writer:
            return
        der = self.writer.get_extra_info("ssl_object").getpeercert(binary_form=True)
        fp = hashlib.sha256(der).hexdigest()
        if fp != self.cfg.pin_sha256:
            raise LoginError(
                f"certificate pin mismatch: expected {self.cfg.pin_sha256[:16]}..., got {fp[:16]}..."
            )
        log.info("certificate pin OK (%s...)", fp[:16])

    def cookie_header(self) -> str:
        return "; ".join(f"{k}={v}" for k, v in self.cookies.items())

    def _absorb_cookies(self, headers) -> None:
        for raw in headers.get_all("Set-Cookie") or []:
            m = re.match(r"\s*([A-Za-z0-9_.-]+)=([^;]*)", raw)
            if not m:
                continue
            name, val = m.group(1), m.group(2).strip()
            if val:
                self.cookies[name] = val

    async def _open(self):
        host, port = self.cfg.gateway_host, self.cfg.gateway_port
        log.info("connecting to %s:%d", host, port)
        self.reader, self.writer = await asyncio.wait_for(
            asyncio.open_connection(
                host=host,
                port=port,
                ssl=self._ssl_ctx(),
                server_hostname=host if self.cfg.tls_verify else None,
            ),
            timeout=self.cfg.connect_timeout,
        )
        await self._pin_check()
        version = self.writer.get_extra_info("ssl_object").version()
        self.stats.tls = version
        log.info("TLS established: %s", version)

    async def _request(
        self,
        method: str,
        path: str,
        body: str | None = None,
        extra: dict[str, str] | None = None,
        want_status: bool = False,
    ):
        if not self.writer:
            raise LoginError("not connected")
        lines = [
            f"{method} {self.gw.url(path)} HTTP/1.1",
            f"Host: {self.cfg.gateway_host}",
            f"User-Agent: {USER_AGENT}",
            "Accept: */*",
            "Connection: keep-alive",
        ]
        if self.cookies:
            lines.append(f"Cookie: {self.cookie_header()}")
        if body is not None:
            raw = body.encode()
            lines.append("Content-Type: application/x-www-form-urlencoded")
            lines.append(f"Content-Length: {len(raw)}")
        for k, v in (extra or {}).items():
            lines.append(f"{k}: {v}")
        head = ("\r\n".join(lines) + "\r\n\r\n").encode()
        self.writer.write(head + (body.encode() if body else b""))
        await self.writer.drain()
        return await self._read_response()

    async def _read_response(self):
        status_line = await self.reader.readuntil(b"\r\n")
        parts = status_line.decode("latin-1").split(" ", 2)
        if len(parts) < 2:
            raise LoginError(f"bad status line: {status_line!r}")
        status = int(parts[1])
        headers = await self._read_headers_raw()
        length = 0
        if headers.get("transfer-encoding", "").lower() == "chunked":
            body = await self._read_chunked()
        else:
            try:
                length = int(headers.get("content-length", "0") or 0)
            except ValueError:
                length = 0
            body = await self.reader.readexactly(length) if length else b""
        return status, headers, body

    async def _read_headers_raw(self):
        class H(dict):
            def get_all(self, name):
                return self._all.get(name.lower(), [])

            _all: dict[str, list]

        h = H()
        h._all = {}
        while True:
            line = await self.reader.readuntil(b"\r\n")
            if line in (b"\r\n", b"\n"):
                break
            k, _, v = line.decode("latin-1").partition(":")
            k, v = k.strip().lower(), v.strip()
            h._all.setdefault(k, []).append(v)
            h[k] = v
        self._absorb_cookies(h)
        return h

    async def _read_chunked(self) -> bytes:
        out = bytearray()
        while True:
            size_line = await self.reader.readuntil(b"\r\n")
            size = int(size_line.split(b";")[0].strip() or b"0", 16)
            if size == 0:
                await self.reader.readuntil(b"\r\n")
                break
            out += await self.reader.readexactly(size)
            await self.reader.readexactly(2)
        return bytes(out)

    async def login(self) -> None:
        await self._open()

        status, headers, body = await self._request("GET", "login")
        text = body.decode("utf-8", "replace")

        realm = ""
        csrf = ""
        for rx in (RE_REALM, RE_REALM_ALT):
            m = rx.search(text)
            if m:
                realm = html.unescape(m.group(1))
                break
        for rx in (RE_CSRF, RE_CSRF_ALT):
            m = rx.search(text)
            if m:
                csrf = html.unescape(m.group(1))
                break
        method = "default"
        m = RE_METHOD_DEF.search(text)
        if m:
            method = m.group(1)

        log.info(
            "login form: status=%d realm=%r csrf=%s method=%s",
            status,
            realm,
            "yes" if csrf else "no",
            method,
        )

        if method == "default":
            try:
                st, _, js = await self._request("GET", "an_login.js")
                if st == 200:
                    m = RE_AAA_METHODS.search(js.decode("utf-8", "replace"))
                    if m:
                        first = m.group(1).split(",")[0].strip().strip("\"'")
                        if first:
                            method = first
            except (asyncio.IncompleteReadError, LoginError):
                pass

        form = {
            "uname": self.cfg.username,
            "pwd": self.cfg.password,
            "pwd1": "",
            "pwd2": "",
            "CSRF": csrf,
            "method": method,
            "realm": realm,
            "submitbutton": "Sign In",
            "tzHolder": "GMT0",
            "signIn": "Sign in",
        }
        extra_fields = self.identity.login_fields()
        if extra_fields:
            log.warning("device identity synthesis is ON (%s)", self.identity.summary())
            form.update(extra_fields)
        status, headers, body = await self._request("POST", "login", body=urlencode(form))
        log.info("login POST -> %d", status)
        if status >= 400:
            raise LoginError(f"login rejected with HTTP {status}")
        if status in (200,):
            low = body.decode("utf-8", "replace").lower()
            if "invalid" in low or "failed" in low:
                raise LoginError("login rejected (page mentions failure)")
        if not any(k.upper() == "JSESSIONID" for k in self.cookies):
            log.warning("no JSESSIONID cookie after login; tunnel may still work")

    async def open_tunnel(self) -> None:
        if not self.writer:
            raise LoginError("not logged in")
        host_hdr = self.cfg.gateway_host
        if self.cfg.gateway_port != 443:
            host_hdr += f":{self.cfg.gateway_port}"
        lines = [
            f"GET {self.gw.url('vpntunnel')} HTTP/1.1",
            f"Host: {host_hdr}",
        ]
        if self.cookies:
            lines.append(f"Cookie: {self.cookie_header()}")
        lines += [
            "appid: VPN",
            f"clientid: {self.cfg.clientid}",
            "User-Agent: " + USER_AGENT,
        ]
        req = ("\r\n".join(lines) + "\r\n\r\n").encode()
        self.writer.write(req)
        await self.writer.drain()
        status, headers, _ = await self._read_response()
        if status in (301, 302):
            raise LoginError(
                f"tunnel redirected ({status}); the gateway wants a different auth flow"
            )
        if status != 200:
            raise LoginError(f"tunnel open failed: HTTP {status}")

        log.info("tunnel established")
        self.stats.state = "connected"
        self.stats.identity = self.identity.summary().split(":")[0]
        self.stats.clientid = self.cfg.clientid
        self.connected.set()
        self._reader_task = asyncio.create_task(self._read_loop(), name="tunnel-rx")
        if self.cfg.keepalive_every > 0:
            self.profile.keepalive_every = self.cfg.keepalive_every
            self._ka_task = asyncio.create_task(self._keepalive_loop(), name="tunnel-ka")

    def _alloc_conn(self) -> int:
        for _ in range(0xFFFF):
            cid = self._next_conn
            self._next_conn = 1 if cid >= 0xFFFF else cid + 1
            if cid not in self.streams and cid != 0:
                return cid
        raise RuntimeError("no free connection ids")

    async def _send(
        self, action: int, conn: int = 0, payload: bytes = b"", addr: int = 0, port: int = 0
    ) -> None:
        if not self.writer or self.writer.is_closing():
            raise ConnectionError("tunnel closed")
        frame = wire.frame(action, conn=conn, payload=payload, addr=addr, port=port)
        async with self._write_lock:
            self.writer.write(frame)
            await self.writer.drain()

    async def open_stream(self, host: str, port: int, timeout: float) -> Stream:
        ip = await self._resolve(host, timeout)
        cid = self._alloc_conn()
        st = Stream(conn=cid, dst_ip=ip, dst_port=port)
        self.streams[cid] = st
        self.stats.streams_opened += 1
        await self._send(self.profile.open_action, conn=cid, addr=wire.ip_to_int(ip), port=port)
        log.debug("stream %d -> %s:%d", cid, ip, port)
        return st

    async def close_stream(self, st: Stream) -> None:
        if self.streams.pop(st.conn, None) is None:
            return
        self.stats.streams_closed += 1
        st.eof()
        with contextlib.suppress(ConnectionError, OSError):
            await self._send(self.profile.close_action, conn=st.conn)

    async def stream_write(self, st: Stream, data: bytes) -> None:

        for off in range(0, len(data), wire.MAX_PAYLOAD):
            chunk = data[off : off + wire.MAX_PAYLOAD]
            await self._send(self.profile.data_action, conn=st.conn, payload=chunk)
            st.bytes_up += len(chunk)
            self.stats.bytes_up += len(chunk)
            st.last_rx = time.monotonic()

    async def _resolve(self, host: str, timeout: float) -> str:
        try:
            ipaddress.IPv4Address(host)
            return host
        except ValueError:
            pass
        if not self.cfg.resolve_locally:
            raise LoginError("remote DNS is not supported by the AG L4 tunnel")
        loop = asyncio.get_running_loop()
        infos = await asyncio.wait_for(
            loop.getaddrinfo(host, None, family=socket.AF_INET, type=socket.SOCK_STREAM),
            timeout=timeout,
        )
        if not infos:
            raise LoginError(f"cannot resolve {host}")
        return infos[0][4][0]

    async def _read_loop(self) -> None:
        p = self.profile
        try:
            while True:
                hdr_raw = await self.reader.readexactly(wire.HEADER_LEN)
                hdr = wire.Header.decode(hdr_raw)
                payload = await self.reader.readexactly(hdr.length) if hdr.length else b""
                if self.cfg.log_frames:
                    log.debug("rx action=%d conn=%d len=%d", hdr.action, hdr.conn, hdr.length)
                if hdr.action in p.s2c_data or hdr.action == p.s2c_connected:
                    st = self.streams.get(hdr.conn)
                    if st is None:
                        log.debug("frame for unknown conn %d dropped", hdr.conn)
                        continue
                    st.last_rx = time.monotonic()
                    if payload:
                        st.bytes_down += len(payload)
                        self.stats.bytes_down += len(payload)
                        st.feed(payload)
                elif hdr.action == p.s2c_keepalive:
                    pass
                elif hdr.action == p.s2c_info:
                    log.debug("gateway info: %d bytes", hdr.length)
                elif hdr.action in p.s2c_killed:
                    log.warning("gateway closed the tunnel (action %d)", hdr.action)
                    self.stats.state = "closed"
                    self.stats.fail(f"gateway closed the tunnel (action {hdr.action})")
                    break
                else:
                    log.debug("unhandled action %d", hdr.action)
        except (asyncio.IncompleteReadError, ConnectionError, OSError) as exc:
            if not self._closed.is_set():
                log.warning("tunnel read ended: %s", type(exc).__name__)
                self.stats.state = "closed"
                self.stats.fail("tunnel read ended: " + type(exc).__name__)
        finally:
            for st in list(self.streams.values()):
                st.eof()
            self.streams.clear()
            self._closed.set()

    async def _keepalive_loop(self) -> None:
        try:
            while not self._closed.is_set():
                await asyncio.sleep(self.profile.keepalive_every)

                await self._send(self.profile.data_action, conn=0)
        except (ConnectionError, asyncio.CancelledError):
            pass

    async def close(self) -> None:
        self._closed.set()
        for t in (self._reader_task, self._ka_task):
            if t:
                t.cancel()
        if self.writer:
            try:
                self.writer.close()
                await self.writer.wait_closed()
            except (ConnectionError, OSError):
                pass

    async def wait_closed(self) -> None:
        await self._closed.wait()
