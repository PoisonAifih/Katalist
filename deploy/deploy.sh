#!/usr/bin/env bash
# Ship the committed HEAD to the VPS and restart Katalist.
# Usage: deploy/deploy.sh [--rebuild-index]
# First-time setup (venv, systemd unit, Caddy route, data) is described in README "Deploy".
set -euo pipefail
HOST="${KATALIST_HOST:-chie-vps}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT"
if [[ -n "$(git status --porcelain)" ]]; then
  echo "working tree is dirty; commit first so the deploy matches a pushed commit" >&2
  exit 1
fi

echo "==> code ($(git rev-parse --short HEAD))"
git archive HEAD | ssh "$HOST" 'mkdir -p ~/Katalist && tar -x -C ~/Katalist'
ssh "$HOST" 'cd ~/Katalist/backend && .venv/bin/python -m pip install -q -r requirements.txt'

if [[ "${1:-}" == "--rebuild-index" ]]; then
  echo "==> index"
  ssh "$HOST" 'cd ~/Katalist/backend && .venv/bin/python scripts/build_senses.py && OMP_NUM_THREADS=2 .venv/bin/python scripts/build_index.py'
fi

echo "==> auto links"
# Built locally by `make data` (build_antonyms needs a download); small and derived.
rsync -az backend/data/processed/auto_links.json "$HOST":Katalist/backend/data/processed/

echo "==> frontend"
(cd frontend && VITE_API_URL=/katalist npm run build)
rsync -az --delete frontend/dist/ "$HOST":/srv/katalist-web/

echo "==> restart"
ssh "$HOST" 'sudo systemctl restart katalist && for i in $(seq 1 60); do curl -sf 127.0.0.1:8010/api/health && exit 0; sleep 2; done; exit 1'
echo
echo "deployed: https://poisonaifih.tail5d3722.ts.net/katalist/"
