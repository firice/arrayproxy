from __future__ import annotations

import collections
import logging
import time

CAPACITY = 240
MAX_MESSAGE = 500


class LogRing(logging.Handler):
    def __init__(self, capacity: int = CAPACITY) -> None:
        super().__init__()
        self._lines: collections.deque[dict] = collections.deque(maxlen=capacity)
        self._seq = 0

    def emit(self, record: logging.LogRecord) -> None:
        try:
            message = record.getMessage()
        except Exception:
            message = str(record.msg)
        self._seq += 1
        self._lines.append(
            {
                "seq": self._seq,
                "t": time.strftime("%H:%M:%S", time.localtime(record.created)),
                "level": record.levelname,
                "m": message[:MAX_MESSAGE],
            }
        )

    def since(self, after: int = 0) -> dict:
        return {
            "seq": self._seq,
            "lines": [line for line in self._lines if line["seq"] > after],
        }

    def attach(self, logger: logging.Logger | None = None, level: int = logging.INFO) -> None:
        self.setLevel(level)
        (logger or logging.getLogger("arrayproxy")).addHandler(self)
