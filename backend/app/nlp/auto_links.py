"""Extract problem→item links from KBBI definitions (antonym bridge + patterns)."""

from __future__ import annotations

import re
from collections import defaultdict

from app.kbbi_parser import FUNCTION_RE
from app.nlp.stem import get_stemmer

_PHRASE = r"([a-z0-9\-]+)(?:\s+([a-z0-9\-]+))?"
_PHRASE_STOP = frozenset(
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
        "sifat",
        "keadaan",
        "gejala",
        "reaksi",
        "bagian",
    }
)

PURPOSE_RE = re.compile(
    rf"(?:untuk|dipakai\s+untuk|digunakan\s+untuk|berfungsi(?:\s+untuk)?|agar|supaya)\s+{_PHRASE}",
    re.I,
)

PATTERN_RES: list[tuple[str, re.Pattern[str]]] = [
    ("agar_tidak", re.compile(rf"\bagar\s+tidak\s+{_PHRASE}", re.I)),
    ("supaya_tidak", re.compile(rf"\bsupaya\s+tidak\s+{_PHRASE}", re.I)),
    ("mencegah", re.compile(rf"\buntuk\s+mencegah\s+{_PHRASE}", re.I)),
    ("mengusir", re.compile(rf"\buntuk\s+mengusir\s+{_PHRASE}", re.I)),
    ("membasmi", re.compile(rf"\buntuk\s+membasmi\s+{_PHRASE}", re.I)),
    ("menghilangkan", re.compile(rf"\buntuk\s+menghilangkan\s+{_PHRASE}", re.I)),
    ("mengatasi", re.compile(rf"\buntuk\s+mengatasi\s+{_PHRASE}", re.I)),
    ("pembasmi", re.compile(rf"\bpembasmi\s+{_PHRASE}", re.I)),
    ("pengusir", re.compile(rf"\bpengusir\s+{_PHRASE}", re.I)),
    ("penangkal", re.compile(rf"\bpenangkal\s+{_PHRASE}", re.I)),
    ("pencegah", re.compile(rf"\bpencegah\s+{_PHRASE}", re.I)),
]

