# Katalist

Describe a household problem in Indonesian; get the item you need, with marketplace search links.

Example: *pipa wastafel bocor terus* → **selotip pipa** / **sealant** / **lem** → Tokopedia · Shopee · Blibli · Lazada

Katalist is an NLP course project: a reverse dictionary over KBBI noun senses that describe functions (*bahan… untuk menambal…*). Your query is matched to those definitions; the headword is the suggested buyable item.

## Quick start (macOS)

**Prerequisites:** Python 3.11+, [uv](https://docs.astral.sh/uv/), Node 20+

```bash
make setup
make data          # download KBBI → senses → TF-IDF + embeddings (first run is slow)
make dev           # API :8000 + frontend :5173; Ctrl-C stops both
```

Open http://127.0.0.1:5173/katalist/ — or http://127.0.0.1:5173/katalist/dev for the developer view (TF-IDF / Embedding / Hybrid switcher, normalized and expanded query terms, raw scores).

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

**Data pipeline:** `scripts/download_kbbi.py` (only network step) → `build_senses.py` (filter noun/function senses + extras) → `build_antonyms.py` / `build_auto_links.py` (offline auto problem→item links) → `build_index.py` (aliases, compounds, TF-IDF, embeddings under `backend/data/`, gitignored).

### Automatic links

KBBI definitions already hint at fixes. At build time we extract two kinds of problem→item links into `data/processed/auto_links.json` (gitignored; rebuild with `make data`):

1. **Antonym bridge** — purpose clauses (`untuk` / `dipakai untuk` / `agar` / …) yield a verb; morphology+Sastrawi maps `menajamkan`→`tajam`, `mengasah`→`asah`. If that root is an antonym/fix stem of problem *P* (from OMW-id via English antonymy, union a ≤60-pair reviewed list in `resources/antonyms.json`), link *P*→headword (`source=antonym`). Stoplist surface verbs like `menerangkan` / `menutup` / `melancarkan`.
2. **Definition patterns** — `agar tidak X`, `untuk mengusir X`, `pembasmi X`, … (`source=pattern`).

Query expansion reads `EXPANSION_SOURCE=hand|auto|both` (default **hand**). `auto` looks up each query token’s stem in `auto_links` (cap 6 items/problem, ranked by support). `both` uses the hand map when it fires, else auto (so unmapped pests/states can still expand without flooding mapped queries).

| source | split | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|
| hand | dev | 0.829 | 0.854 | 0.841 |
| auto | dev | 0.317 | 0.561 | 0.394 |
| both | dev | 0.829 | 0.854 | 0.841 |
| hand | test3 | 0.450 | 0.550 | 0.500 |
| auto | test3 | 0.400 | 0.550 | 0.467 |
| both | test3 | 0.550 | 0.650 | 0.592 |

**Coverage / precision:** OMW-id alone covers ~50% of focus adjectives (misses `bau`, `karat`, …); reviewed list fills to ~96%. Built links: 224 total (75 antonym + 149 pattern). Manual check of 40 random links ≈ **15/40 correct** (~38%) — good on state adjectives (`tumpul`→`asahan`/`batu asah`, `bau`→`pengharum`, `bocor`→`sealant`), noisy on broad patterns (`membasmi hama…`, ritual “mengusir makhluk”). Auto alone cannot replace the hand map; `both` helps held-out test3 without hurting DEV. We still keep **hand** as the production default: the extracted problem keys include ordinary words (`makan`, `masuk`, `dapat`, `jadi`, `satu`, …) because patterns like "untuk mengusir X" capture whatever X is, so under `both` a query such as "saya lapar mau makan" (correctly low-confidence with `hand`) confidently returns *brongsong*, and "lampu tidak bisa masuk fitting" ranks *gabion* first. Filtering keys to genuine problem words (e.g. adjectives/pest nouns) is the obvious next step.

## Evaluation

From `backend/reports/eval.md` (95 queries; 41 dev / 14 test / 20 test2 / 20 test3). test2 was written before the problem map was extended; test3 is a fresh held-out mix of state problems, pests/events, and problems outside the hand map (authored before auto-link build).

### Split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 41 | 0.220 | 0.537 | 0.337 |
| tfidf | on | 41 | 0.756 | 0.878 | 0.810 |
| embedding | off | 41 | 0.146 | 0.244 | 0.180 |
| embedding | on | 41 | 0.683 | 0.805 | 0.744 |
| hybrid | off | 41 | 0.220 | 0.463 | 0.319 |
| hybrid | on | 41 | 0.829 | 0.854 | 0.841 |

### Split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 14 | 0.214 | 0.500 | 0.336 |
| tfidf | on | 14 | 0.643 | 0.857 | 0.750 |
| embedding | off | 14 | 0.143 | 0.286 | 0.202 |
| embedding | on | 14 | 0.500 | 0.786 | 0.619 |
| hybrid | off | 14 | 0.143 | 0.500 | 0.300 |
| hybrid | on | 14 | 0.643 | 0.857 | 0.750 |

### Split: test2 (held-out problems)

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 20 | 0.200 | 0.750 | 0.414 |
| tfidf | on | 20 | 1.000 | 1.000 | 1.000 |
| embedding | off | 20 | 0.150 | 0.300 | 0.200 |
| embedding | on | 20 | 0.950 | 0.950 | 0.950 |
| hybrid | off | 20 | 0.200 | 0.500 | 0.318 |
| hybrid | on | 20 | 1.000 | 1.000 | 1.000 |

### Split: test3 (held-out auto-link probe)

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 20 | 0.050 | 0.500 | 0.263 |
| tfidf | on | 20 | 0.450 | 0.650 | 0.537 |
| embedding | off | 20 | 0.050 | 0.200 | 0.092 |
| embedding | on | 20 | 0.350 | 0.450 | 0.379 |
| hybrid | off | 20 | 0.100 | 0.350 | 0.225 |
| hybrid | on | 20 | 0.450 | 0.550 | 0.500 |

**Interpretation:** Query expansion still does most of the work on mapped problems. Auto links alone are weaker than the hand map (DEV hybrid Top-5 0.561 vs 0.854) but recover some unmapped test3 cases; `both` lifts test3 MRR 0.500→0.592 without changing DEV. Default stays `hand` because `both` does not beat hand on DEV. The labeled set is still small (~95), so treat absolute numbers as directional.

## Deviations from the original plan

- **Seed allow-list + extras:** buyable household nouns kept even when the function regex is thin; marketplace-common items (`selotip pipa`, `sealant`, `obat nyamuk`, `batu asah`, …) live in `resources/extra_items.jsonl`.
- **Aliases:** ~3k single-token KBBI variants (`amplas`→`ampelas`) applied after slang.
- **Ablations kept:** headword-match bonus (item terms only), generic `pe-*` penalty, cause-not-cure penalty, α=0.6/β=0.4, `SEED_BOOST=0.08`, `LOW_CONF=0.55`. Query-term weighting was measured and reverted.
- **problem_actions:** split into `actions` (verbs/roots for expansion text) and `items` (buyable nouns that alone receive the headword bonus); expanded beyond the original leak/clog/fade set.
- **Automatic links:** OMW+reviewed antonym bridge and definition patterns; default expansion source remains `hand`.

## API reference

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | `{status, senses}` |
| `POST` | `/api/search` | `{query, method?, top_k?}` → ranked items + variants + links |
| `POST` | `/api/feedback` | `{query, word, helpful}` → SQLite |
| `GET` | `/api/word/{word}` | all stored senses for a headword |

`method`: `tfidf` | `embedding` | `hybrid` (default). No outbound calls to KBBI or marketplaces at query time — links are search URLs only.

## Deploy

Live at https://poisonaifih.tail5d3722.ts.net/katalist/ (dev view: `/katalist/dev`).

The VPS runs the API as a systemd service on `127.0.0.1:8010` ([`deploy/katalist.service`](deploy/katalist.service)), and Caddy serves the built frontend from `/srv/katalist-web` and proxies `/katalist/api/*` to it ([`deploy/Caddyfile.snippet`](deploy/Caddyfile.snippet)). Tailscale Funnel publishes Caddy over HTTPS. Frontend and API share one origin, so the frontend is built with `VITE_API_URL=/katalist` and no CORS is involved.

To ship a new commit: `make deploy` (add `--rebuild-index` via `deploy/deploy.sh --rebuild-index` after changing resources or extra items). It refuses to run with uncommitted changes, so what is live always matches a commit.

First-time setup on a new server, in short: copy the code and `backend/data/{raw,processed}`, create `backend/.venv` with CPU-only PyTorch (`pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `pip install -r requirements.txt`), run `scripts/build_index.py` once (downloads the embedding model), install the unit and the Caddy route. The API needs roughly 0.9 GB of RAM.

## Project layout

```
katalist/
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
