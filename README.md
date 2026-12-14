# Katalist

Describe a household problem in Indonesian; get the item you need, with marketplace search links.

Example: *pipa wastafel bocor terus* → **selotip pipa** / **sealant** / **lem** → Tokopedia · Shopee · Blibli · Lazada

Katalist is an NLP based project: a reverse dictionary over KBBI noun senses that describe functions (*bahan… untuk menambal…*). Your query is matched to those definitions; the headword is the suggested buyable item.

## Architecture

```mermaid
flowchart LR
  Q[query] --> N[normalize]
  N --> E[expand]
  E --> T[TF-IDF]
  E --> M[embeddings]
  N --> S[SOLVES / DOES field]
  T --> H[hybrid ranker]
  M --> H
  S --> H
  H --> A[aggregate by headword]
  A --> F{confident?}
  F -- no --> B[hand fallback boost]
  F -- yes --> L[links + variants]
  B --> L
```

## How it works

**Query path:** slang/alias normalize → optional problem→action expansion → three scores per KBBI sense (stemmed TF-IDF over the definition, multilingual MiniLM embeddings, TF-IDF over the item-side SOLVES/DOES field) → `ALPHA·tfidf + BETA·emb + GAMMA·solves` plus small boosts → best sense per headword → hand fallback if the answer is not confident → marketplace deep links. `ALPHA=0.7, BETA=0.3, GAMMA=0.3` and `LOW_CONF=0.5` are tuned on the dev split only (grids in `backend/reports/eval.md`).

**Data pipeline** (`make data`): `download_kbbi.py` (network) → `build_senses.py` → `build_opposites.py` → `build_solves.py` → `build_index.py`. Everything lands in `backend/data/` (gitignored).

### What an item does and solves

The item side is derived from KBBI definitions instead of a hand-written answer key. For each sense, `build_solves.py` extracts:

- **SOLVES** (the problem an item removes): `agar/supaya tidak X`, `untuk mencegah/menghilangkan/mengatasi/mengusir/membasmi/… X`, `pencegah/penangkal/pembasmi/pengusir X`, `anti X`, and “… yang tumpul” after a fix verb.
- **DOES** (what the item is for): the verbs in `untuk …` purpose clauses, plus `pe-`/`peng-`/`pem-` agent nouns (`pelitur` = “cat *pengilap* kayu” → `kilap`). Morphology handles `menerangi`→`terang`, `mengencangkan`→`kencang`.
- **SOLVES via opposites:** if an item DOES *X* and *X* is a thesaurus opposite of problem *P*, the item solves *P* (`pelitur` DOES `kilap`, opposite of `kusam`). Opposites come from `build_opposites.py`: English WordNet antonymy projected onto Indonesian through OMW-id (`omw-id:2.0` + `omw-en31:2.0`, adjective pairs only). WordHoard can be added as a second source (`build_opposites.py --wordhoard`, then `build_solves.py --wordhoard`); it is off by default because it lowered every split (see below). Ambiguous verbs (`menerangkan`, `menutup`, `melancarkan`, …) never propagate.

`build_index.py` turns these into a separate TF-IDF field (`solves_X`, `does_Y` tokens). The API returns `solves: string[]` and `does: string[]` per result; the card shows them as a “mengatasi: bocor · menambal” tag. `/dev` keeps the numeric scores.

### Hand-map fallback

The main logic is the thesaurus/KBBI path: items are found through what their own KBBI definitions say they solve or do, connected to the problem through antonyms. Only when that answer is not confident (top score below `LOW_CONF`, or the top item does not explicitly solve a problem named in the query) do the old hand-picked items in `resources/hand_fallback.json` get a +0.25 boost. On the eval set the fallback fires on 46 of 95 queries.

When the fallback item ends up on top, the result is not flagged low confidence.

Smaller rules around it:

- a −0.35 penalty for items that *cause* the problem instead of curing it ("alat yang digunakan untuk mengendurkan" → `pengendur` for *baut kendor*);
- a fix for Sastrawi meN- mis-stems (`menerangi` → `rang` instead of `terang`);
- event fillers are skipped when extracting SOLVES ("pencegah tumbuhnya jamur" → `jamur`);
- the card only shows `solves` terms that match the query.

### Hand-written resources that remain

| file | role | entries |
| --- | --- | ---: |
| `resources/problem_actions.json` | query-side map problem → fix verbs, only for problems the thesaurus/KBBI cannot reach | 45 (of 54) |
| `resources/antonyms.json` | problem → opposite pairs WordNet misses | 26 (of 33), several trimmed to the missing members |
| `resources/seed_items.txt` | build-time allow-list: words the KBBI function filter would drop (`sekrup`, `engsel`, `gembok`, …) | 55 (of 223) |
| `resources/hand_fallback.json` | old hand-picked items per problem, used only by the low-confidence fallback | 54 |
| `resources/extra_items.jsonl` | extra senses, handled exactly like KBBI senses | unchanged |
| `resources/slang.json`, `context_words.txt` | slang normalisation, marketplace context words | unchanged |

Removed from the main path: the hand `items` per problem (now only in the fallback), the item headword bonus (the headword bonus now fires only when the whole query is an indexed headword), `SEED_BOOST` and the seed display logic, the `EXPANSION_SOURCE` modes, and the `auto_links` pipeline.

