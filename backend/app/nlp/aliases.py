import json
import re
from pathlib import Path

HOMONYM_RE = re.compile(r"\s*\(\d+\)\s*$")


def clean_target(raw: str) -> str:
    target = raw.lstrip("→").strip()
    return HOMONYM_RE.sub("", target).strip()


def build_aliases(raw_path: Path) -> dict[str, str]:
    real_words: set[str] = set()
    xrefs: list[tuple[str, str]] = []
    with raw_path.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            word = str(row.get("key") or row.get("nama") or "").strip()
            definition = str(row.get("submakna") or "").strip()
            if not word:
                continue
            if definition.startswith("→"):
                xrefs.append((word, definition))
            else:
                real_words.add(word)

    aliases: dict[str, str] = {}
    for word, definition in xrefs:
        if " " in word or word in real_words:
            continue
        target = clean_target(definition)
        if not target or " " in target or target == word:
            continue
        aliases[word] = target
    return aliases


def write_aliases(raw_path: Path, out_path: Path) -> dict[str, str]:
    aliases = build_aliases(raw_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(aliases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return aliases
