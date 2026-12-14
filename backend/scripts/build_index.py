"""Build TF-IDF and embedding indexes from senses.jsonl."""

import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.kbbi_parser import FUNCTION_RE
from app.nlp.aliases import write_aliases
from app.nlp.embed_index import encode_texts, load_model, save_embeddings
from app.nlp.normalize import load_slang
from app.nlp.solves import index_field_text
from app.nlp.stem import stem_text
from app.nlp.tfidf_index import fit_tfidf, save_tfidf

NOUNISH_RE = re.compile(
    r"\b(alat|bahan|benda|cat|cairan|pita|perekat|penutup|perkakas|wadah)\b",
    re.I,
)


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


def _compound_score(definition: str, kelas: object) -> int:
    text = definition or ""
    kelas_s = str(kelas or "")
    score = 0
    if "Nomina" in kelas_s or kelas_s == "":
        score += 2
    if FUNCTION_RE.search(text):
        score += 2
    if NOUNISH_RE.search(text):
        score += 1
    return score


def build_compounds(raw_path: Path, headwords: set[str]) -> dict[str, list[str]]:
    scored: dict[str, list[tuple[int, str]]] = defaultdict(list)
    with raw_path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            key = str(row.get("key") or "").strip()
            if " " not in key:
                continue
            head = key.split()[0]
            if head not in headwords:
                continue
            definition = str(row.get("submakna") or "")
            score = _compound_score(definition, row.get("kelas"))
            scored[head].append((score, key))
    out: dict[str, list[str]] = {}
    for head, items in scored.items():
        items.sort(key=lambda item: (-item[0], item[1]))
        seen: set[str] = set()
        compounds = []
        for _, compound in items:
            if compound in seen:
                continue
            seen.add(compound)
            compounds.append(compound)
            if len(compounds) >= 12:
                break
        out[head] = compounds
    return out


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
    headwords = {sense["word"] for sense in senses}
    compounds = build_compounds(config.RAW_PATH, headwords)
    config.COMPOUNDS_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.COMPOUNDS_PATH.write_text(
        json.dumps(compounds, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"compounds: {len(compounds)} heads")

    raw_texts = [index_text(sense) for sense in senses]
    stemmed_texts = [stem_text(text) for text in raw_texts]
    print(f"senses: {len(senses)}")

    vectorizer, matrix = fit_tfidf(stemmed_texts)
    save_tfidf(vectorizer, matrix, config.INDEX_DIR)
    print(f"tfidf vocab: {len(vectorizer.vocabulary_)}")
    print(f"tfidf matrix: {matrix.shape}")

    solves_path = config.SOLVES_PATH
    if not solves_path.is_file():
        raise SystemExit(f"missing {solves_path}; run scripts/build_solves.py first")
    by_word = json.loads(solves_path.read_text(encoding="utf-8"))
    by_sense: dict[str, list[dict]] = {}
    for rows in by_word.values():
        for row in rows:
            by_sense.setdefault(row["sense_id"], []).append(row)
    slang = load_slang()
    field_texts = [index_field_text(by_sense.get(sense["id"], []), slang) or "kosong" for sense in senses]
    solves_vec, solves_matrix = fit_tfidf(field_texts)
    save_tfidf(solves_vec, solves_matrix, config.INDEX_DIR, prefix="solves")
    print(f"solves vocab: {len(solves_vec.vocabulary_)}")
    print(f"solves matrix: {solves_matrix.shape}")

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
