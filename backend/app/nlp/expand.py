import json
from functools import lru_cache

from app import config


@lru_cache(maxsize=1)
def load_problem_actions() -> dict[str, list[str]]:
    return json.loads(config.PROBLEM_ACTIONS_PATH.read_text(encoding="utf-8"))


def expand(text: str) -> tuple[str, list[str]]:
    actions = load_problem_actions()
    tokens = text.split()
    expanded_terms: list[str] = []
    seen: set[str] = set()
    i = 0
    while i < len(tokens):
        bigram = f"{tokens[i]} {tokens[i + 1]}" if i + 1 < len(tokens) else None
        if bigram and bigram in actions:
            for term in actions[bigram]:
                if term not in seen:
                    seen.add(term)
                    expanded_terms.append(term)
            i += 2
            continue
        word = tokens[i]
        if word in actions:
            for term in actions[word]:
                if term not in seen:
                    seen.add(term)
                    expanded_terms.append(term)
        i += 1
    if not expanded_terms:
        return text, []
    return f"{text} {' '.join(expanded_terms)}", expanded_terms
