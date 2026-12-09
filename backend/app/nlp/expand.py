import json
import sys
from functools import lru_cache

from app import config


def _entry_terms(entry: dict | list) -> tuple[list[str], list[str]]:
    # legacy list → all actions; new shape → actions + items
    if isinstance(entry, list):
        return [str(t) for t in entry], []
    actions = [str(t) for t in entry.get("actions") or []]
    items = [str(t) for t in entry.get("items") or []]
    return actions, items


def _warn_missing_items(mapping: dict) -> None:
    if not config.SENSES_PATH.is_file():
        return
    words: set[str] = set()
    with config.SENSES_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                words.add(json.loads(line)["word"])
    for problem, entry in mapping.items():
        _, items = _entry_terms(entry)
        for item in items:
            if item not in words:
                print(
                    f"warning: problem_actions item not in senses: {problem} → {item}",
                    file=sys.stderr,
                )


@lru_cache(maxsize=1)
def load_problem_actions() -> dict:
    mapping = json.loads(config.PROBLEM_ACTIONS_PATH.read_text(encoding="utf-8"))
    _warn_missing_items(mapping)
    return mapping


def expand(text: str) -> tuple[str, list[str], list[str]]:
    mapping = load_problem_actions()
    expanded_terms: list[str] = []
    item_terms: list[str] = []
    seen: set[str] = set()
    seen_items: set[str] = set()
    tokens = text.split()
    i = 0
    while i < len(tokens):
        bigram = f"{tokens[i]} {tokens[i + 1]}" if i + 1 < len(tokens) else None
        keys: list[str] = []
        if bigram and bigram in mapping:
            keys.append(bigram)
            i += 2
        else:
            word = tokens[i]
            if word in mapping:
                keys.append(word)
            i += 1
        for key in keys:
            actions, items = _entry_terms(mapping[key])
            for term in actions + items:
                if term not in seen:
                    seen.add(term)
                    expanded_terms.append(term)
            for term in items:
                if term not in seen_items:
                    seen_items.add(term)
                    item_terms.append(term)
    if not expanded_terms:
        return text, [], []
    return f"{text} {' '.join(expanded_terms)}", expanded_terms, item_terms
