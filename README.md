# Cariin

Describe a household problem in Indonesian; get the item you need, with marketplace search links.

Example: *pipa wastafel bocor terus* → **selotip pipa** / **sealant** / **lem** → Tokopedia · Shopee · Blibli · Lazada

Cariin is an NLP course project: a reverse dictionary over KBBI noun senses that describe functions (*bahan… untuk menambal…*). Your query is matched to those definitions; the headword is the suggested buyable item.

## Quick start (macOS)

**Prerequisites:** Python 3.11+, [uv](https://docs.astral.sh/uv/), Node 20+

```bash
make setup
make data          # download KBBI → senses → TF-IDF + embeddings (first run is slow)
make dev           # API :8000 + frontend :5173; Ctrl-C stops both
```

Open http://127.0.0.1:5173/cariin/ — or http://127.0.0.1:5173/cariin/dev for the developer view (TF-IDF / Embedding / Hybrid switcher, normalized and expanded query terms, raw scores).

`make data` downloads the embedding model once; `make api`/`make dev` then run with `HF_HUB_OFFLINE=1`, so nothing is fetched at runtime.

Other targets: `make api`, `make web`, `make test`, `make eval`

## Architecture

```mermaid
flowchart LR
  Q[query] --> N[normalize]
  N --> E[expand]
  E --> T[TF-IDF]
  E --> M[embeddings]
  T --> H[hybrid ranker]
  M --> H
  H --> A[aggregate by headword]
  A --> L[links + variants]
```

**Query path:** slang/alias normalize → problem→action/item expansion → stemmed TF-IDF and/or multilingual MiniLM embeddings → hybrid score with small boosts → top headwords → marketplace deep links.

**Data pipeline:** `scripts/download_kbbi.py` (only network step) → `build_senses.py` (filter noun/function senses + extras) → `build_index.py` (aliases, compounds, TF-IDF, embeddings under `backend/data/`, gitignored).

## Evaluation

From `backend/reports/eval.md` (75 queries; 41 dev / 14 test / 20 test2). test2 was written before the problem map was extended, but the new map entries were then added with those problems in view, so its lift shows the coverage fix works — not that the map generalizes to problems nobody has written down yet.

### Split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 41 | 0.220 | 0.537 | 0.337 |
| tfidf | on | 41 | 0.732 | 0.878 | 0.798 |
| embedding | off | 41 | 0.146 | 0.244 | 0.180 |
| embedding | on | 41 | 0.659 | 0.805 | 0.724 |
| hybrid | off | 41 | 0.220 | 0.463 | 0.319 |
| hybrid | on | 41 | 0.805 | 0.854 | 0.829 |

### Split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 14 | 0.214 | 0.500 | 0.336 |
| tfidf | on | 14 | 0.643 | 0.857 | 0.750 |
| embedding | off | 14 | 0.214 | 0.286 | 0.238 |
| embedding | on | 14 | 0.571 | 0.786 | 0.649 |
| hybrid | off | 14 | 0.143 | 0.500 | 0.300 |
| hybrid | on | 14 | 0.643 | 0.857 | 0.729 |

### Split: test2 (held-out problems)

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 20 | 0.200 | 0.750 | 0.414 |
| tfidf | on | 20 | 1.000 | 1.000 | 1.000 |
| embedding | off | 20 | 0.150 | 0.300 | 0.200 |
| embedding | on | 20 | 0.900 | 0.950 | 0.925 |
| hybrid | off | 20 | 0.200 | 0.500 | 0.318 |
| hybrid | on | 20 | 1.000 | 1.000 | 1.000 |

**Interpretation:** Query expansion does most of the work — hybrid without expand stays weak on mapped problems, while TF-IDF/hybrid with expand dominate once the problem→item map covers the query. test2 rose from hybrid Top-5 0.500 (before map) to 1.000 after adding ~20 everyday problems plus a cause-not-cure guard against “alat untuk me\<problem\>” senses (e.g. `perobek` for `baju robek`). The labeled set is still small (~75), so treat absolute numbers as directional.

## Deviations from the original plan

- **Seed allow-list + extras:** buyable household nouns kept even when the function regex is thin; marketplace-common items (`selotip pipa`, `sealant`, `obat nyamuk`, `batu asah`, …) live in `resources/extra_items.jsonl`.
- **Aliases:** ~3k single-token KBBI variants (`amplas`→`ampelas`) applied after slang.
- **Ablations kept:** headword-match bonus (item terms only), generic `pe-*` penalty, cause-not-cure penalty, α=0.6/β=0.4, `SEED_BOOST=0.08`, `LOW_CONF=0.55`. Query-term weighting was measured and reverted.
- **problem_actions:** split into `actions` (verbs/roots for expansion text) and `items` (buyable nouns that alone receive the headword bonus); expanded beyond the original leak/clog/fade set.

## API reference

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | `{status, senses}` |
| `POST` | `/api/search` | `{query, method?, top_k?}` → ranked items + variants + links |
| `POST` | `/api/feedback` | `{query, word, helpful}` → SQLite |
| `GET` | `/api/word/{word}` | all stored senses for a headword |

`method`: `tfidf` | `embedding` | `hybrid` (default). No outbound calls to KBBI or marketplaces at query time — links are search URLs only.

## Deploy

Live at https://poisonaifih.tail5d3722.ts.net/cariin/ (dev view: `/cariin/dev`).

The VPS runs the API as a systemd service on `127.0.0.1:8010` ([`deploy/cariin.service`](deploy/cariin.service)), and Caddy serves the built frontend from `/srv/cariin-web` and proxies `/cariin/api/*` to it ([`deploy/Caddyfile.snippet`](deploy/Caddyfile.snippet)). Tailscale Funnel publishes Caddy over HTTPS. Frontend and API share one origin, so the frontend is built with `VITE_API_URL=/cariin` and no CORS is involved.

To ship a new commit: `make deploy` (add `--rebuild-index` via `deploy/deploy.sh --rebuild-index` after changing resources or extra items). It refuses to run with uncommitted changes, so what is live always matches a commit.

First-time setup on a new server, in short: copy the code and `backend/data/{raw,processed}`, create `backend/.venv` with CPU-only PyTorch (`pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `pip install -r requirements.txt`), run `scripts/build_index.py` once (downloads the embedding model), install the unit and the Caddy route. The API needs roughly 0.9 GB of RAM.

## Project layout

```
cariin/
├── backend/           # FastAPI + retrieval (uv)
│   ├── app/           # API, NLP, links, db
│   ├── resources/     # slang, problem_actions, seeds, extras
│   ├── scripts/       # download / build / evaluate
│   └── tests/
├── frontend/          # React + Vite + Tailwind
├── docs/screenshots/  # README images
└── Makefile
```

## Screenshots

Query *keran bocor* against the real API:

| Desktop | Mobile |
|---|---|
| <img src="docs/screenshots/desktop.png" width="560"> | <img src="docs/screenshots/mobile.png" width="260"> |

## Credits

KBBI © Badan Pengembangan dan Pembinaan Bahasa. Non-commercial academic project. Not affiliated with Tokopedia, Shopee, Blibli, or Lazada.
