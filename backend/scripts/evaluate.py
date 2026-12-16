"""Evaluate retrieval: Top-1 / Top-5 / MRR, old vs actions-only vs item-side SOLVES design."""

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
from app.nlp.normalize import normalize
from app.nlp.ranker import load_index, search
from app.nlp.stem import get_stemmer

EVAL_PATH = ROOT / "tests" / "eval_set.jsonl"
REPORT_PATH = ROOT / "reports" / "eval.md"
METHODS = ("tfidf", "embedding", "hybrid")
SPLITS = ("dev", "test", "test2", "test3")

# hybrid+expand on main @ 2d6949d (problem_actions items + headword bonus, EXPANSION_SOURCE=hand+antonym)
LEGACY_LIVE = {
    "dev": (0.829, 0.854, 0.841),
    "test": (0.643, 0.857, 0.750),
    "test2": (1.000, 1.000, 1.000),
    "test3": (0.500, 0.650, 0.552),
}

# measured by rebuilding solves.json and the index per variant (same weights, hybrid + expand);
# the first two rows are the earlier design stage with the full hand map and the seed boost
VARIANTS = [
    ("stage 1: hand map only, no SOLVES", {
        "dev": (0.390, 0.732, 0.512), "test": (0.286, 0.786, 0.506),
        "test2": (0.650, 0.850, 0.718), "test3": (0.300, 0.500, 0.388)}),
    ("stage 1: hand map + KBBI SOLVES + seed boost", {
        "dev": (0.463, 0.756, 0.567), "test": (0.357, 0.714, 0.502),
        "test2": (0.700, 0.950, 0.817), "test3": (0.300, 0.550, 0.400)}),
    ("full hand map + KBBI/WordNet SOLVES", {
        "dev": (0.341, 0.707, 0.473), "test": (0.357, 0.643, 0.424),
        "test2": (0.600, 0.950, 0.716), "test3": (0.250, 0.600, 0.379)}),
    ("trimmed hand map + WordNet + WordHoard", {
        "dev": (0.366, 0.683, 0.479), "test": (0.357, 0.571, 0.410),
        "test2": (0.650, 0.800, 0.704), "test3": (0.250, 0.500, 0.327)}),
    ("no hand map + WordNet", {
        "dev": (0.341, 0.488, 0.388), "test": (0.286, 0.357, 0.321),
        "test2": (0.350, 0.550, 0.427), "test3": (0.300, 0.450, 0.360)}),
    ("no hand map + WordNet + WordHoard", {
        "dev": (0.317, 0.463, 0.370), "test": (0.214, 0.357, 0.286),
        "test2": (0.450, 0.600, 0.497), "test3": (0.300, 0.400, 0.335)}),
]

ACCEPTANCE = [
    "keran bocor",
    "pagar kayu kusam",
    "wastafel mampet",
    "baju robek",
    "meja roboh",
    "pisau tumpul",
    "banyak nyamuk",
]
FALSE_POSITIVE = ["saya lapar mau makan", "lampu tidak bisa masuk fitting"]
GRID_GAMMA = (0.0, 0.15, 0.3, 0.45, 0.6, 0.8)
GRID_AB = ((0.6, 0.4), (0.6, 0.3), (0.7, 0.3), (0.5, 0.5))


