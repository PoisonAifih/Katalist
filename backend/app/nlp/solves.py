from __future__ import annotations

import re

from app.nlp.stem import get_stemmer, get_stopwords

_TOKEN = r"[a-z0-9\-]+"

PHRASE_STOP = frozenset(
    {
        "pada",
        "di",
        "dari",
        "dengan",
        "yang",
        "dan",
        "atau",
        "untuk",
        "agar",
        "supaya",
        "ke",
        "oleh",
        "dalam",
        "bagi",
        "secara",
        "serta",
        "sebagai",
        "saat",
        "ketika",
        "karena",
        "ini",
        "itu",
        "tersebut",
        "suatu",
        "banyak",
        "lebih",
        "tidak",
        "tak",
    }
)

COMMON_STOP = frozenset(
    {
        "makan",
        "masuk",
        "dapat",
        "jadi",
        "satu",
        "sesuatu",
        "makhluk",
        "orang",
        "benda",
        "barang",
        "alat",
        "bahan",
        "cara",
        "hal",
        "bagian",
        "tempat",
        "waktu",
        "keadaan",
        "sifat",
        "gejala",
        "sakit",
        "penyakit",
    }
)

ANTONYM_VERB_STOP = frozenset(
    {
        "menerangkan",
        "menjelaskan",
        "menutup",
        "melancarkan",
        "membuka",
        "membuat",
        "menjadi",
        "memberi",
        "mengambil",
        "melihat",
        "mengetahui",
        "mengatakan",
        "menyebut",
        "mengartikan",
        "bermaksud",
    }
)

SOLVE_HEADS: list[tuple[str, re.Pattern[str]]] = [
    ("agar_tidak", re.compile(r"\bagar\s+tidak\s+", re.I)),
    ("supaya_tidak", re.compile(r"\bsupaya\s+tidak\s+", re.I)),
    ("mencegah", re.compile(r"\buntuk\s+mencegah\s+", re.I)),
    ("menghilangkan", re.compile(r"\buntuk\s+menghilangkan\s+", re.I)),
    ("mengatasi", re.compile(r"\buntuk\s+mengatasi\s+", re.I)),
    ("mengusir", re.compile(r"\buntuk\s+mengusir\s+", re.I)),
    ("membasmi", re.compile(r"\buntuk\s+membasmi\s+", re.I)),
    ("memberantas", re.compile(r"\buntuk\s+memberantas\s+", re.I)),
    ("membunuh", re.compile(r"\buntuk\s+membunuh\s+", re.I)),
    ("menghalau", re.compile(r"\buntuk\s+menghalau\s+", re.I)),
    ("melarutkan", re.compile(r"\buntuk\s+melarutkan\s+", re.I)),
    ("pencegah", re.compile(r"\bpencegah\s+", re.I)),
    ("penangkal", re.compile(r"\bpenangkal\s+", re.I)),
    ("pembasmi", re.compile(r"\bpembasmi\s+", re.I)),
    ("pengusir", re.compile(r"\bpengusir\s+", re.I)),
    ("anti", re.compile(r"\banti[\s\-]+", re.I)),
]

PURPOSE_RE = re.compile(
    r"(?:dipakai\s+untuk|digunakan\s+untuk|berfungsi(?:\s+untuk)?|untuk)\s+(.+?)(?=(?:[.;:]|$|\bagar\b|\bsupaya\b))",
    re.I,
)
YANG_RE = re.compile(
    rf"(?:dipakai\s+untuk|digunakan\s+untuk|berfungsi(?:\s+untuk)?|untuk)\s+"
    rf"(?:{_TOKEN}\s+){{0,12}}yang\s+({_TOKEN})",
    re.I,
)
ME_VERB_RE = re.compile(r"^(?:me|mem|men|meng|meny|menge)[a-z]{2,}$", re.I)
AGENT_RE = re.compile(r"\b((?:peny|peng|pem|pen|pe)[a-z]{3,})\b", re.I)
EXPLAIN_MAX = 4  # tags shown per card
TOKEN_RE = re.compile(rf"{_TOKEN}", re.I)


def _blocked(token: str, stopwords: set[str]) -> bool:
    return (
        not token
        or len(token) < 3
        or token in stopwords
        or token in PHRASE_STOP
        or token in COMMON_STOP
    )


