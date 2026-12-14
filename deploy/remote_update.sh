#!/usr/bin/env bash
# Runs ON the server after the code has been copied to ~/Katalist (by deploy.sh or CI).
# Installs dependencies, rebuilds data and the index when their inputs changed,
# restarts the API and waits until it is healthy.
# Usage: bash ~/Katalist/deploy/remote_update.sh [auto|force]
set -euo pipefail
MODE="${1:-auto}"
cd ~/Katalist/backend

echo "==> dependencies"
.venv/bin/python -m pip install -q -r requirements.txt

# Rebuild when anything that feeds the data/index changed (resources, build scripts, NLP code).
STAMP_FILE=data/.build-stamp
NEW_STAMP=$(find resources scripts app/nlp -type f \( -name '*.py' -o -name '*.json' -o -name '*.jsonl' -o -name '*.txt' \) -print0 \
  | sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
OLD_STAMP=$(cat "$STAMP_FILE" 2>/dev/null || true)
if [[ "$MODE" == force || "$NEW_STAMP" != "$OLD_STAMP" ]]; then
  echo "==> rebuilding data and index (${MODE}; inputs $([[ "$NEW_STAMP" == "$OLD_STAMP" ]] && echo unchanged || echo changed))"
  export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2
  .venv/bin/python scripts/build_senses.py
  .venv/bin/python scripts/build_antonyms.py
  .venv/bin/python scripts/build_auto_links.py
  if [[ -f scripts/build_solves.py ]]; then .venv/bin/python scripts/build_solves.py; fi
  .venv/bin/python scripts/build_index.py
  echo "$NEW_STAMP" > "$STAMP_FILE"
else
  echo "==> data and index up to date"
fi

echo "==> restart"
sudo systemctl restart katalist
for _ in $(seq 1 90); do
  if curl -sf 127.0.0.1:8010/api/health; then echo; exit 0; fi
  sleep 2
done
echo "health check failed" >&2
sudo journalctl -u katalist -n 40 --no-pager >&2
exit 1
