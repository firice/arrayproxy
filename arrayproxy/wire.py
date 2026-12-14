from __future__ import annotations

import ipaddress
import struct
from dataclasses import dataclass

HEADER_LEN = 16
MAX_PAYLOAD = 0x10000

A_S2C_CONNECTED = 5
A_S2C_DATA = 6
A_S2C_DATA2 = 7
A_S2C_TIMEOUT = 11
A_S2C_INVALID = 12
A_S2C_KEEPALIVE = 13
A_S2C_INFO = 31
A_S2C_KILLED = 92

A_C2S_OPEN = 9
A_C2S_CLOSE = 8
A_C2S_DATA = 10

HDR_FMT = "!BBHIHHI"
assert struct.calcsize(HDR_FMT) == HEADER_LEN


@dataclass(frozen=True)
class Header:
    action: int
    addr: int = 0
    port: int = 0
    conn: int = 0
    length: int = 0
    flags: int = 0
    reserved: int = 0

    def encode(self) -> bytes:
        if not 0 <= self.conn <= 0xFFFF:
            raise ValueError("conn id out of range")
        if not 0 <= self.length <= MAX_PAYLOAD:
            raise ValueError("payload too large")
        return struct.pack(
            HDR_FMT,
            self.action,
            self.flags,
            self.reserved,
            self.addr,
            self.port,
            self.conn,
            self.length,
        )

    @classmethod
    def decode(cls, buf: bytes) -> Header:
        if len(buf) != HEADER_LEN:
            raise ValueError(f"short header: {len(buf)}")
        a, f, r, addr, port, conn, ln = struct.unpack(HDR_FMT, buf)
        if ln > MAX_PAYLOAD:
            raise ValueError(f"payload length {ln} exceeds {MAX_PAYLOAD}")
        return cls(action=a, addr=addr, port=port, conn=conn, length=ln, flags=f, reserved=r)

    def addr_str(self) -> str:
        return str(ipaddress.IPv4Address(self.addr))


def ip_to_int(ip: str) -> int:
    return int(ipaddress.IPv4Address(ip))


def frame(action: int, conn: int = 0, payload: bytes = b"", addr: int = 0, port: int = 0) -> bytes:
    hdr = Header(action=action, addr=addr, port=port, conn=conn, length=len(payload))
    return hdr.encode() + payload


class ProtocolError(Exception):
    pass


@dataclass
class Profile:
    name: str = "standard"
    open_action: int = A_C2S_OPEN
    close_action: int = A_C2S_CLOSE
    data_action: int = A_C2S_DATA
    s2c_connected: int = A_S2C_CONNECTED
    s2c_data: tuple = (A_S2C_DATA, A_S2C_DATA2)
    s2c_keepalive: int = A_S2C_KEEPALIVE
    s2c_killed: tuple = (A_S2C_INVALID, A_S2C_TIMEOUT, A_S2C_KILLED)
    s2c_info: int = A_S2C_INFO
    keepalive_every: float = 30.0

    @classmethod
    def by_name(cls, name: str | None) -> Profile:
        return cls() if not name or name == "standard" else cls()
