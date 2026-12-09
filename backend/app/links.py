from __future__ import annotations

import json
from functools import lru_cache
from urllib.parse import quote, quote_plus

from app import config


@lru_cache(maxsize=1)
def load_compounds() -> dict[str, list[str]]:
    path = config.COMPOUNDS_PATH
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_context_words() -> list[str]:
    path = config.CONTEXT_WORDS_PATH
    if not path.is_file():
        return []
    words = []
    for line in path.read_text(encoding="utf-8").splitlines():
        word = line.strip()
        if word and not word.startswith("#"):
            words.append(word)
    return words


def clear_links_cache() -> None:
    load_compounds.cache_clear()
    load_context_words.cache_clear()


def marketplace_urls(term: str) -> dict[str, str]:
    q = quote_plus(term)
    path_q = quote(term, safe="")
    return {
        "term": term,
        "tokopedia": f"https://www.tokopedia.com/search?st=product&q={q}",
        "shopee": f"https://shopee.co.id/search?keyword={q}",
        "blibli": f"https://www.blibli.com/cari/{path_q}",
        "lazada": f"https://www.lazada.co.id/catalog/?q={q}",
    }


def _context_variant(word: str, query: str) -> str | None:
    q = (query or "").lower()
    # file order is preference; only use whole-token / phrase hits
    tokens = set(q.split())
    for ctx in load_context_words():
        if " " in ctx:
            hit = ctx in q
        else:
            hit = ctx in tokens
        if hit:
            variant = f"{word} {ctx}"
            if variant != word:
                return variant
    return None


def _usable_variant(word: str, term: str | None, *, max_tokens: int = 4) -> str | None:
    if not term:
        return None
    text = term.strip()
    if text.lower() == word.lower():
        return None
    if not text.lower().startswith(word.lower() + " "):
        return None
    if len(text.split()) > max_tokens:
        return None
    if any(ch in text for ch in "()[]{}"):
        return None
    return text


def build_variants(
    word: str,
    sense: dict,
    query: str = "",
    *,
    max_extra: int = 3,
) -> list[str]:
    ordered: list[str] = []
    seen = {word.lower()}

    def add(term: str | None) -> None:
        cleaned = _usable_variant(word, term)
        if not cleaned:
            return
        key = cleaned.lower()
        if key in seen:
            return
        seen.add(key)
        ordered.append(cleaned)

    add(_context_variant(word, query))
    for example in sense.get("examples") or []:
        add(example)
    for compound in load_compounds().get(word, []):
        add(compound)
    return ordered[:max_extra]


def build_links(word: str, variants: list[str]) -> list[dict[str, str]]:
    terms: list[str] = []
    seen: set[str] = set()
    for term in [word, *variants]:
        key = term.lower()
        if key in seen:
            continue
        seen.add(key)
        terms.append(term)
    return [marketplace_urls(term) for term in terms]
