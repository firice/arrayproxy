from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _env_bool(name: str, default: bool) -> bool:
    raw = _env(name)
    if not raw:
        return default
    return raw.lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int) -> int:
    raw = _env(name)
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


@dataclass
class Config:
    gateway_host: str = ""
    gateway_port: int = 443

    proxy_prefix: str = "/prx/000/http/localhost"

    username: str = ""
    password: str = ""

    tls_verify: bool = True
    tls_ca_file: str | None = None
    pin_sha256: str | None = None
    tls_insecure: bool = False

    listen_host: str = "127.0.0.1"
    socks5_port: int = 1080
    http_port: int = 8080
    socks5_enabled: bool = True
    http_enabled: bool = True

    connect_timeout: float = 20.0
    idle_timeout: float = 300.0
    keepalive_every: float = 0.0
    max_streams: int = 256
    profile: str = "standard"

    resolve_locally: bool = True

    hwid_mode: str = "off"
    hwid_mac: str = ""
    hwid_template: str = ""
    hostname: str = ""

    state_dir: Path = field(
        default_factory=lambda: Path(_env("ARRAYPROXY_STATE", "/var/lib/arrayproxy"))
    )
    clientid: str = ""

    ui_enabled: bool = True
    ui_port: int = 9090

    ui_token: str = ""

    log_level: str = "INFO"
    log_frames: bool = False

    @classmethod
    def from_env(cls) -> Config:
        c = cls()
        c.gateway_host = _env("GW_HOST")
        c.gateway_port = _env_int("GW_PORT", 443)
        c.proxy_prefix = _env("GW_PATH_PREFIX", c.proxy_prefix)
        c.username = _env("GW_USER", _env("GW_USERNAME"))
        c.password = _env("GW_PASS", _env("GW_PASSWORD"))
        c.tls_verify = not _env_bool("GW_TLS_INSECURE", False)
        c.tls_ca_file = _env("GW_CA_FILE") or None
        c.pin_sha256 = (_env("GW_PIN_SHA256") or "").replace(":", "").lower() or None
        c.listen_host = _env("LISTEN_HOST", c.listen_host)
        c.socks5_port = _env_int("SOCKS5_PORT", c.socks5_port)
        c.http_port = _env_int("HTTP_PORT", c.http_port)
        c.socks5_enabled = _env_bool("SOCKS5_ENABLED", True)
        c.http_enabled = _env_bool("HTTP_ENABLED", True)
        c.connect_timeout = float(_env_int("CONNECT_TIMEOUT", 20))
        c.idle_timeout = float(_env_int("IDLE_TIMEOUT", 300))
        c.keepalive_every = float(_env_int("KEEPALIVE", 0))
        c.max_streams = _env_int("MAX_STREAMS", c.max_streams)
        c.profile = _env("GW_PROFILE", c.profile)
        c.hwid_mode = _env("HWID_MODE", "off").lower()
        c.hwid_mac = _env("HWID_MAC")
        c.hwid_template = _env("HWID_TEMPLATE")
        c.hostname = _env("HWID_HOSTNAME")
        c.ui_enabled = _env_bool("UI_ENABLED", True)
        c.ui_port = _env_int("UI_PORT", c.ui_port)
        c.ui_token = _env("UI_TOKEN")
        c.log_level = _env("LOG_LEVEL", "INFO").upper()
        c.log_frames = _env_bool("LOG_FRAMES", False)
        return c

    def validate(self) -> list[str]:
        errs: list[str] = []
        if not self.gateway_host:
            errs.append("GW_HOST is required (e.g. vpn.example.com)")
        if not self.username:
            errs.append("GW_USER is required")
        if not self.password:
            errs.append("GW_PASS is required")
        if not (self.socks5_enabled or self.http_enabled):
            errs.append("enable at least one of SOCKS5 / HTTP")
        if self.tls_insecure:
            self.tls_verify = False
        return errs

    def load_or_create_clientid(self) -> str:
        if self.clientid:
            return self.clientid
        path = self.state_dir / "clientid"
        try:
            if path.is_file():
                val = path.read_text(encoding="ascii").strip()
                if len(val) >= 16:
                    self.clientid = val
                    return val
        except OSError:
            pass
        val = secrets.token_hex(16)
        try:
            self.state_dir.mkdir(parents=True, exist_ok=True)
            path.write_text(val, encoding="ascii")
            path.chmod(0o600)
        except OSError:
            pass
        self.clientid = val
        return val
