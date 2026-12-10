"""Fetch the KBBI dataset into data/raw/."""

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
HF_ID = "Lyon28/kamus-besar-bahasa-indonesia"

# GitHub dumps used only when Hugging Face fails (PLAN §4.1).
GITHUB_FALLBACKS = [
    (
        "damzaky/kumpulan-kata-bahasa-indonesia-KBBI",
        "https://api.github.com/repos/damzaky/kumpulan-kata-bahasa-indonesia-KBBI/contents/",
    ),
    (
        "bellshade/Open-KBBI",
        "https://api.github.com/repos/bellshade/Open-KBBI/contents/",
    ),
]


def _json_get(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "katalist-download-kbbi"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_bytes(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "katalist-download-kbbi"})
    with urllib.request.urlopen(req, timeout=180) as resp, dest.open("wb") as out:
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)


def _write_jsonl(rows: list[dict], dest: Path) -> None:
    with dest.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _print_preview(rows: list[dict], columns: list[str], source: str) -> None:
    print(f"source: {source}")
    print(f"rows: {len(rows)}")
    print(f"columns: {columns}")
    print("samples:")
    for row in rows[:5]:
        print(json.dumps(row, ensure_ascii=False))


def download_hf(dest: Path) -> tuple[list[dict], list[str], str]:
    from datasets import load_dataset

    dataset = load_dataset(HF_ID)
    split_name = "train" if "train" in dataset else next(iter(dataset.keys()))
    split = dataset[split_name]
    columns = list(split.column_names)
    rows = [dict(row) for row in split]
    out = dest / "kbbi.jsonl"
    _write_jsonl(rows, out)
    meta = {"source": f"huggingface:{HF_ID}", "split": split_name, "columns": columns, "rows": len(rows)}
    (dest / "source.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return rows, columns, meta["source"]


def _github_data_files(api_url: str) -> list[tuple[str, str]]:
    listing = _json_get(api_url)
    if not isinstance(listing, list):
        return []
    found: list[tuple[str, str]] = []
    for item in listing:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", ""))
        if item.get("type") == "file" and name.lower().endswith((".json", ".jsonl", ".csv", ".txt", ".sql")):
            url = item.get("download_url")
            if isinstance(url, str):
                found.append((name, url))
        elif item.get("type") == "dir" and name.lower() in {"data", "kbbi", "dataset", "raw"}:
            sub = item.get("url")
            if isinstance(sub, str):
                found.extend(_github_data_files(sub))
    return found


def download_github(dest: Path) -> tuple[list[dict], list[str], str]:
    errors: list[str] = []
    for label, api_url in GITHUB_FALLBACKS:
        try:
            files = _github_data_files(api_url)
        except Exception as exc:
            errors.append(f"{label}: {exc}")
            continue
        data_files = [pair for pair in files if pair[0].lower().endswith((".json", ".jsonl"))]
        if not data_files:
            errors.append(f"{label}: no json dump")
            continue
        name, url = max(data_files, key=lambda pair: pair[0])
        raw_path = dest / name
        _download_bytes(url, raw_path)
        text = raw_path.read_text(encoding="utf-8")
        payload = json.loads(text) if name.lower().endswith(".json") else [
            json.loads(line) for line in text.splitlines() if line.strip()
        ]
        if isinstance(payload, dict):
            rows = [payload]
            for key in ("entries", "data", "kata", "kbbi"):
                value = payload.get(key)
                if isinstance(value, list) and value and isinstance(value[0], dict):
                    rows = value
                    break
                if isinstance(value, dict):
                    rows = [{"word": k, "raw": v} if not isinstance(v, dict) else {"word": k, **v} for k, v in value.items()]
                    break
        elif isinstance(payload, list):
            rows = [row if isinstance(row, dict) else {"raw": row} for row in payload]
        else:
            errors.append(f"{label}: unexpected json shape")
            continue
        columns = sorted({key for row in rows[:200] for key in row})
        out = dest / "kbbi.jsonl"
        if raw_path.resolve() != out.resolve():
            _write_jsonl(rows, out)
        meta = {"source": f"github:{label}", "file": name, "columns": columns, "rows": len(rows)}
        (dest / "source.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        return rows, columns, meta["source"]
    raise RuntimeError("all KBBI fallbacks failed: " + "; ".join(errors))


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    try:
        rows, columns, source = download_hf(RAW)
    except Exception as exc:
        print(f"Hugging Face failed ({exc}). Falling back to a GitHub dump.", file=sys.stderr)
        rows, columns, source = download_github(RAW)
        print(f"fallback source: {source}", file=sys.stderr)
    _print_preview(rows, columns, source)


if __name__ == "__main__":
    main()
