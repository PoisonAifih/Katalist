"""Evaluate retrieval: Top-1 / Top-5 / MRR for 6 method×expand rows."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.nlp.ranker import load_index, search

EVAL_PATH = ROOT / "tests" / "eval_set.jsonl"
REPORT_PATH = ROOT / "reports" / "eval.md"
METHODS = ("tfidf", "embedding", "hybrid")


def load_eval(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def sense_words(index: dict) -> set[str]:
    return {s["word"] for s in index["senses"]}


def validate_answers(rows: list[dict], words: set[str]) -> list[str]:
    warnings = []
    for i, row in enumerate(rows, 1):
        for answer in row["answers"]:
            if answer not in words:
                warnings.append(f"row {i} query={row['query']!r} missing answer={answer!r}")
    return warnings


def metrics_for(rows: list[dict], method: str, expand_query: bool, top_k: int = 5) -> dict:
    hits1 = hits5 = 0
    mrr_sum = 0.0
    n = len(rows)
    if n == 0:
        return {"n": 0, "top1": 0.0, "top5": 0.0, "mrr": 0.0}
    for row in rows:
        answers = set(row["answers"])
        payload = search(row["query"], method=method, expand_query=expand_query, top_k=top_k)
        ranked = [item["word"] for item in payload["results"]]
        rank = None
        for i, word in enumerate(ranked, 1):
            if word in answers:
                rank = i
                break
        if rank == 1:
            hits1 += 1
        if rank is not None and rank <= 5:
            hits5 += 1
        if rank is not None:
            mrr_sum += 1.0 / rank
    return {
        "n": n,
        "top1": hits1 / n,
        "top5": hits5 / n,
        "mrr": mrr_sum / n,
    }


def format_table(title: str, results: list[dict]) -> str:
    lines = [
        f"## {title}",
        "",
        "| method | expand | n | Top-1 | Top-5 | MRR |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for row in results:
        lines.append(
            f"| {row['method']} | {row['expand']} | {row['n']} | "
            f"{row['top1']:.3f} | {row['top5']:.3f} | {row['mrr']:.3f} |"
        )
    lines.append("")
    return "\n".join(lines)


def run_split(rows: list[dict], split: str) -> list[dict]:
    subset = [r for r in rows if r.get("split", "dev") == split]
    out = []
    for method in METHODS:
        for expand_query in (False, True):
            m = metrics_for(subset, method, expand_query)
            out.append(
                {
                    "method": method,
                    "expand": "on" if expand_query else "off",
                    **m,
                }
            )
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--eval", type=Path, default=EVAL_PATH)
    parser.add_argument("--out", type=Path, default=REPORT_PATH)
    args = parser.parse_args()

    index = load_index()
    rows = load_eval(args.eval)
    warnings = validate_answers(rows, sense_words(index))
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    assert not warnings, f"{len(warnings)} eval answers missing from senses.jsonl"

    by_split = defaultdict(int)
    for row in rows:
        by_split[row.get("split", "dev")] += 1

    parts = [
        "# Evaluation report",
        "",
        f"Eval set: `{args.eval.relative_to(ROOT)}` ({len(rows)} queries; "
        + ", ".join(f"{k}={v}" for k, v in sorted(by_split.items()))
        + ").",
        "",
        "Index loaded once; metrics = Top-1 / Top-5 / MRR.",
        "",
    ]
    all_tables: dict[str, list[dict]] = {}
    splits = sorted({r.get("split", "dev") for r in rows}, key=lambda s: {"dev": 0, "test": 1, "test2": 2}.get(s, 9))
    for split in splits:
        table = run_split(rows, split)
        all_tables[split] = table
        parts.append(format_table(f"Split: {split}", table))

    # acceptance check: hybrid+expand Top-5 vs tfidf no-expand
    for split, table in all_tables.items():
        hybrid_on = next(r for r in table if r["method"] == "hybrid" and r["expand"] == "on")
        tfidf_off = next(r for r in table if r["method"] == "tfidf" and r["expand"] == "off")
        ok = hybrid_on["top5"] > tfidf_off["top5"]
        parts.append(
            f"Hybrid+expand Top-5 ({hybrid_on['top5']:.3f}) "
            f"{'>' if ok else '<='} tfidf no-expand ({tfidf_off['top5']:.3f}) on {split}."
        )
        parts.append("")

    text = "\n".join(parts).rstrip() + "\n"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
