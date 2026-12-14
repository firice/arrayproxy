from __future__ import annotations

import hashlib
import hmac
import re
from dataclasses import dataclass

DEFAULT_TEMPLATE = "GUID={guid};OS={os};CPU={cpu};HD={hd},MAC={mac}"

RE_MAC = re.compile(r"^[0-9a-f]{2}(:[0-9a-f]{2}){5}$")


class IdentityError(ValueError):
    pass


def _digest(seed: str, label: str, n: int = 12) -> str:
    return hmac.new(seed.encode(), label.encode(), hashlib.sha256).hexdigest()[:n]


def _synthetic_mac(seed: str) -> str:

    raw = bytearray.fromhex(_digest(seed, "mac", 12))
    raw[0] = (raw[0] | 0x02) & 0xFE
    return ":".join(f"{b:02x}" for b in raw)


@dataclass
class Identity:
    mode: str = "off"
    mac: str = ""
    guid: str = ""
    os: str = ""
    cpu: str = ""
    hd: str = ""
    hostname: str = ""
    template: str = DEFAULT_TEMPLATE
    seed: str = ""

    @classmethod
    def build(
        cls, mode: str, seed: str, mac: str = "", template: str = "", hostname: str = ""
    ) -> Identity:
        mode = (mode or "off").strip().lower()
        if mode not in ("off", "synthetic", "custom"):
            raise IdentityError(f"unknown hwid mode {mode!r} (off|synthetic|custom)")
        ident = cls(mode=mode, seed=seed, template=template or DEFAULT_TEMPLATE)
        if mode == "off":
            return ident
        if mac:
            m = mac.strip().lower().replace("-", ":")
            if not RE_MAC.match(m):
                raise IdentityError(f"invalid MAC {mac!r}, want aa:bb:cc:dd:ee:ff")
            ident.mac = m
        else:
            ident.mac = _synthetic_mac(seed)
        ident.guid = (
            "{"
            + "-".join(
                [
                    _digest(seed, "guid1", 8),
                    _digest(seed, "guid2", 4),
                    _digest(seed, "guid3", 4),
                    _digest(seed, "guid4", 4),
                    _digest(seed, "guid5", 12),
                ]
            ).upper()
            + "}"
        )
        ident.os = "Windows 10 " + _digest(seed, "osbuild", 4)
        ident.cpu = _digest(seed, "cpu", 16).upper()
        ident.hd = _digest(seed, "hd", 16).upper()
        ident.hostname = hostname or ("desktop-" + _digest(seed, "host", 6))
        return ident

    def material(self) -> str:
        try:
            return self.template.format(
                guid=self.guid,
                os=self.os,
                cpu=self.cpu,
                hd=self.hd,
                mac=self.mac,
                hostname=self.hostname,
            )
        except (KeyError, IndexError, ValueError) as exc:
            raise IdentityError(f"bad HWID_TEMPLATE: {exc}") from None

    def hardwareid(self) -> str:
        digest = hashlib.md5(self.material().encode("utf-8"), usedforsecurity=False)
        return digest.hexdigest()

    def login_fields(self) -> dict:
        if self.mode == "off":
            return {}
        hwid = self.hardwareid()
        return {
            "hardwareid": hwid,
            "deviceid": self.mac.replace(":", ""),
            "uniqueid": self.guid,
            "hostname": self.hostname,
        }

    def summary(self) -> str:
        if self.mode == "off":
            return "off (no device identity is transmitted)"
        return f"{self.mode}: mac={self.mac} hwid={self.hardwareid()[:12]}… host={self.hostname}"
