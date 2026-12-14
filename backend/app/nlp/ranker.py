from __future__ import annotations

import argparse
import json
import re
import time
from functools import lru_cache
from pathlib import Path

import numpy as np

from app import config
from app.kbbi_parser import FUNCTION_RE
from app.nlp.embed_index import encode_texts, load_embeddings, load_model, score_embeddings
from app.nlp.expand import expand
from app.nlp.normalize import load_slang, normalize
from app.nlp.solves import explain_lists, query_field_text
from app.nlp.stem import get_stemmer, get_stopwords, stem_text
from app.nlp.tfidf_index import load_tfidf, score_tfidf

GENERIC_PREFIX_RE = re.compile(r"^(peny|peng|pem|pen|per|pe)", re.I)
GENERIC_DEF_RE = re.compile(r"\b(alat|barang|benda)\s+untuk\b", re.I)
PERSON_SENSE_RE = re.compile(r"\b(tukang|jagoan|orang|pekerja)\b", re.I)
# "alat untuk me-X" and "alat yang digunakan/dipakai untuk me-X" (pengendur: mengendurkan).
CAUSE_TOOL_RE = re.compile(
    r"\b(alat|benda|barang|bahan|zat)\s+(?:yang\s+(?:digunakan|dipakai)\s+)?untuk\s+(me[a-z]+)\b", re.I
)


