from __future__ import annotations

import argparse
import asyncio
import getpass
import logging
import sys

from . import __version__
from . import server as srv
from .config import Config
from .identity import Identity, IdentityError


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="arrayproxy",
        description="HTTP/SOCKS5 proxy over an SSL VPN gateway session, with no telemetry.",
    )
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("--host", dest="gateway_host", help="gateway hostname (env GW_HOST)")
    p.add_argument(
        "--port", dest="gateway_port", type=int, help="gateway port (env GW_PORT, default 443)"
    )
    p.add_argument("--user", dest="username", help="username (env GW_USER)")
    p.add_argument(
        "--password", dest="password", help="password (env GW_PASS); omit to be prompted"
    )
    p.add_argument("--socks5-port", type=int, help="SOCKS5 port (env SOCKS5_PORT, default 1080)")
    p.add_argument("--http-port", type=int, help="HTTP proxy port (env HTTP_PORT, default 8080)")
    p.add_argument("--listen", dest="listen_host", help="bind address (default 127.0.0.1)")
    p.add_argument(
        "--ui-port",
        type=int,
        default=None,
        help="dashboard port (env UI_PORT, default 9090; 0 disables)",
    )
    p.add_argument("--ui-token", default=None, help="require this token (env UI_TOKEN)")
    p.add_argument("--pin-sha256", help="pin the gateway leaf certificate (hex sha256)")
    p.add_argument("--ca-file", help="extra CA bundle for the gateway certificate")
    p.add_argument(
        "--insecure", action="store_true", help="disable TLS verification (NOT recommended)"
    )
    p.add_argument("--log-level", default=None, help="DEBUG/INFO/WARNING/ERROR")
    p.add_argument("--log-frames", action="store_true", help="log tunnel frame metadata")
    p.add_argument(
        "--hwid-mode",
        choices=("off", "synthetic", "custom"),
        default=None,
        help="transmit a self-chosen device identity (default: off)",
    )
    p.add_argument(
        "--mac", dest="hwid_mac", help="MAC to use with --hwid-mode custom, e.g. 02:00:5e:10:00:01"
    )
    p.add_argument("--hostname", dest="hostname", help="hostname to report with --hwid-mode")
    p.add_argument(
        "--demo",
        action="store_true",
        help="serve the dashboard with synthetic data; connects to nothing",
    )
    p.add_argument(
        "--probe",
        action="store_true",
        help="connect, log in, open the tunnel, print what the gateway sent, exit",
    )
    return p


def apply_args(cfg: Config, args: argparse.Namespace) -> None:
    overrides = {
        "gateway_host": args.gateway_host,
        "gateway_port": args.gateway_port,
        "username": args.username,
        "password": args.password,
        "listen_host": args.listen_host,
        "socks5_port": args.socks5_port,
        "http_port": args.http_port,
        "tls_ca_file": args.ca_file,
        "hwid_mode": args.hwid_mode,
        "hwid_mac": args.hwid_mac,
        "hostname": args.hostname,
    }
    for key, value in overrides.items():
        if value not in (None, ""):
            setattr(cfg, key, value)
    if args.pin_sha256:
        cfg.pin_sha256 = args.pin_sha256.replace(":", "").lower()
    if args.insecure:
        cfg.tls_insecure = True
        cfg.tls_verify = False
    if args.log_level:
        cfg.log_level = args.log_level.upper()
    if args.log_frames:
        cfg.log_frames = True
    if args.ui_port is not None:
        cfg.ui_port = args.ui_port
        cfg.ui_enabled = args.ui_port != 0
    if args.ui_token is not None:
        cfg.ui_token = args.ui_token


async def probe(cfg: Config) -> int:
    from . import wire
    from .tunnel import TunnelClient

    client = TunnelClient(cfg)
    cfg.clientid = cfg.load_or_create_clientid()
    await client.login()
    await client.open_tunnel()
    print(f"gateway   : {cfg.gateway_host}:{cfg.gateway_port}")
    print(f"prefix    : {cfg.proxy_prefix}")
    print(f"clientid  : {cfg.clientid[:8]}... (random, not a device fingerprint)")
    print(f"identity  : {client.identity.summary()}")
    print(f"profile   : {client.profile.name}")
    print(f"header    : {wire.HEADER_LEN} bytes, max payload {wire.MAX_PAYLOAD}")
    print(
        "actions   : "
        + ", ".join(
            f"{k}={v}"
            for k, v in (
                ("c2s_open", client.profile.open_action),
                ("c2s_close", client.profile.close_action),
                ("c2s_data", client.profile.data_action),
                ("s2c_connected", client.profile.s2c_connected),
                ("s2c_data", client.profile.s2c_data),
            )
        )
    )
    print("tunnel    : open; watch --log-frames for live traffic")
    if cfg.ui_enabled:
        print(f"dashboard : http://{cfg.listen_host}:{cfg.ui_port}/")
    await asyncio.sleep(3)
    await client.close()
    return 0


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    cfg = Config.from_env()
    apply_args(cfg, args)

    logging.basicConfig(
        level=getattr(logging, (cfg.log_level or "INFO"), logging.INFO),
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    if not cfg.password and cfg.username and sys.stdin.isatty():
        cfg.password = getpass.getpass("AG password: ")

    cfg.clientid = cfg.load_or_create_clientid()
    try:
        Identity.build(
            cfg.hwid_mode,
            cfg.clientid,
            mac=cfg.hwid_mac,
            template=cfg.hwid_template,
            hostname=cfg.hostname,
        )
    except IdentityError as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 2

    if args.demo:
        cfg.socks5_enabled = False
        cfg.http_enabled = False
        try:
            return asyncio.run(srv.run_demo(cfg))
        except KeyboardInterrupt:
            return 130

    errs = cfg.validate()
    if errs:
        for e in errs:
            print(f"config error: {e}", file=sys.stderr)
        return 2

    try:
        if args.probe:
            return asyncio.run(probe(cfg))
        return asyncio.run(srv.run(cfg))
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"fatal: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