def load_eval(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def validate_answers(rows: list[dict], words: set[str]) -> list[str]:
    return [
        f"row {i} query={row['query']!r} missing answer={answer!r}"
        for i, row in enumerate(rows, 1)
        for answer in row["answers"]
        if answer not in words
    ]


def first_rank(row: dict, method: str = "hybrid", expand_query: bool = True) -> tuple[int | None, dict]:
    payload = search(row["query"], method=method, expand_query=expand_query, top_k=5)
    answers = set(row["answers"])
    for i, item in enumerate(payload["results"], 1):
        if item["word"] in answers:
            return i, payload
    return None, payload


def metrics_for(rows: list[dict], method: str = "hybrid", expand_query: bool = True) -> dict:
    n = len(rows)
    hits1 = hits5 = 0
    mrr_sum = 0.0
    for row in rows:
        rank, _ = first_rank(row, method, expand_query)
        if rank == 1:
            hits1 += 1
        if rank is not None:
            hits5 += 1
            mrr_sum += 1.0 / rank
    return {"n": n, "top1": hits1 / n, "top5": hits5 / n, "mrr": mrr_sum / n}


def table(title: str, header: tuple[str, ...], rows: list[tuple]) -> str:
    lines = [f"## {title}", "", "| " + " | ".join(header) + " |"]
    lines.append("|" + "|".join("---" if i == 0 else "---:" for i in range(len(header))) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    lines.append("")
    return "\n".join(lines)


def fmt(m: dict) -> tuple[str, str, str]:
    return f"{m['top1']:.3f}", f"{m['top5']:.3f}", f"{m['mrr']:.3f}"


ATTR_KINDS = ("kbbi_pattern", "wordnet", "wordhoard", "hand_antonym", "does", "plain", "miss")
PATTERN_KIND = {"antonym": "wordnet", "wordhoard": "wordhoard", "hand": "hand_antonym"}


def attribution(rows: list[dict], index: dict) -> dict[str, int]:
    # classify each Top-5 hit by what links the query to the matched sense
    stemmer = get_stemmer()
    counts = dict.fromkeys(ATTR_KINDS, 0)
    for row in rows:
        rank, payload = first_rank(row)
        if rank is None:
            counts["miss"] += 1
            continue
        sense_id = payload["results"][rank - 1]["matched_sense"]["id"]
        q_terms = set(payload["normalized"].split())
        q_terms |= {stemmer.stem(t) or t for t in q_terms}
        a_terms = set(payload["expanded_terms"])
        a_terms |= {stemmer.stem(t) or t for t in a_terms}
        kind = "plain"
        sense_rows = index["by_sense"].get(sense_id, [])
        hits = [r for r in sense_rows if r.get("solves") and set(r["solves"].split()) & q_terms]
        if hits:
            kind = PATTERN_KIND.get(hits[0]["pattern"], "kbbi_pattern")
        elif any(r.get("does") and r["does"] in a_terms for r in sense_rows):
            kind = "does"
        counts[kind] += 1
    return counts


def set_weights(alpha: float, beta: float, gamma: float) -> None:
    config.ALPHA, config.BETA, config.GAMMA = alpha, beta, gamma


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--eval", type=Path, default=EVAL_PATH)
    parser.add_argument("--out", type=Path, default=REPORT_PATH)
    args = parser.parse_args()

    index = load_index()
    rows = load_eval(args.eval)
    warnings = validate_answers(rows, {s["word"] for s in index["senses"]})
    assert not warnings, "\n".join(warnings)
    by_split: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_split[row.get("split", "dev")].append(row)

    default = (config.ALPHA, config.BETA, config.GAMMA)
    parts = [
        "# Evaluation report",
        "",
        f"Eval set: `{args.eval.relative_to(ROOT)}` ({len(rows)} queries; "
        + ", ".join(f"{s}={len(by_split[s])}" for s in SPLITS)
        + ").",
        "",
        f"Weights: ALPHA={default[0]} BETA={default[1]} GAMMA={default[2]} LOW_CONF={config.LOW_CONF}. "
        "Metrics = Top-1 / Top-5 / MRR.",
        "",
    ]

    # before / after
    compare = []
    for split in SPLITS:
        n = len(by_split[split])
        compare.append((split, n, "old live (hand actions + hand items)", *(f"{v:.3f}" for v in LEGACY_LIVE[split])))
        for label, values in VARIANTS:
            compare.append((split, n, label, *(f"{v:.3f}" for v in values[split])))
        set_weights(default[0], default[1], 0.0)
        compare.append((split, n, "shipped, SOLVES field off (GAMMA=0)", *fmt(metrics_for(by_split[split]))))
        set_weights(*default)
        compare.append((split, n, "**shipped: trimmed hand map + WordNet**", *fmt(metrics_for(by_split[split]))))
    parts.append(
        table("Before / after (hybrid + expand)", ("split", "n", "design", "Top-1", "Top-5", "MRR"), compare)
    )

    # method x expand for the new design
    for split in SPLITS:
        body = []
        for method in METHODS:
            for expand_query in (False, True):
                body.append(
                    (method, "on" if expand_query else "off", len(by_split[split]),
                     *fmt(metrics_for(by_split[split], method, expand_query)))
                )
        parts.append(table(f"Shipped design, split: {split}", ("method", "expand", "n", "Top-1", "Top-5", "MRR"), body))

    # attribution
    attr = []
    for split in SPLITS:
        c = attribution(by_split[split], index)
        attr.append((split, len(by_split[split]), *(c[k] for k in ATTR_KINDS)))
    total = [sum(r[i] for r in attr) for i in range(1, 2 + len(ATTR_KINDS))]
    attr.append(("all", *total))
    parts.append(
        table(
            "Top-5 hits by how the answer was reached (hybrid + expand)",
            (
                "split",
                "n",
                "SOLVES: KBBI pattern",
                "SOLVES: WordNet",
                "SOLVES: WordHoard",
                "SOLVES: hand antonym",
                "DOES via hand map",
                "plain definition",
                "miss",
            ),
            attr,
        )
    )

    # grid on dev only
    grid = []
    for alpha, beta in GRID_AB:
        for gamma in GRID_GAMMA:
            set_weights(alpha, beta, gamma)
            grid.append((alpha, beta, gamma, *fmt(metrics_for(by_split["dev"]))))
    set_weights(*default)
    parts.append(table("Weight grid (dev only, SOLVES_QUERY_REPEAT=%d)" % config.SOLVES_QUERY_REPEAT, ("ALPHA", "BETA", "GAMMA", "Top-1", "Top-5", "MRR"), grid))

    repeat_grid = []
    default_repeat = config.SOLVES_QUERY_REPEAT
    for repeat in (1, 3, 6):
        config.SOLVES_QUERY_REPEAT = repeat
        for gamma in GRID_GAMMA:
            set_weights(default[0], default[1], gamma)
            repeat_grid.append((repeat, gamma, *fmt(metrics_for(by_split["dev"]))))
    config.SOLVES_QUERY_REPEAT = default_repeat
    set_weights(*default)
    parts.append(
        table(
            "SOLVES_QUERY_REPEAT grid (dev only, ALPHA=%s BETA=%s)" % (default[0], default[1]),
            ("repeat", "GAMMA", "Top-1", "Top-5", "MRR"),
            repeat_grid,
        )
    )

    # acceptance + false positives
    for title, queries in (("Acceptance queries (top-5)", ACCEPTANCE), ("False-positive check", FALSE_POSITIVE)):
        body = []
        for query in queries:
            payload = search(query, top_k=5)
            top = ", ".join(f"{r['word']} ({r['score']:.2f})" for r in payload["results"])
            body.append((query, ", ".join(payload["expanded_terms"]) or "-", payload["low_confidence"], top))
        parts.append(table(title, ("query", "expanded", "low_conf", "top-5 (score)"), body))

    # dev score distribution for LOW_CONF
    tops = []
    for row in by_split["dev"]:
        rank, payload = first_rank(row)
        tops.append((payload["results"][0]["score"] if payload["results"] else 0.0, rank))
    right = sorted(s for s, rank in tops if rank == 1)
    wrong = sorted(s for s, rank in tops if rank != 1)
    parts.append("## Dev top-1 score distribution")
    parts.append("")
    parts.append(f"- top-1 correct (n={len(right)}): min {min(right):.3f}, median {right[len(right)//2]:.3f}")
    parts.append(f"- top-1 wrong (n={len(wrong)}): median {wrong[len(wrong)//2]:.3f}, max {max(wrong):.3f}")
    parts.append(
        f"- at LOW_CONF={config.LOW_CONF}: {sum(s < config.LOW_CONF for s in right)}/{len(right)} correct "
        f"and {sum(s < config.LOW_CONF for s in wrong)}/{len(wrong)} wrong top-1 are flagged low confidence"
    )
    parts.append("")

    # error analysis: every query whose top-1 is not an expected answer
    errors = []
    for row in rows:
        rank, payload = first_rank(row)
        if rank == 1:
            continue
        top = ", ".join(r["word"] for r in payload["results"][:3])
        errors.append((
            row.get("split", "dev"),
            row["query"],
            "miss" if rank is None else rank,
            top or "-",
            ", ".join(row["answers"][:4]),
            payload.get("fallback", False),
            payload["low_confidence"],
        ))
    parts.append(
        table(
            f"Top-1 errors ({len(errors)} of {len(rows)}, hybrid + expand)",
            ("split", "query", "rank in top-5", "got (top-3)", "expected", "fallback", "low_conf"),
            errors,
        )
    )

    text = "\n".join(parts).rstrip() + "\n"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
