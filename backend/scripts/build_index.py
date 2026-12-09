"""Build TF-IDF and embedding indexes from senses.jsonl."""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.nlp.aliases import write_aliases
from app.nlp.embed_index import encode_texts, load_model, save_embeddings
from app.nlp.stem import stem_text
from app.nlp.tfidf_index import fit_tfidf, save_tfidf


def index_text(sense: dict) -> str:
    examples = " ".join(sense.get("examples") or [])
    return f"{sense['word']} {sense.get('definition') or ''} {examples}".strip()


def load_senses(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main() -> None:
    started = time.perf_counter()
    if not config.SENSES_PATH.is_file():
        raise SystemExit(f"missing {config.SENSES_PATH}; run scripts/build_senses.py first")
    if not config.RAW_PATH.is_file():
        raise SystemExit(f"missing {config.RAW_PATH}; run scripts/download_kbbi.py first")

    aliases = write_aliases(config.RAW_PATH, config.ALIASES_PATH)
    print(f"aliases: {len(aliases)}")
    for i, (variant, target) in enumerate(sorted(aliases.items())[:10]):
        print(f"  {variant} → {target}")
        if i >= 9:
            break

    senses = load_senses(config.SENSES_PATH)
    raw_texts = [index_text(sense) for sense in senses]
    stemmed_texts = [stem_text(text) for text in raw_texts]
    print(f"senses: {len(senses)}")

    vectorizer, matrix = fit_tfidf(stemmed_texts)
    save_tfidf(vectorizer, matrix, config.INDEX_DIR)
    print(f"tfidf vocab: {len(vectorizer.vocabulary_)}")
    print(f"tfidf matrix: {matrix.shape}")

    model = load_model()
    embeddings = encode_texts(model, raw_texts)
    save_embeddings(embeddings, config.INDEX_DIR)
    print(f"embeddings: {embeddings.shape}")

    meta_path = config.INDEX_DIR / "senses_meta.jsonl"
    with meta_path.open("w", encoding="utf-8") as handle:
        for sense in senses:
            handle.write(json.dumps(sense, ensure_ascii=False) + "\n")

    elapsed = time.perf_counter() - started
    print(f"build_time_sec: {elapsed:.1f}")


if __name__ == "__main__":
    main()
