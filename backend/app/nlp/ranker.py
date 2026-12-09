from __future__ import annotations

import argparse
import json
import time
from functools import lru_cache
from pathlib import Path

import numpy as np

from app import config
from app.kbbi_parser import FUNCTION_RE
from app.nlp.embed_index import encode_texts, load_embeddings, load_model, score_embeddings
from app.nlp.expand import expand
from app.nlp.normalize import normalize
from app.nlp.stem import stem_text
from app.nlp.tfidf_index import load_tfidf, score_tfidf


@lru_cache(maxsize=1)
def load_seed_words() -> set[str]:
    path = config.SEED_PATH
    if not path.is_file():
        return set()
    words = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        word = line.strip()
        if word and not word.startswith("#"):
            words.add(word)
    return words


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
    embeddings = load_embeddings(config.INDEX_DIR)
    model = load_model()
    seed = load_seed_words()
    boosts = np.zeros(len(senses), dtype=np.float32)
    for i, sense in enumerate(senses):
        boost = 0.0
        if FUNCTION_RE.search(sense.get("definition") or ""):
            boost += config.FUNCTION_BOOST
        if sense.get("label") == "Tek":
            boost += config.TEK_BOOST
        if sense.get("word") in seed:
            boost += config.SEED_BOOST
        boosts[i] = boost
    return {
        "senses": senses,
        "vectorizer": vectorizer,
        "tfidf_matrix": tfidf_matrix,
        "embeddings": embeddings,
        "model": model,
        "boosts": boosts,
    }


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
        stemmed = stem_text(query_text)
        s_tfidf = score_tfidf(stemmed, index["vectorizer"], index["tfidf_matrix"])
    else:
        s_tfidf = np.zeros(n, dtype=np.float64)
    if method in {"embedding", "hybrid"}:
        query_vec = encode_texts(index["model"], [query_text], batch_size=1)[0]
        s_emb = score_embeddings(query_vec, index["embeddings"])
    else:
        s_emb = np.zeros(n, dtype=np.float64)

    if method == "tfidf":
        scores = s_tfidf + index["boosts"]
    elif method == "embedding":
        scores = s_emb + index["boosts"]
    else:
        scores = config.ALPHA * s_tfidf + config.BETA * s_emb + index["boosts"]

    best: dict[str, tuple[float, int]] = {}
    for i, sense in enumerate(index["senses"]):
        word = sense["word"]
        score = float(scores[i])
        prev = best.get(word)
        if prev is None or score > prev[0]:
            best[word] = (score, i)

    ranked = sorted(best.items(), key=lambda item: item[1][0], reverse=True)[:top_k]
    results = []
    for word, (score, idx) in ranked:
        sense = index["senses"][idx]
        results.append(
            {
                "word": word,
                "score": round(score, 6),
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
        "low_confidence": top_score < config.LOW_CONF,
        "results": results,
    }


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
