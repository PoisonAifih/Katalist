#!/usr/bin/env bash
# Ship the committed HEAD to the VPS by hand (CI does the same on every push to main).
# Usage: deploy/deploy.sh [--rebuild-index]
# First-time setup (venv, systemd unit, Caddy route, data) is described in README "Deploy".
set -euo pipefail
HOST="${KATALIST_HOST:-chie-vps}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT"
if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
  echo "working tree has uncommitted changes; commit first so the deploy matches a commit" >&2
  exit 1
fi

echo "==> code ($(git rev-parse --short HEAD))"
git archive HEAD | ssh "$HOST" 'mkdir -p ~/Katalist && tar -x -C ~/Katalist'

echo "==> opposites"
# Built locally by `make data` (WordNet lexicons + the WordHoard cache stay on this machine).
rsync -az backend/data/processed/opposites.json "$HOST":Katalist/backend/data/processed/

echo "==> frontend"
(cd frontend && VITE_API_URL=/katalist npm run build)
rsync -az --delete frontend/dist/ "$HOST":/srv/katalist-web/

MODE=auto
[[ "${1:-}" == "--rebuild-index" ]] && MODE=force
ssh "$HOST" "bash ~/Katalist/deploy/remote_update.sh $MODE"
echo "deployed: https://poisonaifih.tail5d3722.ts.net/katalist/"
