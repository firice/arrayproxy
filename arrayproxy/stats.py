from __future__ import annotations

import asyncio
import collections
import time
from dataclasses import dataclass, field

SAMPLES = 60


@dataclass
class Stats:
    started: float = field(default_factory=time.time)
    streams_opened: int = 0
    streams_closed: int = 0
    bytes_up: int = 0
    bytes_down: int = 0
    socks_conns: int = 0
    http_conns: int = 0
    rejected: int = 0
    errors: int = 0
    last_error: str = ""
    state: str = "starting"
    gateway: str = ""
    profile: str = ""
    identity: str = "off"
    tls: str = ""
    clientid: str = ""

    _up_hist: collections.deque = field(
        default_factory=lambda: collections.deque(maxlen=SAMPLES), init=False
    )
    _down_hist: collections.deque = field(
        default_factory=lambda: collections.deque(maxlen=SAMPLES), init=False
    )
    _last_up: int = field(default=0, init=False)
    _last_down: int = field(default=0, init=False)

    def tick(self) -> None:
        up = self.bytes_up - self._last_up
        down = self.bytes_down - self._last_down
        self._last_up, self._last_down = self.bytes_up, self.bytes_down
        self._up_hist.append(max(0, up))
        self._down_hist.append(max(0, down))

    async def run(self) -> None:
        try:
            while True:
                await asyncio.sleep(1.0)
                self.tick()
        except asyncio.CancelledError:
            pass

    def fail(self, message: str) -> None:
        self.errors += 1
        self.last_error = message[:200]

    def snapshot(self, streams: list[dict] | None = None) -> dict:
        now = time.time()
        up_hist = list(self._up_hist)
        down_hist = list(self._down_hist)
        return {
            "state": self.state,
            "gateway": self.gateway,
            "profile": self.profile,
            "tls": self.tls,
            "identity": self.identity,
            "clientid": self.clientid,
            "uptime": round(now - self.started, 1),
            "streams": {
                "open": self.streams_opened - self.streams_closed,
                "opened": self.streams_opened,
                "closed": self.streams_closed,
            },
            "bytes": {"up": self.bytes_up, "down": self.bytes_down},
            "conns": {
                "socks5": self.socks_conns,
                "http": self.http_conns,
                "rejected": self.rejected,
            },
            "errors": {"count": self.errors, "last": self.last_error},
            "rate": {
                "up": up_hist[-1] if up_hist else 0,
                "down": down_hist[-1] if down_hist else 0,
                "up_hist": up_hist,
                "down_hist": down_hist,
            },
            "active": streams or [],
            "now": round(now, 1),
        }