@lru_cache(maxsize=1)
def load_index():
    senses = []
    with config.SENSES_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                senses.append(json.loads(line))
    meta_path = config.INDEX_DIR / "senses_meta.jsonl"
    if meta_path.is_file():
        meta = []
        with meta_path.open(encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if line:
                    meta.append(json.loads(line))
        if len(meta) == len(senses):
            senses = meta
    vectorizer, tfidf_matrix = load_tfidf(config.INDEX_DIR)
    solves_vectorizer = None
    solves_matrix = None
    if (config.INDEX_DIR / "solves_vectorizer.joblib").is_file():
        solves_vectorizer, solves_matrix = load_tfidf(config.INDEX_DIR, prefix="solves")
    by_sense: dict[str, list[dict]] = {}
    if config.SOLVES_PATH.is_file():
        payload = json.loads(config.SOLVES_PATH.read_text(encoding="utf-8"))
        for rows in payload.values():
            for row in rows:
                by_sense.setdefault(row["sense_id"], []).append(row)
    embeddings = load_embeddings(config.INDEX_DIR)
    model = load_model()
    boosts = np.zeros(len(senses), dtype=np.float32)
    generic_mask = np.zeros(len(senses), dtype=bool)
    for i, sense in enumerate(senses):
        boost = 0.0
        definition = sense.get("definition") or ""
        if FUNCTION_RE.search(definition):
            boost += config.FUNCTION_BOOST
        if sense.get("label") == "Tek":
            boost += config.TEK_BOOST
        boosts[i] = boost
        word = sense.get("word") or ""
        first = word.split()[0] if word else ""
        toks = definition.split()
        if (
            GENERIC_PREFIX_RE.match(first)
            and len(toks) <= config.GENERIC_DEF_MAX_TOKENS
            and GENERIC_DEF_RE.search(definition)
        ):
            generic_mask[i] = True
    return {
        "senses": senses,
        "vectorizer": vectorizer,
        "tfidf_matrix": tfidf_matrix,
        "solves_vectorizer": solves_vectorizer,
        "solves_matrix": solves_matrix,
        "by_sense": by_sense,
        "embeddings": embeddings,
        "model": model,
        "boosts": boosts,
        "generic_mask": generic_mask,
        "words": {sense["word"] for sense in senses},
    }


def clear_index_cache() -> None:
    load_index.cache_clear()


def _match_terms(normalized: str, expanded_terms: list[str], words: set[str]) -> set[str]:
    # headword bonus only when the whole query is an indexed headword and no expansion fired
    if expanded_terms or normalized not in words:
        return set()
    return {normalized}


def _headword_bonus(word: str, match_terms: set[str]) -> float:
    if not match_terms:
        return 0.0
    if word in match_terms:
        return config.HEADWORD_MATCH_BONUS
    first = word.split()[0] if word else ""
    if first in match_terms:
        return config.HEADWORD_MATCH_BONUS * config.COMPOUND_BONUS_FACTOR
    return 0.0


def _query_stems(normalized: str) -> set[str]:
    stemmer = get_stemmer()
    stopwords = get_stopwords()
    stems: set[str] = set()
    for token in normalized.split():
        if token in stopwords:
            continue
        stemmed = stemmer.stem(token)
        if stemmed and stemmed not in stopwords:
            stems.add(stemmed)
    return stems


def _cause_not_cure_hit(definition: str, query_stems: set[str]) -> bool:
    # "alat|benda untuk me<X>" where X stems to a query problem word (robek→merobek).
    # "agar tidak bocor" does not match this pattern.
    if not definition or not query_stems:
        return False
    stemmer = get_stemmer()
    for match in CAUSE_TOOL_RE.finditer(definition):
        verb_stem = stemmer.stem(match.group(2))
        if verb_stem in query_stems:
            return True
    return False


def _function_sense(sense: dict) -> bool:
    return FUNCTION_RE.search(sense.get("definition") or "") is not None


def _display_sense_key(sense: dict, base_score: float) -> tuple:
    # prefer function-regex senses; demote colloquial person senses
    definition = sense.get("definition") or ""
    person = sense.get("label") == "cak" or bool(PERSON_SENSE_RE.search(definition))
    return (1 if _function_sense(sense) else 0, 0 if person else 1, base_score)


def _embedding_scores(
    index: dict,
    normalized: str,
    query_text: str,
    expanded_terms: list[str],
) -> np.ndarray:
    model = index["model"]
    embeddings = index["embeddings"]
    if not config.USE_QUERY_WEIGHTING or not expanded_terms:
        query_vec = encode_texts(model, [query_text], batch_size=1)[0]
        return score_embeddings(query_vec, embeddings)
    action_text = " ".join(expanded_terms)
    vecs = encode_texts(model, [normalized, action_text], batch_size=2)
    w = config.W_EXP
    query_vec = (1.0 - w) * vecs[0] + w * vecs[1]
    norm = np.linalg.norm(query_vec)
    if norm > 0:
        query_vec = query_vec / norm
    return score_embeddings(query_vec.astype(np.float32), embeddings)


def _tfidf_query_text(query_text: str, expanded_terms: list[str]) -> str:
    if not config.USE_QUERY_WEIGHTING or not expanded_terms:
        return stem_text(query_text)
    # weight expanded terms higher by repeating them
    extra = " ".join(expanded_terms * max(1, config.TFIDF_EXPAND_REPEAT))
    return stem_text(f"{query_text} {extra}")


def search(
    query: str,
    method: str = "hybrid",
    expand_query: bool = True,
    top_k: int = config.TOP_K,
) -> dict:
    if method not in {"tfidf", "embedding", "hybrid"}:
        raise ValueError(f"unknown method: {method}")
    index = load_index()
    normalized = normalize(query)
    expanded_terms: list[str] = []
    query_text = normalized
    if expand_query:
        query_text, expanded_terms = expand(normalized)

    n = len(index["senses"])
    scores = np.zeros(n, dtype=np.float64)
    if method in {"tfidf", "hybrid"}:
        stemmed = _tfidf_query_text(query_text, expanded_terms)
        s_tfidf = score_tfidf(stemmed, index["vectorizer"], index["tfidf_matrix"])
    else:
        s_tfidf = np.zeros(n, dtype=np.float64)
    if method in {"embedding", "hybrid"}:
        s_emb = _embedding_scores(index, normalized, query_text, expanded_terms)
    else:
        s_emb = np.zeros(n, dtype=np.float64)

    if method == "tfidf":
        scores = s_tfidf + index["boosts"]
    elif method == "embedding":
        scores = s_emb + index["boosts"]
    else:
        scores = config.ALPHA * s_tfidf + config.BETA * s_emb + index["boosts"]
        if index.get("solves_matrix") is not None and config.GAMMA:
            field_query = query_field_text(
                normalized,
                expanded_terms,
                load_slang(),
                index["solves_vectorizer"].vocabulary_,
                config.SOLVES_QUERY_REPEAT,
            )
            if field_query:
                s_solves = score_tfidf(
                    field_query, index["solves_vectorizer"], index["solves_matrix"]
                )
                scores = scores + config.GAMMA * s_solves

    if config.USE_GENERIC_PENALTY:
        scores = scores - config.GENERIC_PENALTY * index["generic_mask"].astype(np.float64)

    match_terms = (
        _match_terms(normalized, expanded_terms, index["words"])
        if config.USE_HEADWORD_MATCH
        else set()
    )
    query_stems = _query_stems(normalized) if config.USE_CAUSE_NOT_CURE else set()

    # word score may include headword bonus; matched_sense picks best eligible sense
    best_score: dict[str, float] = {}
    best_sense: dict[str, tuple[tuple, int]] = {}
    for i, sense in enumerate(index["senses"]):
        word = sense["word"]
        base = float(scores[i])
        if query_stems and _cause_not_cure_hit(sense.get("definition") or "", query_stems):
            base -= config.CAUSE_NOT_CURE_PENALTY
        word_score = base + (_headword_bonus(word, match_terms) if match_terms else 0.0)
        if word not in best_score or word_score > best_score[word]:
            best_score[word] = word_score
        display_key = _display_sense_key(sense, base)
        prev = best_sense.get(word)
        if prev is None or display_key > prev[0]:
            best_sense[word] = (display_key, i)

    # Only explain with problems this query is about; an item's full SOLVES list carries
    # thesaurus noise (lampu "solves" beku, beloh, ... via opposites of terang).
    query_terms = _query_stems(normalized) | set(normalized.split()) | set(expanded_terms)
    by_sense = index.get("by_sense", {})

    def _solves_match(word: str) -> bool:
        sense_id = index["senses"][best_sense[word][1]]["id"]
        return any(r.get("solves") and set(r["solves"].split()) & query_terms for r in by_sense.get(sense_id, []))

    # Main logic: KBBI SOLVES/DOES + thesaurus opposites. The hand item list is only a
    # fallback, used when that answer is not confident (low score, or the top item does
    # not explicitly solve a problem named in the query).
    fallback = False
    fallback_items: list[str] = []
    if config.USE_HAND_FALLBACK and best_score:
        top_word = max(best_score, key=best_score.get)
        confident = best_score[top_word] >= config.LOW_CONF and _solves_match(top_word)
        if not confident:
            items = _hand_fallback_items(normalized)
            fallback_items = items
            for word in items:
                if word in best_score:
                    best_score[word] += config.HAND_FALLBACK_BONUS
                    fallback = True

    ranked = sorted(best_score.items(), key=lambda item: item[1], reverse=True)[:top_k]
    results = []
    for word, score in ranked:
        idx = best_sense[word][1]
        sense = index["senses"][idx]
        rows = [
            r for r in index.get("by_sense", {}).get(sense["id"], [])
            if not r.get("solves") or set(r["solves"].split()) & query_terms
        ]
        solves, does = explain_lists(rows)
        results.append(
            {
                "word": word,
                "score": round(score, 6),
                "solves": solves,
                "does": does,
                "matched_sense": {
                    "id": sense["id"],
                    "label": sense.get("label"),
                    "definition": sense.get("definition"),
                },
            }
        )
    top_score = results[0]["score"] if results else 0.0
    return {
        "query": query,
        "normalized": normalized,
        "expanded_terms": expanded_terms,
        # an answer the fallback list vouches for is not "unsure", even with a lower score
        "low_confidence": top_score < config.LOW_CONF
        and not (fallback and results and results[0]["word"] in fallback_items),
        "fallback": fallback,
        "results": results,
    }


@lru_cache(maxsize=1)
def _load_hand_fallback() -> dict[str, list[str]]:
    path = config.HAND_FALLBACK_PATH
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _hand_fallback_items(normalized: str) -> list[str]:
    mapping = _load_hand_fallback()
    tokens = normalized.split()
    keys = set(tokens) | {f"{a} {b}" for a, b in zip(tokens, tokens[1:])}
    items: list[str] = []
    for key in keys:
        for word in mapping.get(key, []):
            if word not in items:
                items.append(word)
    return items


def _print_result(payload: dict) -> None:
    print(f"query: {payload['query']}")
    print(f"normalized: {payload['normalized']}")
    print(f"expanded_terms: {', '.join(payload['expanded_terms']) or '-'}")
    print(f"low_confidence: {payload['low_confidence']}")
    for item in payload["results"]:
        definition = item["matched_sense"]["definition"] or ""
        if len(definition) > 100:
            definition = definition[:97] + "..."
        print(
            f"{item['score']:.4f}\t{item['word']}\t{item['matched_sense']['id']}\t{definition}"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--method", choices=["tfidf", "embedding", "hybrid"], default="hybrid")
    parser.add_argument("--no-expand", action="store_true")
    parser.add_argument("-k", type=int, default=config.TOP_K)
    args = parser.parse_args()
    started = time.perf_counter()
    payload = search(args.query, method=args.method, expand_query=not args.no_expand, top_k=args.k)
    _print_result(payload)
    print(f"latency_ms: {(time.perf_counter() - started) * 1000:.1f}")


if __name__ == "__main__":
    main()
