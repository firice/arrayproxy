# syntax=docker/dockerfile:1

FROM python:3.12-alpine

LABEL org.opencontainers.image.title="arrayproxy" \
      org.opencontainers.image.description="HTTP/SOCKS5 proxy over an SSL VPN gateway session, with no telemetry" \
      org.opencontainers.image.licenses="LicenseRef-MITNC-1.1"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    ARRAYPROXY_STATE=/var/lib/arrayproxy

WORKDIR /app
COPY arrayproxy/ ./arrayproxy/
COPY LICENSE ./LICENSE

RUN addgroup -S -g 10001 arrayproxy \
 && adduser -S -u 10001 -G arrayproxy -h /var/lib/arrayproxy arrayproxy \
 && mkdir -p /var/lib/arrayproxy \
 && chown -R arrayproxy:arrayproxy /var/lib/arrayproxy /app

USER 10001:10001

EXPOSE 1080 8080 9090

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD \
  python -c "import socket,sys; ok=[(lambda s: (s.settimeout(2), s.connect_ex(('127.0.0.1',p)))[1])(socket.socket()) for p in (1080,8080,9090)]; sys.exit(0 if 0 in ok else 1)"

ENTRYPOINT ["python", "-m", "arrayproxy"]