# surface verbs whose root is polysemous (menerangkan≠menerangi)
VERB_STOPLIST = frozenset(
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

# roots that still flood when the surface verb is not stoplisted
ROOT_STOPLIST = frozenset(
    {
        "tutup",
        "lancar",
        "buka",
        "buat",
        "jadi",
        "beri",
        "ambil",
        "lihat",
        "tahu",
        "kata",
        "ucap",
        "sebut",
        "nama",
        "arti",
        "maksud",
        "kuat",  # menguatkan argument/bastion noise
        "kokoh",
    }
)

DEFAULT_STOPLIST = ROOT_STOPLIST  # exported name used by build script

PROBLEM_STOP = frozenset(
    {
        "ada",
        "banyak",
        "jalan",
        "di",
        "agar",
        "atau",
        "dan",
        "baik",
        "roh",
        "penyakit",
        "sakit",
        "gejala",
        "sifat",
        "keadaan",
        "orang",
        "tubuh",
        "anak",
        "air",
        "tanah",
        "udara",
        "waktu",
        "cara",
        "alat",
        "bahan",
        "suatu",
        "rasa",
        "serangan",
        "lanturan",
        "bantal",
        "anjing",
        "susut",
        "dimakan",
        "berubah",
    }
)

PE_PREFIX = re.compile(r"^(peny|peng|pem|pen|per|pe)", re.I)


def _phrase_from_match(match: re.Match[str]) -> str:
    first = (match.group(1) or "").lower()
    second = (match.group(2) or "").lower()
    if second and second not in _PHRASE_STOP:
        return f"{first} {second}"
    return first


def purpose_verbs(definition: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for match in PURPOSE_RE.finditer(definition or ""):
        phrase = _phrase_from_match(match)
        if phrase and phrase not in seen:
            seen.add(phrase)
            found.append(phrase)
    return found


def pattern_problems(definition: str) -> list[tuple[str, str]]:
    hits: list[tuple[str, str]] = []
    text = definition or ""
    for name, regex in PATTERN_RES:
        for match in regex.finditer(text):
            phrase = _phrase_from_match(match)
            if phrase and phrase.split()[0] not in PROBLEM_STOP:
                hits.append((name, phrase))
    return hits


def stem_phrase(phrase: str, stemmer=None) -> str:
    stemmer = stemmer or get_stemmer()
    parts = [stemmer.stem(tok) or tok for tok in phrase.split()]
    return " ".join(p for p in parts if p)


def verb_root_candidates(verb: str, stemmer=None) -> set[str]:
    """Sastrawi stem plus meN-/-kan reverse candidates (menajamkan→tajam)."""
    stemmer = stemmer or get_stemmer()
    token = verb.strip().lower().split()[0] if verb.strip() else ""
    out: set[str] = set()
    if not token:
        return out
    out.add(token)
    out.add(stemmer.stem(token) or token)

    core = token
    for suf in ("kannya", "kan", "nya", "i"):
        if core.endswith(suf) and len(core) - len(suf) >= 3:
            core = core[: -len(suf)]
            break
    out.add(core)
    out.add(stemmer.stem(core) or core)

    rest = core
    if rest.startswith("meny") and len(rest) > 5:
        out.add("s" + rest[4:])
    elif rest.startswith("meng") and len(rest) > 5:
        body = rest[4:]
        out.add(body)
        if body and body[0] in "aiueo":
            out.update({"k" + body, "g" + body, "h" + body})
    elif rest.startswith("mem") and len(rest) > 4:
        body = rest[3:]
        out.add(body)
        if body and body[0] in "aiueo":
            out.update({"p" + body, "b" + body, "f" + body})
    elif rest.startswith("men") and len(rest) > 4:
        body = rest[3:]
        out.add(body)
        if body and body[0] in "aiueo":
            out.update({"t" + body, "d" + body, "c" + body, "j" + body})
    elif rest.startswith("me") and len(rest) > 4:
        out.add(rest[2:])

    for cand in list(out):
        if cand:
            out.add(stemmer.stem(cand) or cand)
    return {c for c in out if c}


def eligible_sense(sense: dict, seed: set[str], extras: set[str]) -> bool:
    word = sense.get("word") or ""
    if word in seed or word in extras:
        return True
    return FUNCTION_RE.search(sense.get("definition") or "") is not None


def build_links(
    senses: list[dict],
    antonyms: dict[str, list[str]],
    *,
    seed: set[str],
    extras: set[str],
    stoplist: set[str] | frozenset[str] = DEFAULT_STOPLIST,
) -> dict[str, list[dict]]:
    """problem_stem → [{word, source, support, evidence}, ...]"""
    stemmer = get_stemmer()
    ant_to_problems: dict[str, set[str]] = defaultdict(set)
    for problem, ants in antonyms.items():
        if problem in PROBLEM_STOP:
            continue
        pstem = stemmer.stem(problem) or problem
        for ant in ants:
            ant_to_problems[stemmer.stem(ant) or ant].add(pstem)
            ant_to_problems[ant].add(pstem)

    bucket: dict[tuple[str, str, str], dict] = {}

    def keep_antonym(word: str, problem: str, definition: str) -> bool:
        if word in seed or word in extras:
            return True
        if problem in definition.lower():
            return True
        first = word.split()[0]
        if PE_PREFIX.match(first):
            return True
        # short concrete tool nouns already in the index as function senses
        return len(word.split()) <= 2 and len(first) <= 12 and first in seed | extras

    def add(problem: str, word: str, source: str, evidence: str) -> None:
        first = problem.split()[0] if problem else ""
        if not problem or first in PROBLEM_STOP or first in _PHRASE_STOP:
            return
        key = (problem, word, source)
        if key not in bucket:
            bucket[key] = {"word": word, "source": source, "support": 0, "evidence": []}
        bucket[key]["support"] += 1
        if len(bucket[key]["evidence"]) < 3:
            bucket[key]["evidence"].append(evidence)

    for sense in senses:
        if not eligible_sense(sense, seed, extras):
            continue
        word = sense["word"]
        definition = sense.get("definition") or ""

        for verb in purpose_verbs(definition):
            surface = verb.split()[0]
            if surface in VERB_STOPLIST:
                continue
            roots = verb_root_candidates(verb, stemmer)
            if roots & stoplist:
                continue
            problems: set[str] = set()
            for root in roots:
                problems |= ant_to_problems.get(root, set())
            for problem in problems:
                if keep_antonym(word, problem, definition):
                    add(problem, word, "antonym", f"{word}: {definition[:120]}")

        for pname, phrase in pattern_problems(definition):
            pstem = stem_phrase(phrase, stemmer)
            raw = phrase.strip().lower()
            if not pstem or pstem.split()[0] in PROBLEM_STOP | _PHRASE_STOP:
                continue
            add(pstem, word, "pattern", f"{pname}|{word}: {definition[:120]}")
            if raw != pstem and raw.split()[0] not in PROBLEM_STOP | _PHRASE_STOP:
                add(raw, word, "pattern", f"{pname}|{word}: {definition[:120]}")
            first = pstem.split()[0]
            if first != pstem and first not in PROBLEM_STOP:
                add(first, word, "pattern", f"{pname}|{word}: {definition[:120]}")

    by_problem: dict[str, list[dict]] = defaultdict(list)
    for (problem, _word, _source), row in bucket.items():
        by_problem[problem].append(row)

    for problem, rows in by_problem.items():
        rows.sort(key=lambda r: (-r["support"], r["source"], r["word"]))
    return dict(by_problem)
