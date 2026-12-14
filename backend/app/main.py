from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.db import init_db, log_query, store_feedback
from app.links import build_links, build_variants
from app.nlp.ranker import load_index, search
from app.schemas import (
    FeedbackRequest,
    HealthResponse,
    SearchRequest,
    SearchResponse,
    SearchResult,
    WordDetailResponse,
    WordSense,
)

logger = logging.getLogger("katalist")
logging.basicConfig(level=logging.INFO)

_state: dict = {"ready": False, "error": None}


def _index_ready() -> bool:
    needed = [
        config.SENSES_PATH,
        config.INDEX_DIR / "tfidf_vectorizer.joblib",
        config.INDEX_DIR / "tfidf_matrix.npz",
        config.INDEX_DIR / "embeddings.npy",
        config.INDEX_DIR / "solves_vectorizer.joblib",
        config.INDEX_DIR / "solves_matrix.npz",
        config.SOLVES_PATH,
    ]
    return all(path.is_file() for path in needed)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if not _index_ready():
        _state["ready"] = False
        _state["error"] = "index missing; run scripts/build_index.py"
        logger.warning(_state["error"])
    else:
        load_index()
        _state["ready"] = True
        _state["error"] = None
        logger.info("index warmed (%s senses)", len(load_index()["senses"]))
    yield


app = FastAPI(title="Katalist", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _require_index() -> dict:
    if not _state["ready"]:
        raise HTTPException(
            status_code=503,
            detail=_state["error"] or "index missing; run scripts/build_index.py",
        )
    return load_index()


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    if not _state["ready"]:
        raise HTTPException(
            status_code=503,
            detail=_state["error"] or "index missing; run scripts/build_index.py",
        )
    index = load_index()
    return HealthResponse(status="ok", senses=len(index["senses"]))


@app.post("/api/search", response_model=SearchResponse)
def api_search(body: SearchRequest) -> SearchResponse:
    index = _require_index()
    by_id = {s["id"]: s for s in index["senses"]}
    started = time.perf_counter()
    payload = search(body.query, method=body.method, top_k=body.top_k)
    results: list[SearchResult] = []
    for item in payload["results"]:
        sense = item["matched_sense"]
        sense_full = by_id.get(sense["id"], sense)
        variants = build_variants(item["word"], sense_full, payload["normalized"])
        links = build_links(item["word"], variants)
        results.append(
            SearchResult(
                word=item["word"],
                score=item["score"],
                solves=item.get("solves") or [],
                does=item.get("does") or [],
                matched_sense={
                    "id": sense["id"],
                    "label": sense.get("label"),
                    "definition": sense.get("definition") or "",
                },
                variants=variants,
                links=links,
            )
        )
    latency_ms = (time.perf_counter() - started) * 1000
    top_word = results[0].word if results else None
    log_query(
        query=body.query,
        normalized=payload["normalized"],
        method=body.method,
        top_word=top_word,
        low_confidence=payload["low_confidence"],
        latency_ms=latency_ms,
    )
    logger.info(
        "search q=%r method=%s top=%s low_conf=%s latency_ms=%.1f",
        body.query,
        body.method,
        top_word,
        payload["low_confidence"],
        latency_ms,
    )
    return SearchResponse(
        query=payload["query"],
        normalized=payload["normalized"],
        expanded_terms=payload["expanded_terms"],
        low_confidence=payload["low_confidence"],
        results=results,
    )


@app.post("/api/feedback")
def api_feedback(body: FeedbackRequest) -> dict:
    store_feedback(body.query, body.word, body.helpful)
    return {"ok": True}


@app.get("/api/word/{word}", response_model=WordDetailResponse)
def api_word(word: str) -> WordDetailResponse:
    index = _require_index()
    key = word.strip().lower()
    senses = [
        WordSense(
            id=s["id"],
            pos=s.get("pos"),
            label=s.get("label"),
            definition=s.get("definition") or "",
            examples=s.get("examples") or [],
        )
        for s in index["senses"]
        if (s.get("word") or "").lower() == key
    ]
    if not senses:
        raise HTTPException(status_code=404, detail=f"unknown word: {word}")
    display = next(s["word"] for s in index["senses"] if (s.get("word") or "").lower() == key)
    return WordDetailResponse(word=display, senses=senses)
