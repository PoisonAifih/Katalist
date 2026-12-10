"""Build data/processed/auto_links.json from antonyms + KBBI definition patterns."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.nlp.auto_links import DEFAULT_STOPLIST, build_links

ANTONYMS_PATH = config.ROOT / "data" / "processed" / "antonyms.json"
# bridge uses the small reviewed list for precision; OMW lives in processed for coverage notes
REVIEWED_ANTONYMS_PATH = config.ROOT / "resources" / "antonyms.json"
OUT_PATH = config.ROOT / "data" / "processed" / "auto_links.json"
EXTRA_PATH = config.ROOT / "resources" / "extra_items.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_seed(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    words = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        word = line.strip()
        if word and not word.startswith("#"):
            words.add(word)
    return words


def load_extras(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return {row["word"] for row in load_jsonl(path) if row.get("word")}


def load_antonyms(path: Path) -> dict[str, list[str]]:
    if not path.is_file():
        raise SystemExit(f"missing {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and "antonyms" in payload:
        return {str(k): [str(x) for x in v] for k, v in payload["antonyms"].items()}
    if isinstance(payload, dict) and "surface" in payload:
        return {str(k): [str(x) for x in v] for k, v in payload["surface"].items()}
    return {str(k): [str(x) for x in v] for k, v in payload.items()}


def main() -> None:
    if not config.SENSES_PATH.is_file():
        raise SystemExit(f"missing {config.SENSES_PATH}; run scripts/build_senses.py first")
    senses = load_jsonl(config.SENSES_PATH)
    # prefer reviewed list for the bridge (precision); fall back to processed
    if REVIEWED_ANTONYMS_PATH.is_file():
        antonyms = load_antonyms(REVIEWED_ANTONYMS_PATH)
        antonym_source = "reviewed"
    else:
        antonyms = load_antonyms(ANTONYMS_PATH)
        antonym_source = "processed"
    seed = load_seed(config.SEED_PATH)
    extras = load_extras(EXTRA_PATH)

    links = build_links(senses, antonyms, seed=seed, extras=extras, stoplist=DEFAULT_STOPLIST)

    by_source = {"antonym": 0, "pattern": 0}
    for rows in links.values():
        for row in rows:
            by_source[row["source"]] = by_source.get(row["source"], 0) + 1

    payload = {
        "antonym_source": antonym_source,
        "stoplist": sorted(DEFAULT_STOPLIST),
        "stats": {
            "problems": len(links),
            "links": sum(len(v) for v in links.values()),
            "by_source": by_source,
        },
        "links": links,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["stats"], ensure_ascii=False))
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
