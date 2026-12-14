"""Extract item-side SOLVES/DOES from senses.jsonl → data/processed/solves.json."""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.nlp.solves import extract_sense, problem_vocab, reverse_sources

OUT_PATH = ROOT / "data" / "processed" / "solves.json"
HAND_ANTONYMS_PATH = ROOT / "resources" / "antonyms.json"
OPPOSITES_PATH = ROOT / "data" / "processed" / "opposites.json"
SAMPLE_SEED = 10
SAMPLE_N = 40
SAMPLE_WORDHOARD = 10


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_sources(use_wordhoard: bool) -> dict[str, dict[str, list[str]]]:
    if not OPPOSITES_PATH.is_file():
        raise SystemExit(f"missing {OPPOSITES_PATH}; run scripts/build_opposites.py first")
    payload = json.loads(OPPOSITES_PATH.read_text(encoding="utf-8"))
    sources = {"antonym": payload["wordnet"]}
    if use_wordhoard and payload.get("wordhoard"):
        sources["wordhoard"] = payload["wordhoard"]
    if HAND_ANTONYMS_PATH.is_file():
        sources["hand"] = json.loads(HAND_ANTONYMS_PATH.read_text(encoding="utf-8"))
    return sources


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wordhoard", action="store_true", help="also use the WordHoard opposites")
    args = parser.parse_args()
    if not config.SENSES_PATH.is_file():
        raise SystemExit(f"missing {config.SENSES_PATH}; run scripts/build_senses.py first")
    senses = load_jsonl(config.SENSES_PATH)
    sources = load_sources(args.wordhoard)
    headwords = {sense["word"] for sense in senses if sense.get("word")}
    headwords |= {part for word in list(headwords) for part in word.split()}
    problem_keys: set[str] = set()
    for ops in sources.values():
        for problem, ants in ops.items():
            headwords.add(problem)
            headwords.update(ants)
    if config.PROBLEM_ACTIONS_PATH.is_file():
        actions = json.loads(config.PROBLEM_ACTIONS_PATH.read_text(encoding="utf-8"))
        problem_keys.update(actions)
        for entry in actions.values():
            problem_keys.update(entry.get("actions") or [])
            headwords.update(entry.get("actions") or [])
    vocab = problem_vocab(sources, problem_keys)
    revs = reverse_sources(sources)

    by_word: dict[str, list[dict]] = defaultdict(list)
    senses_with_solves = 0
    senses_with_does = 0
    problem_items: dict[str, set[str]] = defaultdict(set)

    for sense in senses:
        rows = extract_sense(sense, revs, headwords, vocab)
        if not rows:
            continue
        word = sense["word"]
        by_word[word].extend(rows)
        solves = {row["solves"] for row in rows if row.get("solves")}
        does = {row["does"] for row in rows if row.get("does")}
        if solves:
            senses_with_solves += 1
            for problem in solves:
                problem_items[problem].add(word)
        if does:
            senses_with_does += 1

    words_with_solves = sum(
        1 for rows in by_word.values() if any(row.get("solves") for row in rows)
    )
    words_with_does = sum(
        1 for rows in by_word.values() if any(row.get("does") for row in rows)
    )
    top_problems = Counter({p: len(words) for p, words in problem_items.items()}).most_common(30)

    sample_pool = [
        (word, row["solves"], row["phrase"], row["pattern"], row["sense_id"])
        for word, rows in by_word.items()
        for row in rows
        if row.get("solves")
    ]
    rng = random.Random(SAMPLE_SEED)
    wordhoard_pool = [row for row in sample_pool if row[3] == "wordhoard"]
    other_pool = [row for row in sample_pool if row[3] != "wordhoard"]
    take = min(SAMPLE_WORDHOARD, len(wordhoard_pool))
    sample = rng.sample(wordhoard_pool, take)
    sample += rng.sample(other_pool, min(SAMPLE_N - take, len(other_pool)))

    payload = dict(sorted(by_word.items()))
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"senses: {len(senses)}")
    print(f"senses with SOLVES: {senses_with_solves}")
    print(f"senses with DOES: {senses_with_does}")
    print(f"words with SOLVES: {words_with_solves}")
    print(f"words with DOES: {words_with_does}")
    print("top 30 problems by item count:")
    for problem, count in top_problems:
        print(f"  {count}\t{problem}")
    print(f"sample {len(sample)} (seed={SAMPLE_SEED}) for product-owner review:")
    definitions = {sense["id"]: sense.get("definition") or "" for sense in senses}
    for word, solves, phrase, pattern, sense_id in sample:
        print(f"  {word}\t{solves}\t{phrase}\t{pattern}\t{definitions.get(sense_id, '')[:90]}")
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
