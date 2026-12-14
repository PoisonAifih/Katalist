from pathlib import Path

import joblib
import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def fit_tfidf(texts: list[str]) -> tuple[TfidfVectorizer, sparse.csr_matrix]:
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(texts)
    return vectorizer, matrix


def save_tfidf(
    vectorizer: TfidfVectorizer,
    matrix: sparse.csr_matrix,
    index_dir: Path,
    prefix: str = "tfidf",
) -> None:
    index_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, index_dir / f"{prefix}_vectorizer.joblib")
    sparse.save_npz(index_dir / f"{prefix}_matrix.npz", matrix)


def load_tfidf(index_dir: Path, prefix: str = "tfidf") -> tuple[TfidfVectorizer, sparse.csr_matrix]:
    vectorizer = joblib.load(index_dir / f"{prefix}_vectorizer.joblib")
    matrix = sparse.load_npz(index_dir / f"{prefix}_matrix.npz").tocsr()
    return vectorizer, matrix


def score_tfidf(query: str, vectorizer: TfidfVectorizer, matrix: sparse.csr_matrix) -> np.ndarray:
    query_vec = vectorizer.transform([query])
    return cosine_similarity(query_vec, matrix).ravel()