def clean_problem(phrase: str, stemmer=None, stopwords: set[str] | None = None) -> str | None:
    stemmer = stemmer or get_stemmer()
    stopwords = stopwords if stopwords is not None else get_stopwords()
    kept: list[str] = []
    for raw in phrase.lower().split():
        if _blocked(raw, stopwords):
            if kept:
                break
            continue
        stemmed = stemmer.stem(raw) or raw
        if _blocked(stemmed, stopwords):
            if kept:
                break
            continue
        kept.append(stemmed)
        if len(kept) == 2:
            break
    if not kept:
        return None
    return " ".join(kept)


# Event nouns that sit between the pattern and its real object:
# "pencegah tumbuhnya jamur" -> jamur, "untuk mencegah terjadinya karat" -> karat.
EVENT_FILLER = frozenset(
    {"tumbuhnya", "timbulnya", "terjadinya", "adanya", "munculnya", "masuknya", "datangnya",
     "berkembangnya", "berkembangbiaknya", "menyebarnya", "penyebaran", "pertumbuhan", "serangan"}
)


def _object_after(text: str) -> str:
    tokens = [t.lower() for t in TOKEN_RE.findall(text)]
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok in {"atau", "dan"} or tok in EVENT_FILLER or ME_VERB_RE.match(tok) or tok.startswith("di"):
            i += 1
            continue
        break
    return " ".join(tokens[i : i + 2])


def pattern_solves(definition: str, problem_vocab: set[str] | None = None) -> list[tuple[str, str, str]]:
    stemmer = get_stemmer()
    stopwords = get_stopwords()
    hits: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str]] = set()
    text = definition or ""
    for name, regex in SOLVE_HEADS:
        for match in regex.finditer(text):
            raw = _object_after(text[match.end() :])
            problem = clean_problem(raw, stemmer, stopwords)
            if not problem:
                continue
            key = (name, problem)
            if key in seen:
                continue
            seen.add(key)
            phrase = (match.group(0) + raw).strip()
            hits.append((name, problem, phrase))
    for match in YANG_RE.finditer(text):
        window = match.group(0).lower()
        before = window.split(" yang ")[0]
        if not any(ME_VERB_RE.match(tok) for tok in before.split()):
            continue
        problem = clean_problem(match.group(1), stemmer, stopwords)
        if not problem:
            continue
        if problem_vocab is not None and problem.split()[0] not in problem_vocab and problem not in problem_vocab:
            continue
        key = ("yang", problem)
        if key in seen:
            continue
        seen.add(key)
        hits.append(("yang", problem, match.group(0).strip()))
    return hits


def _strip_verb(verb: str) -> tuple[str, str]:
    core = verb.lower()
    if core.endswith("nya") and len(core) > 6:
        core = core[:-3]
    if core.endswith("kan") and len(core) > 6:
        core = core[:-3]
    elif core.endswith("i") and len(core) > 5:
        core = core[:-1]
    if core.startswith("meng") and len(core) > 5:
        return "meng", core[4:]
    if core.startswith("menge") and len(core) > 6:
        return "menge", core[5:]
    if core.startswith("meny") and len(core) > 5:
        return "meny", core[4:]
    if core.startswith("mem") and len(core) > 4:
        return "mem", core[3:]
    if core.startswith("men") and len(core) > 4:
        return "men", core[3:]
    if core.startswith("me") and len(core) > 4:
        return "me", core[2:]
    return "", core


def morphology_roots(verb: str) -> list[str]:
    prefix, body = _strip_verb(verb)
    out: list[str] = []
    if body:
        out.append(body)
    if prefix == "meny" and body:
        out.append("s" + body)
    elif prefix == "meng" and body and body[0] in "aiueo":
        out.extend(c + body for c in "kgh")
    elif prefix == "mem" and body and body[0] in "aiueo":
        out.extend(c + body for c in "pbf")
    elif prefix == "men" and body and body[0] in "aiueo":
        out.extend(c + body for c in "tdcj")
    stem = get_stemmer().stem(verb) or ""
    if stem:
        out.append(stem)
    seen: set[str] = set()
    ordered: list[str] = []
    for item in out:
        if item and item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def does_root(verb: str, headwords: set[str] | None = None) -> str:
    roots = morphology_roots(verb)
    headwords = headwords or set()
    stem = get_stemmer().stem(verb) or ""
    hits = [r for r in roots if r in headwords and len(r) >= 3 and r != verb]
    if stem in hits and len(stem) >= 4:
        return stem
    if hits:
        longer = [r for r in hits if not stem or len(r) > len(stem) or r == stem]
        pool = longer or hits
        if stem and len(stem) < 4:
            restored = [r for r in pool if r.endswith(stem) and len(r) > len(stem)]
            if restored:
                return max(restored, key=len)
        return max(pool, key=len)
    prefix, body = _strip_verb(verb)
    if prefix == "meny" and body:
        if stem and stem in verb and len(stem) >= 4:
            return stem
        return body if body.startswith("s") else "s" + body
    if prefix in {"meng", "mem", "men"} and body and body[0] in "aiueo":
        if stem and stem == body:
            return body
        if stem and stem in roots and stem != body:
            return stem
        restored = {"meng": "k", "mem": "p", "men": "t"}[prefix] + body
        if stem and restored.endswith(stem) and len(restored) > len(stem):
            return restored
        if prefix == "meng":
            return body
        return restored
    if stem and len(stem) >= 3:
        return stem
    return body or verb


