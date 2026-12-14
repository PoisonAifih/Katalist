import json
from functools import lru_cache

from app import config


@lru_cache(maxsize=1)
def load_problem_actions() -> dict:
    if not config.PROBLEM_ACTIONS_PATH.is_file():
        return {}
    return json.loads(config.PROBLEM_ACTIONS_PATH.read_text(encoding="utf-8"))


def clear_expand_caches() -> None:
    load_problem_actions.cache_clear()


def expand(text: str) -> tuple[str, list[str]]:
    # problem word → fix verbs (bocor → tambal); bigram keys win over unigrams
    mapping = load_problem_actions()
    expanded_terms: list[str] = []
    seen: set[str] = set()
    tokens = text.split()
    i = 0
    while i < len(tokens):
        bigram = f"{tokens[i]} {tokens[i + 1]}" if i + 1 < len(tokens) else None
        if bigram and bigram in mapping:
            key = bigram
            i += 2
        else:
            key = tokens[i]
            i += 1
        for term in (mapping.get(key) or {}).get("actions", []):
            if term not in seen:
                seen.add(term)
                expanded_terms.append(term)
    if not expanded_terms:
        return text, []
    return f"{text} {' '.join(expanded_terms)}", expanded_terms
