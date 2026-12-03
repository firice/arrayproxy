from __future__ import annotations

import asyncio
import math
import random
import time
from dataclasses import dataclass, field

DESTINATIONS = [
    ("140.82.121.4", 443),
    ("151.101.1.140", 443),
    ("104.16.132.229", 443),
    ("142.250.185.78", 443),
    ("199.232.68.114", 443),
    ("203.0.113.24", 80),
]


@dataclass
class DemoStream:
    conn: int
    dst_ip: str
    dst_port: int
    opened: float = field(default_factory=time.time)
    bytes_up: int = 0
    bytes_down: int = 0

    def age(self) -> float:
        return time.time() - self.opened


class DemoClient:
    def __init__(self) -> None:
        self.streams: dict[int, DemoStream] = {}
        self._closed = asyncio.Event()

    async def wait_closed(self) -> None:
        await self._closed.wait()

    def close(self) -> None:
        self._closed.set()


async def animate(stats, client: DemoClient) -> None:
    stats.state = "connected"
    stats.gateway = "vpn.example.com:443"
    stats.tls = "TLS 1.3"
    stats.profile = "standard"
    stats.identity = "off (no device identity is transmitted)"
    stats.clientid = "9f2c41d8be07a3c6d15e8b4a70f29c31"

    rng = random.Random(20261201)
    phase = 0.0
    next_conn = 0x1001
    next_event = time.time() + 3.0

    now = time.time()
    for offset, (ip, port) in enumerate(DESTINATIONS[:4]):
        client.streams[next_conn] = DemoStream(next_conn, ip, port, opened=now - 12 - offset * 9)
        next_conn += 1
        stats.streams_opened += 1
        stats.socks_conns += 1

    while True:
        await asyncio.sleep(0.25)
        phase += 0.25

        carrier = 0.55 + 0.45 * math.sin(phase / 7.0) * math.sin(phase / 2.3)
        burst = 1.0 if math.sin(phase / 11.0) > 0.82 else 0.0
        down = max(0.0, (carrier * 380_000 + burst * 900_000 + rng.random() * 24_000)) * 0.25
        up = max(0.0, (carrier * 46_000 + rng.random() * 9_000)) * 0.25

        stats.bytes_down += int(down)
        stats.bytes_up += int(up)

        streams = list(client.streams.values())
        weights = [(stream, 1.0 + ((stream.conn * 37) % 100) / 62.0) for stream in streams]
        total = sum(weight for _, weight in weights) or 1.0
        for stream, weight in weights:
            share = weight / total
            stream.bytes_down += int(down * share * 1.6)
            stream.bytes_up += int(up * share * 1.6)

        if time.time() >= next_event:
            next_event = time.time() + rng.uniform(2.0, 6.0)
            if streams and (len(streams) > 4 or rng.random() < 0.5):
                victim = rng.choice(streams)
                client.streams.pop(victim.conn, None)
                stats.streams_closed += 1
            elif len(streams) < 7:
                ip, port = rng.choice(DESTINATIONS)
                client.streams[next_conn] = DemoStream(next_conn, ip, port)
                next_conn += 1
                stats.streams_opened += 1
                stats.socks_conns += 1
