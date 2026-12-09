from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from app import config


def load_model(model_name: str | None = None) -> SentenceTransformer:
    return SentenceTransformer(model_name or config.MODEL_NAME)


def encode_texts(model: SentenceTransformer, texts: list[str], batch_size: int = 64) -> np.ndarray:
    vectors = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=len(texts) > 8,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    return np.asarray(vectors, dtype=np.float32)


def save_embeddings(matrix: np.ndarray, index_dir: Path) -> None:
    index_dir.mkdir(parents=True, exist_ok=True)
    np.save(index_dir / "embeddings.npy", matrix)


def load_embeddings(index_dir: Path) -> np.ndarray:
    return np.load(index_dir / "embeddings.npy")


def score_embeddings(query_vec: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    return matrix @ query_vec.astype(np.float32)
