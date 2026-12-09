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

Open http://127.0.0.1:5173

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

From `backend/reports/eval.md` (55 queries; 41 dev / 14 test):

### Split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 41 | 0.195 | 0.537 | 0.317 |
| tfidf | on | 41 | 0.756 | 0.878 | 0.810 |
| embedding | off | 41 | 0.146 | 0.244 | 0.180 |
| embedding | on | 41 | 0.683 | 0.829 | 0.749 |
| hybrid | off | 41 | 0.220 | 0.439 | 0.314 |
| hybrid | on | 41 | 0.829 | 0.854 | 0.841 |

### Split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 14 | 0.143 | 0.500 | 0.300 |
| tfidf | on | 14 | 0.643 | 0.857 | 0.750 |
| embedding | off | 14 | 0.214 | 0.286 | 0.238 |
| embedding | on | 14 | 0.571 | 0.786 | 0.655 |
| hybrid | off | 14 | 0.143 | 0.429 | 0.262 |
| hybrid | on | 14 | 0.643 | 0.857 | 0.732 |

**Interpretation:** Query expansion does most of the work — hybrid without expand stays weak (dev Top-5 0.439), while TF-IDF with expand already reaches 0.878 Top-5 on dev. Embeddings alone add little; hybrid helps mainly when combined with expand. The labeled set is small (~55), so treat absolute numbers as directional, not production-grade. Note also that the problem → item map in `resources/problem_actions.json` is hand-written domain knowledge, and the test queries cover the same problem categories (bocor, mampet, kusam, …), so the test score reflects that knowledge base as much as the retrieval model; queries about problems outside the map fall back to definition matching alone.

## Deviations from PLAN.md

- **Seed allow-list + extras:** buyable household nouns kept even when the function regex is thin; a few marketplace-common items (`selotip pipa`, `sealant`, `penyedot wc`, …) live in `resources/extra_items.jsonl`.
- **Aliases:** ~3k single-token KBBI variants (`amplas`→`ampelas`) applied after slang.
- **Ablations kept:** headword-match bonus (item terms only), generic `pe-*` penalty, α=0.6/β=0.4, `SEED_BOOST=0.08`, `LOW_CONF=0.55`. Query-term weighting was measured and reverted.
- **problem_actions:** split into `actions` (verbs/roots for expansion text) and `items` (buyable nouns that alone receive the headword bonus).

## API reference

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | `{status, senses}` |
| `POST` | `/api/search` | `{query, method?, top_k?}` → ranked items + variants + links |
| `POST` | `/api/feedback` | `{query, word, helpful}` → SQLite |
| `GET` | `/api/word/{word}` | all stored senses for a headword |

`method`: `tfidf` | `embedding` | `hybrid` (default). No outbound calls to KBBI or marketplaces at query time — links are search URLs only.

## Project layout

```
cariin/
├── backend/           # FastAPI + retrieval (uv)
│   ├── app/           # API, NLP, links, db
│   ├── resources/     # slang, problem_actions, seeds, extras
│   ├── scripts/       # download / build / evaluate
│   └── tests/
├── frontend/          # React + Vite + Tailwind
├── docs/              # PLAN, milestone reports, screenshots/
└── Makefile
```

## Screenshots

Query *keran bocor* against the real API:

| Desktop | Mobile |
|---|---|
| <img src="docs/screenshots/desktop.png" width="560"> | <img src="docs/screenshots/mobile.png" width="260"> |

## Credits

KBBI © Badan Pengembangan dan Pembinaan Bahasa. Non-commercial academic project. Not affiliated with Tokopedia, Shopee, Blibli, or Lazada.
