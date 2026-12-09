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


@lru_cache(maxsize=1)
def load_buyable_words() -> set[str]:
    words: set[str] = set()
    if config.SEED_PATH.is_file():
        for line in config.SEED_PATH.read_text(encoding="utf-8").splitlines():
            word = line.strip()
            if word and not word.startswith("#"):
                words.add(word)
    extra = config.ROOT / "resources" / "extra_items.jsonl"
    if extra.is_file():
        with extra.open(encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if line:
                    words.add(json.loads(line)["word"])
    return words


@lru_cache(maxsize=1)
def load_sense_words() -> set[str]:
    if not config.SENSES_PATH.is_file():
        return set()
    words: set[str] = set()
    with config.SENSES_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                words.add(json.loads(line)["word"])
    return words


def clear_links_cache() -> None:
    load_compounds.cache_clear()
    load_context_words.cache_clear()
    load_buyable_words.cache_clear()
    load_sense_words.cache_clear()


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
    # single-token buyable seeds only (avoid "penyedot wc wastafel")
    if " " in word or word not in load_buyable_words():
        return None
    q = (query or "").lower()
    word_l = word.lower()
    tokens = set(q.split())
    for ctx in load_context_words():
        ctx_l = ctx.lower()
        if ctx_l == word_l or ctx_l in word_l.split():
            continue
        if " " in ctx:
            hit = ctx_l in q
        else:
            hit = ctx_l in tokens
        if hit:
            return f"{word} {ctx}"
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
    sense_words = load_sense_words()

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
        # only compounds that survived sense filters (noun + label + function)
        if compound in sense_words:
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