def agent_verb(noun: str) -> str | None:
    word = noun.lower()
    for pref, repl in (("peny", "meny"), ("peng", "meng"), ("pem", "mem"), ("pen", "men"), ("pe", "me")):
        if word.startswith(pref) and len(word) > len(pref) + 2:
            return repl + word[len(pref) :]
    return None


ITEM_HEAD_RE = re.compile(
    r"^(?:cat|cairan|bahan|zat|alat|benda|barang|perkakas|minyak|bubuk|serbuk|kain|kertas|pita|lem|wadah)\s+pe",
    re.I,
)


def agent_item(definition: str, headwords: set[str] | None = None) -> bool:
    # "cat pengilap kayu": an item class followed by an agent noun with a known root
    return bool(ITEM_HEAD_RE.match(definition or "")) and bool(agent_does(definition, headwords))


def agent_does(definition: str, headwords: set[str] | None = None) -> list[tuple[str, str]]:
    # pengilap → mengilap → kilap, kept only when the root is a known headword
    out: list[tuple[str, str]] = []
    for match in AGENT_RE.finditer(definition or ""):
        noun = match.group(1).lower()
        if not noun.startswith(("peng", "peny", "pem", "pen")):
            continue
        verb = agent_verb(noun)
        if not verb:
            continue
        root = does_root(verb, headwords)
        if not root or len(root) < 3:
            continue
        if headwords and root not in headwords:
            continue
        if _blocked(root, get_stopwords()):
            continue
        out.append((noun, root))
    return out


def purpose_does(
    definition: str,
    headwords: set[str] | None = None,
) -> list[tuple[str, str, str]]:
    hits: list[tuple[str, str, str]] = []
    seen: set[str] = set()

    def add(surface: str, phrase: str) -> None:
        root = does_root(surface, headwords)
        if not root or root in seen or len(root) < 3:
            return
        if _blocked(root, get_stopwords()):
            return
        seen.add(root)
        hits.append((root, surface, phrase))

    for match in PURPOSE_RE.finditer(definition or ""):
        clause = match.group(1)
        phrase = match.group(0).strip()
        for tok in TOKEN_RE.findall(clause):
            surface = tok.lower()
            if surface in ANTONYM_VERB_STOP:
                continue
            if ME_VERB_RE.match(surface) and does_root(surface, headwords) != surface:
                add(surface, phrase)
    for noun, root in agent_does(definition, headwords):
        if root in seen:
            continue
        seen.add(root)
        hits.append((root, noun, noun))
    return hits


def reverse_antonyms(antonyms: dict[str, list[str]]) -> dict[str, set[str]]:
    stemmer = get_stemmer()
    rev: dict[str, set[str]] = {}
    for problem, ants in antonyms.items():
        for ant in ants:
            for key in {ant, stemmer.stem(ant) or ant, does_root(ant) if ME_VERB_RE.match(ant) else ant}:
                if key:
                    rev.setdefault(key, set()).add(problem)
    return rev


def reverse_sources(sources: dict[str, dict[str, list[str]]]) -> dict[str, dict[str, set[str]]]:
    return {name: reverse_antonyms(ops) for name, ops in sources.items()}


def antonym_solves(
    does_hits: list[tuple[str, str, str]],
    revs: dict[str, dict[str, set[str]]],
) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    stopwords = get_stopwords()
    for root, surface, _phrase in does_hits:
        if surface in ANTONYM_VERB_STOP:
            continue
        for name, rev in revs.items():
            for problem in sorted(rev.get(root, ())):
                cleaned = clean_problem(problem, stopwords=stopwords)
                if not cleaned or cleaned in seen:
                    continue
                seen.add(cleaned)
                out.append((cleaned, root, name))
    return out


