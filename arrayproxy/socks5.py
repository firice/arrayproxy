from __future__ import annotations

import asyncio
import contextlib
import ipaddress
import logging
import struct
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .tunnel import TunnelClient

log = logging.getLogger("arrayproxy.socks5")

SOCKS_VERSION = 5
CMD_CONNECT = 1
ATYP_IPV4 = 1
ATYP_DOMAIN = 3
ATYP_IPV6 = 4

REP_OK = 0x00
REP_FAIL = 0x01
REP_NOT_ALLOWED = 0x02
REP_HOST_UNREACH = 0x04
REP_CMD_UNSUPPORTED = 0x07
REP_ATYP_UNSUPPORTED = 0x08


async def _reply(writer, rep: int) -> None:

    writer.write(struct.pack("!BBBB", SOCKS_VERSION, rep, 0, ATYP_IPV4) + b"\x00" * 6)
    with contextlib.suppress(ConnectionError, OSError):
        await writer.drain()


async def handle(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
    tunnel: TunnelClient,
    idle_timeout: float,
) -> None:
    peer = writer.get_extra_info("peername")
    try:
        ver, nmethods = await reader.readexactly(2)
        if ver != SOCKS_VERSION:
            return
        methods = await reader.readexactly(nmethods)
        if 0x00 not in methods:
            await _reply(writer, REP_NOT_ALLOWED)
            return
        writer.write(b"\x05\x00")
        await writer.drain()

        ver, cmd, _rsvd, atyp = await reader.readexactly(4)
        if ver != SOCKS_VERSION:
            return
        if cmd != CMD_CONNECT:
            await _reply(writer, REP_CMD_UNSUPPORTED)
            return
        if atyp == ATYP_IPV4:
            host = str(ipaddress.IPv4Address(await reader.readexactly(4)))
        elif atyp == ATYP_DOMAIN:
            (n,) = struct.unpack("!B", await reader.readexactly(1))
            host = (await reader.readexactly(n)).decode("idna")
        elif atyp == ATYP_IPV6:
            host = str(ipaddress.IPv6Address(await reader.readexactly(16)))
        else:
            await _reply(writer, REP_ATYP_UNSUPPORTED)
            return
        (port,) = struct.unpack("!H", await reader.readexactly(2))

        await _bridge(reader, writer, tunnel, host, port, idle_timeout)
    except (asyncio.IncompleteReadError, ConnectionError, OSError):
        pass
    except Exception:
        log.exception("socks5 handler failed for %s", peer)
    finally:
        _safe_close(writer)


def _safe_close(writer) -> None:
    with contextlib.suppress(ConnectionError, OSError):
        writer.close()


async def _bridge(
    reader, writer, tunnel: TunnelClient, host: str, port: int, idle_timeout: float
) -> None:
    st = await tunnel.open_stream(host, port, timeout=idle_timeout)
    await _reply(writer, REP_OK)
    log.info("CONNECT %s:%d -> stream %d", host, port, st.conn)

    async def pump_up() -> None:
        while True:
            data = await reader.read(65536)
            if not data:
                break
            await tunnel.stream_write(st, data)

    async def pump_down() -> None:
        while True:
            item = await st.queue.get()
            if item is None:
                break
            writer.write(item)
            await writer.drain()

    up = asyncio.create_task(pump_up())
    down = asyncio.create_task(pump_down())
    try:
        done, pending = await asyncio.wait({up, down}, return_when=asyncio.FIRST_COMPLETED)
        for t in pending:
            t.cancel()
    finally:
        await tunnel.close_stream(st)
