"""Parse the raw KBBI dump into data/processed/senses.jsonl."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.kbbi_parser import assign_ids, filter_stage, is_cross_reference, parse_structured_row
from app.nlp.solves import agent_item

RAW_PATH = ROOT / "data" / "raw" / "kbbi.jsonl"
OUT_PATH = ROOT / "data" / "processed" / "senses.jsonl"
SEED_PATH = ROOT / "resources" / "seed_items.txt"
EXTRA_PATH = ROOT / "resources" / "extra_items.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_seed(path: Path) -> set[str] | None:
    if not path.is_file():
        return None
    words = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        word = line.strip()
        if word and not word.startswith("#"):
            words.add(word)
    return words


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    if not RAW_PATH.is_file():
        raise SystemExit(f"missing {RAW_PATH}; run scripts/download_kbbi.py first")
    seed = load_seed(SEED_PATH)
    if args.strict and not seed:
        raise SystemExit(f"--strict needs {SEED_PATH}")
    senses = []
    unknown: Counter[str] = Counter()
    skipped_xref = 0
    raw_words: set[str] = set()
    for row in load_jsonl(RAW_PATH):
        word = str(row.get("key") or row.get("nama") or "").strip()
        if word:
            raw_words.add(word)
        if is_cross_reference(row.get("submakna")):
            skipped_xref += 1
            continue
        sense, labels = parse_structured_row(row)
        if not sense["word"] or not sense["definition"]:
            continue
        senses.append(sense)
        unknown.update(labels)
    senses = assign_ids(senses)

    after_pos = after_label = after_function = 0
    kept = []
    for sense in senses:
        agent = agent_item(sense["definition"], raw_words)
        stage = filter_stage(sense, seed, strict=args.strict, agent=agent)
        if stage == "dropped":
            continue
        after_pos += 1
        if stage == "pos":
            continue
        after_label += 1
        if stage == "label":
            continue
        after_function += 1
        kept.append(sense)

    if seed:
        missing = sorted(seed - raw_words)
        print(f"seed words not found: {len(missing)}")
        for word in missing:
            print(word)
    if args.strict:
        print("strict: function regex and seed list")

    extras = load_jsonl(EXTRA_PATH) if EXTRA_PATH.is_file() else []
    merged = kept + extras
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as handle:
        for sense in merged:
            handle.write(json.dumps(sense, ensure_ascii=False) + "\n")

    print(f"skipped cross-references: {skipped_xref}")
    print(
        f"{len(senses)} → {after_pos} → {after_label} → {after_function} "
        f"(+ {len(extras)} extras = {len(merged)})"
    )
    print("unknown labels (top 30 by count):")
    for name, count in unknown.most_common(30):
        print(f"{count}\t{name}")


if __name__ == "__main__":
    main()
