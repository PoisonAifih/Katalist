"""Build problem → opposites from WordNet (OMW-id + OMW-en) and optionally WordHoard.

Build time only. WordHoard calls are cached in data/raw/wordhoard_cache.json.
Output: data/processed/opposites.json {"wordnet": {w: [..]}, "wordhoard": {w: [..]}, "stats": {...}}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.nlp.solves import pattern_solves

OUT_PATH = ROOT / "data" / "processed" / "opposites.json"
CACHE_PATH = ROOT / "data" / "raw" / "wordhoard_cache.json"
EVAL_PATH = ROOT / "tests" / "eval_set.jsonl"
HAND_PATHS = (ROOT / "resources" / "problem_actions.json", ROOT / "resources" / "antonyms.json")
WORD_RE = re.compile(r"^[a-z]{3,}$")
DELAY = 1.0
MAX_SYNSETS = 2
STREAK_LIMIT = 8
BACKOFF = 90
MAX_BACKOFFS = 6
ADJ = ('a', 's')  # problems are states: adjective pairs only, verb pairs flood the index


# vocabulary
def problem_vocabulary() -> set[str]:
    vocab: set[str] = set()
    if config.SENSES_PATH.is_file():
        with config.SENSES_PATH.open(encoding="utf-8") as handle:
            for line in handle:
                sense = json.loads(line)
                for _name, problem, _phrase in pattern_solves(sense.get("definition") or ""):
                    vocab.update(problem.split())
    if EVAL_PATH.is_file():
        for line in EVAL_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip():
                vocab.update(json.loads(line)["query"].lower().split())
    for path in HAND_PATHS:
        if path.is_file():
            vocab.update(json.loads(path.read_text(encoding="utf-8")))
    return {w for w in vocab if WORD_RE.match(w)}


# wordnet
def load_wordnets():
    import wn

    return wn.Wordnet("omw-id:2.0"), wn.Wordnet("omw-en31:2.0")


def clean(lemmas) -> set[str]:
    return {lem.lower() for lem in lemmas if WORD_RE.match(lem.lower())}


def wordnet_maps(id_wn, en_wn):
    id_by_ili: dict[str, list] = defaultdict(list)
    for ss in id_wn.synsets():
        if ss.ili:
            id_by_ili[ss.ili].append(ss)
    en_by_ili: dict[str, list] = defaultdict(list)
    for ss in en_wn.synsets():
        if ss.ili:
            en_by_ili[ss.ili].append(ss)
    return id_by_ili, en_by_ili


def id_lemmas(ili_list, id_by_ili, adjectives_only=False) -> set[str]:
    out: set[str] = set()
    for ili in ili_list:
        for ss in id_by_ili.get(ili, ()):
            if adjectives_only and ss.pos not in ADJ:
                continue
            out |= clean(ss.lemmas())
    return out


def wordnet_opposites(id_by_ili, en_by_ili) -> dict[str, set[str]]:
    result: dict[str, set[str]] = defaultdict(set)
    for ili, id_synsets in id_by_ili.items():
        ants: set[str] = set()
        if not any(ss.pos in ADJ for ss in id_synsets):
            continue
        for en_ss in en_by_ili.get(ili, ()):
            for sense in en_ss.senses():
                for ant in sense.get_related("antonym"):
                    ant_ili = ant.synset().ili
                    ants |= id_lemmas([ant_ili], id_by_ili, adjectives_only=True)
        if not ants:
            continue
        for ss in id_synsets:
            if ss.pos not in ADJ:
                continue
            for lemma in clean(ss.lemmas()):
                result[lemma] |= ants - {lemma}
    return {k: v for k, v in result.items() if v}


# wordhoard
def load_cache() -> dict[str, list[str]]:
    if CACHE_PATH.is_file():
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    return {}


class RateLimited(Exception):
    pass


def fetch_antonyms(word: str, cache: dict[str, list[str]], stats: dict) -> list[str]:
    if word in cache:
        stats["cache_hits"] += 1
        return cache[word]
    from wordhoard import Antonyms

    time.sleep(DELAY)
    try:
        found = Antonyms(word).find_antonyms()
    except (Exception, SystemExit) as exc:
        stats["errors"] += 1
        print(f"wordhoard {word}: {exc!r}", file=sys.stderr)
        found = None
    if not found:
        # None means "nothing found" or a throttled/failed request; neither is cached so a later run retries
        stats["empty"] += 1
        stats["empty_streak"] += 1
        if stats["empty_streak"] >= STREAK_LIMIT:
            stats["backoffs"] += 1
            if stats["backoffs"] > MAX_BACKOFFS:
                raise RateLimited(word)
            print(f"wordhoard: {STREAK_LIMIT} empty answers in a row, sleeping {BACKOFF}s", file=sys.stderr)
            time.sleep(BACKOFF)
            stats["empty_streak"] = 0
        return []
    stats["empty_streak"] = 0
    stats["requests"] += 1
    cache[word] = sorted({str(x).lower() for x in found})
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return cache[word]


def wordhoard_opposites(vocab, id_wn, id_by_ili, en_wn, stats, cache_only=False) -> dict[str, set[str]]:
    cache = load_cache()
    result: dict[str, set[str]] = defaultdict(set)
    with_english = 0
    mapped_total = 0
    for word in sorted(vocab):
        ilis = {ss.ili for ss in id_wn.synsets(word) if ss.ili}
        english: set[str] = set()
        # head lemma of the first MAX_SYNSETS english synsets keeps the request count bounded
        for ili in sorted(ilis)[:MAX_SYNSETS]:
            for en_ss in en_wn.synsets(ili=ili)[:1]:
                english |= {lem.lower() for lem in en_ss.lemmas()[:1] if WORD_RE.match(lem.lower())}
        if not english:
            continue
        with_english += 1
        for en_word in sorted(english):
            if cache_only and en_word not in cache:
                continue
            for ant in fetch_antonyms(en_word, cache, stats):
                if not WORD_RE.match(ant):
                    continue
                back = id_lemmas({ss.ili for ss in en_wn.synsets(ant) if ss.ili}, id_by_ili, adjectives_only=True) - {word}
                if back:
                    mapped_total += len(back)
                    result[word] |= back
    stats["vocab_with_english"] = with_english
    stats["mapped_pairs"] = mapped_total
    return {k: v for k, v in result.items() if v}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wordhoard", action="store_true", help="add WordHoard antonyms (cached, 1 s between requests)")
    parser.add_argument("--cache-only", action="store_true", help="with --wordhoard: use cached answers, no requests")
    args = parser.parse_args()

    try:
        id_wn, en_wn = load_wordnets()
    except Exception as exc:
        raise SystemExit(f"wordnet lexicons missing ({exc}); run: python -m wn download omw-id:2.0 omw-en31:2.0")
    id_by_ili, en_by_ili = wordnet_maps(id_wn, en_wn)
    wn_ops = wordnet_opposites(id_by_ili, en_by_ili)
    vocab = problem_vocabulary()
    stats = {
        "vocab": len(vocab),
        "wordnet_words": len(wn_ops),
        "wordnet_vocab_hits": len(vocab & set(wn_ops)),
        "requests": 0,
        "cache_hits": 0,
        "errors": 0,
        "empty": 0,
        "empty_streak": 0,
        "backoffs": 0,
    }

    wh_ops: dict[str, set[str]] = {}
    if not args.wordhoard:
        stats["wordhoard"] = "off (pass --wordhoard)"
    else:
        try:
            import wordhoard  # noqa: F401
        except ImportError:
            stats["wordhoard"] = "not installed, skipped"
        else:
            try:
                wh_ops = wordhoard_opposites(vocab, id_wn, id_by_ili, en_wn, stats, args.cache_only)
                stats["wordhoard"] = "ok"
            except RateLimited as exc:
                stats["wordhoard"] = f"rate limited at {exc}, partial cache; rerun later to continue"
                wh_ops = wordhoard_opposites(vocab, id_wn, id_by_ili, en_wn, stats, True)
            known = vocab | set(wn_ops)
            stats["wordhoard_words"] = len(wh_ops)
            stats["wordhoard_antonyms_known_problem_words"] = len(
                {a for ants in wh_ops.values() for a in ants if a in known}
            )

    payload = {
        "wordnet": {k: sorted(v) for k, v in sorted(wn_ops.items())},
        "wordhoard": {k: sorted(v) for k, v in sorted(wh_ops.items())},
        "stats": stats,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for key, value in stats.items():
        print(f"{key}: {value}")
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