A problem entry is deleted only when the thesaurus/KBBI reaches at least one item for it and every eval query that uses it still has an expected answer in the top 5 (entries without eval queries must reach an item that shares a DOES with the old actions). Details and tables are in `backend/reports/eval.md` and the build logs.

## Evaluation

From `backend/reports/eval.md` (95 queries; 41 dev / 14 test / 20 test2 / 20 test3; weights tuned on dev only). Hybrid + expand, Top-1 / Top-5 / MRR:

| design | dev | test | test2 | test3 |
| --- | --- | --- | --- | --- |
| old live (hand actions + hand items per problem) | 0.829 / 0.854 / 0.841 | 0.643 / 0.857 / 0.750 | 1.000 / 1.000 / 1.000 | 0.500 / 0.650 / 0.552 |
| hand actions only, no SOLVES | 0.390 / 0.732 / 0.512 | 0.286 / 0.786 / 0.506 | 0.650 / 0.850 / 0.718 | 0.300 / 0.500 / 0.388 |
| full hand map + KBBI/WordNet SOLVES | 0.341 / 0.707 / 0.473 | 0.357 / 0.643 / 0.424 | 0.600 / 0.950 / 0.716 | 0.250 / 0.600 / 0.379 |
| trimmed hand map + KBBI/WordNet SOLVES (thesaurus only) | 0.341 / 0.756 / 0.493 | 0.357 / 0.643 / 0.433 | 0.700 / 0.950 / 0.766 | 0.250 / 0.600 / 0.379 |
| thesaurus only, current build (`HAND_FALLBACK=0`) | 0.415 / 0.732 / 0.522 | 0.429 / 0.643 / 0.481 | 0.700 / 0.950 / 0.766 | 0.250 / 0.600 / 0.379 |
| **shipped: thesaurus + hand fallback** | **0.659 / 0.878 / 0.737** | **0.714 / 0.857 / 0.768** | **0.950 / 1.000 / 0.975** | **0.450 / 0.650 / 0.533** |
| trimmed hand map + WordNet + WordHoard | 0.366 / 0.683 / 0.479 | 0.357 / 0.571 / 0.410 | 0.650 / 0.800 / 0.704 | 0.250 / 0.500 / 0.327 |
| no hand map, WordNet only | 0.341 / 0.488 / 0.388 | 0.286 / 0.357 / 0.321 | 0.350 / 0.550 / 0.427 | 0.300 / 0.450 / 0.360 |
| no hand map, WordNet + WordHoard | 0.317 / 0.463 / 0.370 | 0.214 / 0.357 / 0.286 | 0.450 / 0.600 / 0.497 | 0.300 / 0.400 / 0.335 |

The thesaurus-only design finds items only through KBBI text, KBBI-derived SOLVES/DOES and WordNet opposites; dropping the hand answer key cost a lot of accuracy (dev Top-1 0.83 → 0.34). The shipped build keeps that as the main logic and lets the old hand items back in only as a fallback, which recovers most of the gap (dev 0.66 / 0.88 / 0.74, test better than the old live system). What the remaining hand entries in the main path are worth is the gap between the thesaurus-only row and “no hand map” (dev Top-5 0.756 vs 0.488, test2 0.950 vs 0.550). WordHoard lowered Top-5 on every split it changed (dev 0.732 to 0.683 before the antonym cleanup below, test 0.643 to 0.571, test2 0.950 to 0.800, test3 0.600 to 0.500), so it stays optional. Removing the fix verbs that had crept into `resources/antonyms.json` for bocor/rembes (tambal, rekat) stopped every patching or gluing item from "solving bocor" and raised dev Top-5 from 0.732 to 0.756.

Acceptance queries (live): thesaurus path — *keran bocor* → selotip pipa, sealant; *wastafel mampet* → penyedot wc; *pisau tumpul* → batu asah; *banyak nyamuk* → obat nyamuk. Fallback — *kamar gelap* → senter, lampu; *dinding berjamur* → pembersih, pemutih, sikat; *meja roboh* → lem kayu, siku penguat, paku; *baut kendor* → obeng, baut. The false-positive probes *saya lapar mau makan* and *keyboard rusak* stay low-confidence.

The labeled set is small (~95), so treat absolute numbers as directional.

## Project layout

```
katalist/
├── backend/           # FastAPI + retrieval (uv)
│   ├── app/           # API, NLP, links, db
│   ├── resources/     # slang, trimmed problem_actions / antonyms / seeds, hand fallback, extras
│   ├── scripts/       # download / build / evaluate
│   └── tests/
├── frontend/          # React + Vite + Tailwind
├── deploy/            # deploy.sh + remote_update.sh (VPS)
└── Makefile
```

## Running

```bash
make setup    # backend (uv) + frontend (npm) deps
make data     # download KBBI and build senses / opposites / solves / index
make dev      # API on :8000 + web on :5173 (/dev shows scores)
make eval     # writes backend/reports/eval.md
make test
make deploy   # ship to the VPS (needs a clean tree)
```

## Live App

[https://poisonaifih.tail5d3722.ts.net/katalist/](https://poisonaifih.tail5d3722.ts.net/katalist/)

## Credits

KBBI © Badan Pengembangan dan Pembinaan Bahasa. Non-commercial academic project. Not affiliated with Tokopedia, Shopee, Blibli, or Lazada.
