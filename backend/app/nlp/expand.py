import json
import sys
from functools import lru_cache

from app import config
from app.nlp.stem import get_stemmer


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


@lru_cache(maxsize=1)
def load_auto_links() -> dict[str, list[dict]]:
    path = config.AUTO_LINKS_PATH
    if not path.is_file():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and "links" in payload:
        return payload["links"]
    return payload


def clear_expand_caches() -> None:
    load_problem_actions.cache_clear()
    load_auto_links.cache_clear()


def _hand_expand(text: str) -> tuple[list[str], list[str]]:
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
    return expanded_terms, item_terms


def _auto_expand(text: str, sources: set[str] | None = None) -> tuple[list[str], list[str]]:
    links = load_auto_links()
    if not links:
        return [], []
    stemmer = get_stemmer()
    expanded_terms: list[str] = []
    item_terms: list[str] = []
    seen: set[str] = set()
    seen_items: set[str] = set()
    cap = int(getattr(config, "AUTO_LINK_CAP", 6))

    for token in text.split():
        keys = [token, stemmer.stem(token) or token]
        candidates: list[dict] = []
        seen_words: set[str] = set()
        for key in keys:
            for row in links.get(key) or []:
                word = row.get("word")
                if not word or word in seen_words:
                    continue
                if sources is not None and row.get("source") not in sources:
                    continue
                seen_words.add(word)
                candidates.append(row)
        candidates.sort(key=lambda r: (-int(r.get("support") or 0), r.get("source") or "", r["word"]))
        for row in candidates[:cap]:
            word = row["word"]
            if word not in seen:
                seen.add(word)
                expanded_terms.append(word)
            if word not in seen_items:
                seen_items.add(word)
                item_terms.append(word)
    return expanded_terms, item_terms


def expand(text: str) -> tuple[str, list[str], list[str]]:
    source = (config.EXPANSION_SOURCE or "hand").lower()
    expanded_terms: list[str] = []
    item_terms: list[str] = []
    seen: set[str] = set()
    seen_items: set[str] = set()

    hand_terms: list[str] = []
    hand_items: list[str] = []
    auto_terms: list[str] = []
    auto_items: list[str] = []
    if source in ("hand", "both", "hand+antonym"):
        hand_terms, hand_items = _hand_expand(text)
    if source == "auto":
        auto_terms, auto_items = _auto_expand(text)
    elif source in ("both", "hand+antonym") and not hand_terms:
        # auto links only fill gaps when the hand map did not fire. hand+antonym skips
        # pattern links, whose keys include common words (makan, masuk, dapat).
        sources = {"antonym"} if source == "hand+antonym" else None
        auto_terms, auto_items = _auto_expand(text, sources)

    for terms, items in ((hand_terms, hand_items), (auto_terms, auto_items)):
        for term in terms:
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
