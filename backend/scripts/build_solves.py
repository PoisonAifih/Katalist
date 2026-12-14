"""Extract item-side SOLVES/DOES from senses.jsonl → data/processed/solves.json."""

from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.nlp.solves import extract_sense, problem_vocab, sense_eligible

OUT_PATH = ROOT / "data" / "processed" / "solves.json"
ANTONYMS_PATH = ROOT / "resources" / "antonyms.json"
EXTRA_PATH = ROOT / "resources" / "extra_items.jsonl"
SAMPLE_SEED = 10
SAMPLE_N = 40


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


def load_antonyms(path: Path) -> dict[str, list[str]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and "antonyms" in payload:
        payload = payload["antonyms"]
    return {str(k): [str(x) for x in v] for k, v in payload.items()}


def main() -> None:
    if not config.SENSES_PATH.is_file():
        raise SystemExit(f"missing {config.SENSES_PATH}; run scripts/build_senses.py first")
    senses = load_jsonl(config.SENSES_PATH)
    antonyms = load_antonyms(ANTONYMS_PATH)
    seed = load_seed(config.SEED_PATH)
    extras = {row["word"] for row in load_jsonl(EXTRA_PATH)} if EXTRA_PATH.is_file() else set()
    headwords = {sense["word"] for sense in senses if sense.get("word")}
    headwords |= {part for word in list(headwords) for part in word.split()}
    for problem, ants in antonyms.items():
        headwords.add(problem)
        headwords.update(ants)
    actions = json.loads(config.PROBLEM_ACTIONS_PATH.read_text(encoding="utf-8"))
    problem_keys = set(actions)
    for entry in actions.values():
        if isinstance(entry, dict):
            problem_keys.update(entry.get("actions") or [])
            headwords.update(entry.get("actions") or [])
        else:
            headwords.update(entry)
    vocab = problem_vocab(antonyms, problem_keys)

    by_word: dict[str, list[dict]] = defaultdict(list)
    senses_with_solves = 0
    senses_with_does = 0
    skipped = 0
    problem_items: dict[str, set[str]] = defaultdict(set)

    for sense in senses:
        if not sense_eligible(sense, seed, extras):
            skipped += 1
            continue
        rows = extract_sense(sense, antonyms, headwords, vocab)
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
    sample = rng.sample(sample_pool, min(SAMPLE_N, len(sample_pool)))

    payload = dict(sorted(by_word.items()))
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"senses: {len(senses)}")
    print(f"skipped ineligible: {skipped}")
    print(f"senses with SOLVES: {senses_with_solves}")
    print(f"senses with DOES: {senses_with_does}")
    print(f"words with SOLVES: {words_with_solves}")
    print(f"words with DOES: {words_with_does}")
    print("top 30 problems by item count:")
    for problem, count in top_problems:
        print(f"  {count}\t{problem}")
    print(f"sample {len(sample)} (seed={SAMPLE_SEED}) for product-owner review:")
    for word, solves, phrase, pattern, sense_id in sample:
        print(f"  {word}\t{solves}\t{phrase}\t{pattern}\t{sense_id}")
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
