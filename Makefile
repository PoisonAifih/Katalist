.PHONY: setup data eval test api web dev deploy

setup:
	cd backend && uv sync
	cd frontend && npm ci

data:
	cd backend && uv run python scripts/download_kbbi.py
	cd backend && uv run python scripts/build_senses.py
	cd backend && uv run python scripts/build_antonyms.py
	cd backend && uv run python scripts/build_auto_links.py
	cd backend && uv run python scripts/build_index.py

eval:
	cd backend && uv run python scripts/evaluate.py

test:
	cd backend && uv run pytest -q
	cd frontend && npm run build

api:
	cd backend && HF_HUB_OFFLINE=1 uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

web:
	cd frontend && npm run dev -- --host 127.0.0.1 --port 5173

dev:
	@trap 'kill 0' INT TERM EXIT; \
	(cd backend && HF_HUB_OFFLINE=1 uv run uvicorn app.main:app --host 127.0.0.1 --port 8000) & \
	(cd frontend && npm run dev -- --host 127.0.0.1 --port 5173) & \
	wait

deploy:
	deploy/deploy.sh
