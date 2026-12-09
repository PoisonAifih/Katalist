from __future__ import annotations

import sqlite3
from pathlib import Path

from app import config


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or config.DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | None = None) -> None:
    with connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL DEFAULT (datetime('now')),
                query TEXT NOT NULL,
                normalized TEXT,
                method TEXT,
                top_word TEXT,
                low_confidence INTEGER,
                latency_ms REAL
            );
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL DEFAULT (datetime('now')),
                query TEXT NOT NULL,
                word TEXT NOT NULL,
                helpful INTEGER NOT NULL
            );
            """
        )
        conn.commit()


def log_query(
    query: str,
    normalized: str,
    method: str,
    top_word: str | None,
    low_confidence: bool,
    latency_ms: float,
    db_path: Path | None = None,
) -> None:
    with connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO queries (query, normalized, method, top_word, low_confidence, latency_ms)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                query,
                normalized,
                method,
                top_word,
                1 if low_confidence else 0,
                latency_ms,
            ),
        )
        conn.commit()


def store_feedback(
    query: str,
    word: str,
    helpful: bool,
    db_path: Path | None = None,
) -> None:
    with connect(db_path) as conn:
        conn.execute(
            "INSERT INTO feedback (query, word, helpful) VALUES (?, ?, ?)",
            (query, word, 1 if helpful else 0),
        )
        conn.commit()
