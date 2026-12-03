#!/bin/sh
set -eu
OWNER=${1:-firice}
REPO=${2:-arrayproxy}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

for f in README.md pyproject.toml docker-compose.yml arrayproxy/ui_assets.py; do
  [ -f "$f" ] || continue
  sed -i.bak "s|github.com/[A-Za-z0-9_-]*/$REPO|github.com/$OWNER/$REPO|g; s|ghcr.io/[A-Za-z0-9_-]*/$REPO|ghcr.io/$OWNER/$REPO|g" "$f"
  rm -f "$f.bak"
done

echo "rewrote OWNER -> $OWNER, repo -> $REPO"
grep -rn "OWNER" README.md pyproject.toml docker-compose.yml arrayproxy/ui_assets.py || echo "no placeholder left"
