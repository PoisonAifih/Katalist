from __future__ import annotations

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import config
from app.db import connect
from app.main import app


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


pytestmark = pytest.mark.skipif(not _index_ready(), reason="data/index missing; run scripts/build_index.py")


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["senses"] > 0


def test_search_schema_and_marketplace_links(client: TestClient):
    res = client.post(
        "/api/search",
        json={"query": "pagar kayu kusam", "method": "hybrid", "top_k": 5},
    )
    assert res.status_code == 200
    body = res.json()
    assert set(body) >= {"query", "normalized", "expanded_terms", "low_confidence", "results"}
    assert body["results"]
    for item in body["results"]:
        assert set(item) >= {"word", "score", "solves", "does", "matched_sense", "variants", "links"}
        assert isinstance(item["solves"], list)
        assert isinstance(item["does"], list)
        assert item["links"]
        for link in item["links"]:
            assert set(link) >= {"term", "tokopedia", "shopee", "blibli", "lazada"}
            assert "tokopedia.com" in link["tokopedia"]
            assert "shopee.co.id" in link["shopee"]
            assert "blibli.com" in link["blibli"]
            assert "lazada.co.id" in link["lazada"]


def test_method_switch(client: TestClient):
    payloads = []
    for method in ("tfidf", "embedding", "hybrid"):
        res = client.post(
            "/api/search",
            json={"query": "keran bocor", "method": method, "top_k": 3},
        )
        assert res.status_code == 200
        payloads.append(res.json())
    assert all(p["results"] for p in payloads)


def test_top_k_respected(client: TestClient):
    res = client.post(
        "/api/search",
        json={"query": "wastafel mampet", "method": "hybrid", "top_k": 2},
    )
    assert res.status_code == 200
    assert len(res.json()["results"]) <= 2


def test_query_validation(client: TestClient):
    assert client.post("/api/search", json={"query": ""}).status_code == 422
    assert client.post("/api/search", json={"query": "   "}).status_code == 422
    assert client.post("/api/search", json={"query": "x" * 301}).status_code == 422


def test_feedback_stored(client: TestClient, tmp_path, monkeypatch):
    db_path = tmp_path / "katalist.db"
    monkeypatch.setattr(config, "DB_PATH", db_path)
    from app import db as db_mod

    db_mod.init_db(db_path)
    res = client.post(
        "/api/feedback",
        json={"query": "keran bocor", "word": "sealant", "helpful": True},
    )
    assert res.status_code == 200
    with connect(db_path) as conn:
        row = conn.execute(
            "SELECT query, word, helpful FROM feedback ORDER BY id DESC LIMIT 1"
        ).fetchone()
    assert row is not None
    assert row["query"] == "keran bocor"
    assert row["word"] == "sealant"
    assert row["helpful"] == 1


def test_word_detail(client: TestClient):
    res = client.get("/api/word/cat")
    assert res.status_code == 200
    body = res.json()
    assert body["word"] == "cat"
    assert body["senses"]
    sense = body["senses"][0]
    assert set(sense) >= {"id", "pos", "label", "definition", "examples"}

    missing = client.get("/api/word/zzznonsensewordxyz")
    assert missing.status_code == 404
