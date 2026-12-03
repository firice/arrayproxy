from __future__ import annotations

import asyncio
import contextlib
import logging
import re
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

if TYPE_CHECKING:
    from .tunnel import TunnelClient

log = logging.getLogger("arrayproxy.http")

MAX_HEAD = 64 * 1024
RE_REQUEST_LINE = re.compile(rb"^([A-Z]+)\s+(\S+)\s+HTTP/(\d\.\d)\r?$")


class _Head:
    __slots__ = ("method", "target", "version", "headers", "raw", "leftover")

    def __init__(
        self, method: str, target: str, version: str, headers, raw: bytes, leftover: bytes = b""
    ):
        self.method = method
        self.target = target
        self.version = version
        self.headers = headers
        self.raw = raw
        self.leftover = leftover


async def _read_head(reader: asyncio.StreamReader) -> _Head:
    buf = bytearray()
    while b"\r\n\r\n" not in buf:
        if len(buf) > MAX_HEAD:
            raise ValueError("request head too large")
        chunk = await reader.read(4096)
        if not chunk:
            raise ConnectionError("client closed before head")
        buf += chunk
    head, _, rest = bytes(buf).partition(b"\r\n\r\n")
    lines = head.split(b"\r\n")
    m = RE_REQUEST_LINE.match(lines[0])
    if not m:
        raise ValueError("bad request line")
    method = m.group(1).decode("ascii", "replace")
    target = m.group(2).decode("latin-1")
    version = m.group(3).decode("ascii", "replace")
    headers = {}
    for ln in lines[1:]:
        k, _, v = ln.partition(b":")
        headers[k.strip().lower().decode("latin-1")] = v.strip().decode("latin-1")
    return _Head(method, target, version, headers, head, rest)


def _strip_proxy_headers(head: bytes) -> bytes:
    out = [head.split(b"\r\n")[0]]
    for ln in head.split(b"\r\n")[1:]:
        low = ln.lower()
        if low.startswith(b"proxy-authorization:") or low.startswith(b"proxy-connection:"):
            continue
        out.append(ln)
    return b"\r\n".join(out) + b"\r\n"


async def handle(reader, writer, tunnel: TunnelClient, idle_timeout: float) -> None:
    try:
        head = await asyncio.wait_for(_read_head(reader), timeout=idle_timeout)
    except (TimeoutError, asyncio.IncompleteReadError, ConnectionError, OSError, ValueError):
        writer.close()
        return

    if head.method == "CONNECT":
        await _do_connect(reader, writer, tunnel, head, idle_timeout)
    else:
        await _do_forward(reader, writer, tunnel, head, idle_timeout)


async def _do_connect(reader, writer, tunnel, head: _Head, idle_timeout: float) -> None:
    host, _, port_s = head.target.rpartition(":")
    if not host:
        host, port_s = head.target, "443"
    try:
        port = int(port_s)
    except ValueError:
        writer.write(b"HTTP/1.1 400 Bad Request\r\n\r\n")
        await writer.drain()
        writer.close()
        return
    try:
        st = await tunnel.open_stream(host, port, timeout=idle_timeout)
    except Exception:
        log.warning("CONNECT %s:%d failed", host, port)
        writer.write(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
        with contextlib.suppress(ConnectionError, OSError):
            await writer.drain()
        writer.close()
        return
    writer.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
    await writer.drain()
    log.info("CONNECT %s:%d -> stream %d", host, port, st.conn)

    async def up():
        while True:
            d = await reader.read(65536)
            if not d:
                break
            await tunnel.stream_write(st, d)

    async def down():
        while True:
            d = await st.queue.get()
            if d is None:
                break
            writer.write(d)
            await writer.drain()

    if head.leftover:
        await tunnel.stream_write(st, head.leftover)

    t1, t2 = asyncio.create_task(up()), asyncio.create_task(down())
    try:
        done, pending = await asyncio.wait({t1, t2}, return_when=asyncio.FIRST_COMPLETED)
        for t in pending:
            t.cancel()
    finally:
        await tunnel.close_stream(st)
        writer.close()


async def _do_forward(reader, writer, tunnel, head: _Head, idle_timeout: float) -> None:
    parts = urlsplit(head.target)
    host, port = parts.hostname, parts.port or 80
    if not host:
        writer.write(b"HTTP/1.1 400 Bad Request\r\n\r\n")
        await writer.drain()
        writer.close()
        return
    path = parts.path or "/"
    if parts.query:
        path += "?" + parts.query

    lines = _strip_proxy_headers(head.raw).split(b"\r\n")
    lines[0] = f"{head.method} {path} HTTP/{head.version}".encode()
    lines = [ln for ln in lines if not ln.lower().startswith(b"connection:")] + [
        b"Connection: close"
    ]

    try:
        st = await tunnel.open_stream(host, port, timeout=idle_timeout)
    except Exception:
        log.warning("forward %s:%d failed", host, port)
        writer.write(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
        with contextlib.suppress(ConnectionError, OSError):
            await writer.drain()
        writer.close()
        return

    await tunnel.stream_write(st, b"\r\n".join(lines) + b"\r\n\r\n")

    body_len = int(head.headers.get("content-length", "0") or 0)
    already = head.leftover
    if already:
        await tunnel.stream_write(st, already)
        body_len -= len(already)
    if body_len > 0:
        await tunnel.stream_write(st, await reader.readexactly(body_len))

    try:
        while True:
            item = await st.queue.get()
            if item is None:
                break
            writer.write(item)
            await writer.drain()
    finally:
        await tunnel.close_stream(st)
        writer.close()
