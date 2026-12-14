from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import secrets
import urllib.parse
from http.cookies import SimpleCookie
from typing import TYPE_CHECKING

from . import __version__
from .logring import LogRing
from .ui_assets import INDEX_HTML

if TYPE_CHECKING:
    from .config import Config
    from .stats import Stats
    from .tunnel import TunnelClient

log = logging.getLogger("arrayproxy.ui")

COOKIE_NAME = "ap_token"

REASONS = {
    200: "OK",
    204: "No Content",
    303: "See Other",
    400: "Bad Request",
    401: "Unauthorized",
    404: "Not Found",
    405: "Method Not Allowed",
    431: "Request Header Fields Too Large",
    500: "Internal Server Error",
}

CSP = (
    "default-src 'none'; "
    "style-src 'unsafe-inline'; "
    "script-src 'unsafe-inline'; "
    "img-src data:; "
    "connect-src 'self'; "
    "base-uri 'none'; "
    "form-action 'none'; "
    "frame-ancestors 'none'"
)
MAX_HEAD = 16 * 1024


def _same(given: str, expected: str) -> bool:
    return secrets.compare_digest(given.encode("utf-8", "replace"), expected.encode("utf-8"))


def _cookie(header: str, name: str) -> str:
    jar = SimpleCookie()
    with contextlib.suppress(Exception):
        jar.load(header or "")
    morsel = jar.get(name)
    return morsel.value if morsel else ""


def _without_token(target: str) -> str:
    parts = urllib.parse.urlsplit(target)
    keep = [
        (k, v)
        for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
        if k != "token"
    ]
    return urllib.parse.urlunsplit(("", "", parts.path or "/", urllib.parse.urlencode(keep), ""))


class Dashboard:
    def __init__(self, cfg: Config, stats: Stats, client: TunnelClient):
        self.cfg = cfg
        self.stats = stats
        self.client = client
        self.demo = False
        self.logring = LogRing()
        self.logring.attach(level=logging.INFO)
        self._server: asyncio.AbstractServer | None = None

    async def start(self) -> None:
        self._server = await asyncio.start_server(
            self._handle,
            self.cfg.listen_host,
            self.cfg.ui_port,
            reuse_address=True,
            limit=MAX_HEAD,
        )
        log.info("dashboard on http://%s:%d", self.cfg.listen_host, self.cfg.ui_port)

    async def close(self) -> None:
        if self._server:
            self._server.close()
            with contextlib.suppress(ConnectionError, OSError):
                await self._server.wait_closed()

    def _authorised(self, headers: dict) -> bool:
        want = self.cfg.ui_token
        if not want:
            return True
        auth = headers.get("authorization", "")
        if auth.startswith("Bearer ") and _same(auth[7:].strip(), want):
            return True
        return _same(_cookie(headers.get("cookie", ""), COOKIE_NAME), want)

    def _active(self) -> list[dict]:
        out = []
        for st in list(self.client.streams.values()):
            out.append(
                {
                    "conn": st.conn,
                    "dest": f"{st.dst_ip}:{st.dst_port}",
                    "age": round(st.age(), 1),
                    "up": st.bytes_up,
                    "down": st.bytes_down,
                }
            )
        out.sort(key=lambda a: a["conn"])
        return out

    def _status(self) -> bytes:
        payload = self.stats.snapshot(self._active())

        payload["listeners"] = {
            "socks5": self.cfg.socks5_port if self.cfg.socks5_enabled else 0,
            "http": self.cfg.http_port if self.cfg.http_enabled else 0,
        }
        return json.dumps(payload).encode("utf-8")

    def _meta(self) -> bytes:
        meta = {
            "version": __version__,
            "profile": self.cfg.profile,
            "uptime": self.stats.snapshot([])["uptime"],
            "demo": self.demo,
        }
        return json.dumps(meta).encode("utf-8")

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            await self._serve(reader, writer)
        except (ConnectionError, OSError):
            pass
        except Exception:
            log.exception("dashboard request failed")
            with contextlib.suppress(Exception):
                await self._send(writer, 500, "text/plain", b"internal error\n")
        finally:
            with contextlib.suppress(ConnectionError, OSError):
                writer.close()

    async def _serve(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), timeout=10)
        except asyncio.LimitOverrunError:
            await self._send(writer, 431, "text/plain", b"request headers too large\n")
            return
        except (TimeoutError, asyncio.IncompleteReadError, ConnectionError, OSError):
            return

        try:
            lines = head.decode("latin-1").split("\r\n")
            method, target, _ = lines[0].split(" ", 2)
        except ValueError:
            await self._send(writer, 400, "text/plain", b"bad request\n")
            return

        headers = {}
        for ln in lines[1:]:
            key, _, val = ln.partition(":")
            if key:
                headers[key.strip().lower()] = val.strip()

        parsed = urllib.parse.urlsplit(target)
        path = parsed.path or "/"
        query = urllib.parse.parse_qs(parsed.query)

        query_token = query.get("token", [""])[0]
        exchanged = bool(self.cfg.ui_token) and _same(query_token, self.cfg.ui_token)
        cookie = ""
        if exchanged:
            cookie = f"{COOKIE_NAME}={self.cfg.ui_token}; HttpOnly; SameSite=Strict; Path=/"

        if not exchanged and not self._authorised(headers):
            await self._send(writer, 401, "application/json", b'{"error":"unauthorised"}')
            return

        if method != "GET":
            await self._send(writer, 405, "text/plain", b"method not allowed\n")
            return

        if exchanged:
            await self._send(
                writer, 303, "text/plain", b"", cookie=cookie, location=_without_token(target)
            )
            return

        if path in ("/", "/index.html"):
            await self._send(writer, 200, "text/html; charset=utf-8", INDEX_HTML.encode("utf-8"))
        elif path == "/api/status":
            await self._send(writer, 200, "application/json", self._status())
        elif path == "/api/meta":
            await self._send(writer, 200, "application/json", self._meta())
        elif path == "/api/logs":
            try:
                after = max(0, int(query.get("after", ["0"])[0]))
            except ValueError:
                after = 0
            body = json.dumps(self.logring.since(after)).encode("utf-8")
            await self._send(writer, 200, "application/json", body)
        elif path == "/healthz":
            await self._send(writer, 200, "text/plain", b"ok")
        elif path == "/favicon.ico":
            await self._send(writer, 204, "text/plain", b"")
        else:
            await self._send(writer, 404, "text/plain", b"not found\n")

    async def _send(
        self,
        writer: asyncio.StreamWriter,
        status: int,
        ctype: str,
        body: bytes,
        cookie: str = "",
        location: str = "",
    ) -> None:
        head = [
            f"HTTP/1.1 {status} {REASONS.get(status, 'OK')}",
            "Content-Type: " + ctype,
            "Content-Length: " + str(len(body)),
            "Cache-Control: no-store",
            "X-Content-Type-Options: nosniff",
            "X-Frame-Options: DENY",
            "Referrer-Policy: no-referrer",
            "Content-Security-Policy: " + CSP,
            "Connection: close",
        ]
        if cookie:
            head.append("Set-Cookie: " + cookie)
        if location:
            head.append("Location: " + location)
        try:
            writer.write(("\r\n".join(head) + "\r\n\r\n").encode() + body)
            await writer.drain()
        except (ConnectionError, OSError):
            pass
        finally:
            with contextlib.suppress(ConnectionError, OSError):
                writer.close()