def _field_token(prefix: str, term: str) -> str:
    return prefix + term.replace(" ", "_").replace("-", "_")


def index_field_text(rows: list[dict], slang: dict[str, str] | None = None) -> str:
    slang = slang or {}
    stemmer = get_stemmer()
    toks: list[str] = []
    seen: set[str] = set()

    def add(prefix: str, term: str) -> None:
        term = (term or "").strip().lower()
        if not term:
            return
        variants = {term, stemmer.stem(term) or term}
        if " " in term:
            first = term.split()[0]
            variants.add(first)
            variants.add(stemmer.stem(first) or first)
        mapped = slang.get(term)
        if mapped:
            variants.add(mapped)
            variants.add(stemmer.stem(mapped) or mapped)
        for variant in variants:
            token = _field_token(prefix, variant)
            if token not in seen:
                seen.add(token)
                toks.append(token)

    for row in rows:
        if row.get("solves"):
            add("solves_", row["solves"])
        if row.get("does"):
            add("does_", row["does"])
    return " ".join(toks)


def query_field_text(
    normalized: str,
    actions: list[str],
    slang: dict[str, str] | None = None,
    vocab: dict | None = None,
    solves_repeat: int = 1,
) -> str:
    slang = slang or {}
    stemmer = get_stemmer()
    stopwords = get_stopwords()
    toks: list[str] = []
    seen: set[str] = set()

    def add(prefix: str, term: str) -> None:
        term = (term or "").strip().lower()
        if not term or term in stopwords:
            return
        variants = {term, stemmer.stem(term) or term}
        mapped = slang.get(term)
        if mapped:
            variants.add(mapped)
            variants.add(stemmer.stem(mapped) or mapped)
        for variant in variants:
            if not variant or variant in stopwords:
                continue
            token = _field_token(prefix, variant)
            if vocab is not None and token not in vocab:
                continue
            if token not in seen:
                seen.add(token)
                toks.extend([token] * (solves_repeat if prefix == "solves_" else 1))

    for term in normalized.split():
        add("solves_", term)
    for term in actions:
        add("does_", term)
        add("does_", does_root(term))
    return " ".join(toks)


def explain_lists(rows: list[dict]) -> tuple[list[str], list[str]]:
    solves: list[str] = []
    does: list[str] = []
    seen_s: set[str] = set()
    seen_d: set[str] = set()
    for row in rows:
        problem = row.get("solves")
        if problem and problem not in seen_s:
            seen_s.add(problem)
            solves.append(problem)
        surface = row.get("surface") or row.get("does")
        if row.get("does") and surface and surface not in seen_d:
            seen_d.add(surface)
            does.append(surface)
    return solves[:EXPLAIN_MAX], does[:EXPLAIN_MAX]


def problem_vocab(sources: dict[str, dict[str, list[str]]], extra: set[str] | None = None) -> set[str]:
    stemmer = get_stemmer()
    vocab = set(extra or ())
    for problem in {p for ops in sources.values() for p in ops}:
        vocab.add(problem)
        vocab.add(stemmer.stem(problem) or problem)
    return vocab


def extract_sense(
    sense: dict,
    revs: dict[str, dict[str, set[str]]],
    headwords: set[str] | None = None,
    problems: set[str] | None = None,
) -> list[dict]:
    definition = sense.get("definition") or ""
    sense_id = sense.get("id") or ""
    rows: list[dict] = []
    does_hits = purpose_does(definition, headwords)
    vocab = problems if problems is not None else set()
    for pattern, problem, phrase in pattern_solves(definition, vocab):
        rows.append(
            {
                "sense_id": sense_id,
                "solves": problem,
                "phrase": phrase,
                "pattern": pattern,
            }
        )
    for root, surface, phrase in does_hits:
        rows.append(
            {
                "sense_id": sense_id,
                "does": root,
                "surface": surface,
                "phrase": phrase,
                "pattern": "agent" if surface == phrase and not ME_VERB_RE.match(surface) else "untuk",
            }
        )
    for problem, root, name in antonym_solves(does_hits, revs):
        rows.append(
            {
                "sense_id": sense_id,
                "solves": problem,
                "phrase": root,
                "pattern": name,
            }
        )
    return rows
