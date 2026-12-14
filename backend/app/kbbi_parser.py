import re

POS_MAP = {
    "Nomina": "n",
    "Verba": "v",
    "Adjektiva": "a",
    "Adverbia": "adv",
    "Numeralia": "num",
    "Preposisi": "p",
    "Pronomina": "pron",
}

RAW_LABELS = {"ki", "kl", "ark", "Tek", "Kim", "Bio", "Med", "Dok", "Ling", "Pol", "cak"}
DROP_LABELS = {"ki", "kl", "ark", "singkatan", "akronim", "prakategorial"}

LABEL_NAMES = {
    "kiasan": "ki",
    "Klasik": "kl",
    "Arkais": "ark",
    "Cakapan": "cak",
    "Teknik": "Tek",
    "Kimia": "Kim",
    "Biologi": "Bio",
    "Kedokteran dan Fisiologi": "Med",
    "Linguistik": "Ling",
    "Politik dan Pemerintahan": "Pol",
}

FUNCTION_RE = re.compile(
    r"\b(untuk|alat|bahan|perkakas|wadah|dipakai|digunakan|berfungsi|perekat|penutup|pembersih|penyambung|pelapis)\b"
)

_SENSE_SPLIT = re.compile(r"(?:^|;\s*)\d+\s+")


def parse_entry(word: str, raw: str) -> list[dict]:
    text = raw.strip()
    prefix = word + " "
    if text.startswith(prefix):
        text = text[len(prefix) :].lstrip()
    match = re.match(r"^(n|v|a|adv|num|p|pron)\s+", text)
    if match:
        pos, body = match.group(1), text[match.end() :]
    else:
        pos, body = None, text
    senses = []
    for piece in (part.strip(" ;") for part in _SENSE_SPLIT.split(body)):
        if not piece:
            continue
        token = piece.split()[0]
        label = token if token in RAW_LABELS else None
        if label:
            piece = piece[len(token) :].strip()
        definition, _, examples_raw = piece.partition(":")
        examples = [
            item.strip().replace("--", word) for item in examples_raw.split(",") if "--" in item
        ]
        senses.append(
            {
                "word": word,
                "pos": pos,
                "label": label,
                "definition": definition.strip(),
                "examples": examples,
            }
        )
    return senses


def parse_structured_row(row: dict) -> tuple[dict, list[str]]:
    word = str(row.get("key") or row.get("nama") or "").strip()
    parts = _kelas_parts(row.get("kelas"))
    pos = None
    if parts and parts[0] in POS_MAP:
        pos = POS_MAP[parts.pop(0)]
    mapped: list[str] = []
    unknown: list[str] = []
    for part in parts:
        short = LABEL_NAMES.get(part)
        if short is None and part in RAW_LABELS:
            short = part
        if short is None:
            mapped.append(part)
            unknown.append(part)
        else:
            mapped.append(short)
    label = next((item for item in mapped if item in DROP_LABELS), None)
    if label is None:
        label = next((item for item in mapped if item in RAW_LABELS), None)
    if label is None and mapped:
        label = mapped[0]
    return (
        {
            "word": word,
            "pos": pos,
            "label": label,
            "definition": str(row.get("submakna") or "").strip(),
            "examples": examples_from_contoh(word, row.get("contoh")),
        },
        unknown,
    )


def examples_from_contoh(word: str, contoh: object) -> list[str]:
    if not contoh:
        return []
    examples = []
    for piece in re.split(r";\s*", str(contoh)):
        piece = piece.strip()
        if "--" not in piece and "~" not in piece:
            continue
        example = piece.replace("--", word).replace("~", word).strip()
        if example:
            examples.append(example)
    return examples


def is_cross_reference(definition: object) -> bool:
    return str(definition or "").lstrip().startswith("→")


def filter_stage(
    sense: dict, seed: set[str] | None = None, *, strict: bool = False, agent: bool = False
) -> str:
    if is_cross_reference(sense.get("definition")):
        return "dropped"
    if sense.get("pos") != "n":
        return "dropped"
    if sense.get("label") in DROP_LABELS:
        return "pos"
    matches = FUNCTION_RE.search(sense.get("definition") or "") is not None
    seeded = bool(seed) and sense.get("word") in seed
    if strict:
        kept = seeded and matches
    else:
        kept = matches or agent or seeded
    if not kept:
        return "label"
    return "function"


def assign_ids(senses: list[dict]) -> list[dict]:
    counts: dict[str, int] = {}
    numbered = []
    for sense in senses:
        word = sense["word"]
        counts[word] = counts.get(word, 0) + 1
        numbered.append(
            {
                "id": f"{word}#{counts[word]}",
                "word": word,
                "pos": sense["pos"],
                "label": sense["label"],
                "definition": sense["definition"],
                "examples": sense["examples"],
            }
        )
    return numbered


def _kelas_parts(kelas: object) -> list[str]:
    if not kelas:
        return []
    parts = []
    for part in str(kelas).split(";"):
        cleaned = part.strip().rstrip(":").strip()
        if cleaned and cleaned != "-":
            parts.append(cleaned)
    return parts
