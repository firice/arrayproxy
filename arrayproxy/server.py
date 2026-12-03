from __future__ import annotations

import asyncio
import contextlib
import logging
import signal

from . import http_proxy, socks5
from .config import Config
from .tunnel import TunnelClient
from .webui import Dashboard

log = logging.getLogger("arrayproxy.server")


class ProxyServer:
    def __init__(self, cfg: Config, client: TunnelClient):
        self.cfg = cfg
        self.client = client
        self._servers = []
        self._sem = asyncio.Semaphore(cfg.max_streams)
        self._stop = asyncio.Event()
        self.stats = client.stats
        self.dashboard: Dashboard | None = None
        self._bg: list[asyncio.Task] = []

    async def start(self) -> None:
        if self.cfg.socks5_enabled:
            s = await asyncio.start_server(
                self._guard(self._socks),
                self.cfg.listen_host,
                self.cfg.socks5_port,
                reuse_address=True,
                limit=1 << 20,
            )
            self._servers.append(s)
            log.info("SOCKS5 listening on %s:%d", self.cfg.listen_host, self.cfg.socks5_port)
        if self.cfg.http_enabled:
            s = await asyncio.start_server(
                self._guard(self._http),
                self.cfg.listen_host,
                self.cfg.http_port,
                reuse_address=True,
                limit=1 << 20,
            )
            self._servers.append(s)
            log.info("HTTP   listening on %s:%d", self.cfg.listen_host, self.cfg.http_port)
        if self.cfg.ui_enabled:
            self.dashboard = Dashboard(self.cfg, self.stats, self.client)
            await self.dashboard.start()

    def _guard(self, fn):
        async def runner(reader, writer):
            peer = writer.get_extra_info("peername")
            if self._sem.locked():
                log.warning("too many streams, rejecting %s", peer)
                self.stats.rejected += 1
                writer.close()
                return
            async with self._sem:
                try:
                    await fn(reader, writer)
                except Exception:
                    log.exception("connection handler crashed")
                finally:
                    with contextlib.suppress(ConnectionError, OSError):
                        writer.close()

        return runner

    async def _socks(self, reader, writer) -> None:
        self.stats.socks_conns += 1
        await socks5.handle(reader, writer, self.client, self.cfg.idle_timeout)

    async def _http(self, reader, writer) -> None:
        self.stats.http_conns += 1
        await http_proxy.handle(reader, writer, self.client, self.cfg.idle_timeout)

    async def serve_forever(self) -> None:
        await self.start()
        self._bg.append(asyncio.create_task(self.stats.run(), name="stats"))

        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            with contextlib.suppress(NotImplementedError, RuntimeError):
                loop.add_signal_handler(sig, self._stop.set)

        watcher = asyncio.create_task(self.client.wait_closed(), name="tunnel-watch")
        stopper = asyncio.create_task(self._stop.wait(), name="stop-watch")
        done, pending = await asyncio.wait({watcher, stopper}, return_when=asyncio.FIRST_COMPLETED)
        for t in pending:
            t.cancel()
        await self.shutdown()

    async def shutdown(self) -> None:
        log.info("shutting down")
        for s in self._servers:
            s.close()
        for s in self._servers:
            with contextlib.suppress(ConnectionError, OSError):
                await s.wait_closed()
        if self.dashboard:
            await self.dashboard.close()
        for t in self._bg:
            t.cancel()


async def run_demo(cfg: Config) -> int:
    from .demo import DemoClient, animate
    from .stats import Stats

    stats = Stats()
    client = DemoClient()
    dashboard = Dashboard(cfg, stats, client)
    dashboard.demo = True
    await dashboard.start()

    tasks = [
        asyncio.create_task(stats.run(), name="stats"),
        asyncio.create_task(animate(stats, client), name="demo"),
    ]

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        with contextlib.suppress(NotImplementedError, RuntimeError):
            loop.add_signal_handler(sig, stop.set)

    log.info("demo dashboard on http://%s:%d/", cfg.listen_host, cfg.ui_port)
    try:
        await stop.wait()
    finally:
        for task in tasks:
            task.cancel()
        await dashboard.close()
    return 0


async def run(cfg: Config) -> int:
    cfg.clientid = cfg.load_or_create_clientid()
    client = TunnelClient(cfg)
    await client.login()
    await client.open_tunnel()
    server = ProxyServer(cfg, client)
    try:
        await server.serve_forever()
    finally:
        await client.close()
    return 0
