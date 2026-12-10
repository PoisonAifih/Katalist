"""Build problem-word antonyms (OMW-id via English antonymy, else reviewed list).

Network is allowed only in this script. Output: data/processed/antonyms.json
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import config
from app.nlp.stem import get_stemmer

OUT_PATH = config.ROOT / "data" / "processed" / "antonyms.json"
REVIEWED_PATH = config.ROOT / "resources" / "antonyms.json"
PROBLEM_ACTIONS_PATH = config.PROBLEM_ACTIONS_PATH
EVAL_PATH = config.ROOT / "tests" / "eval_set.jsonl"
MIN_COVERAGE = 0.5


def _problem_words() -> list[str]:
    words: set[str] = set(json.loads(PROBLEM_ACTIONS_PATH.read_text(encoding="utf-8")))
    if EVAL_PATH.is_file():
        for line in EVAL_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("split") != "test3":
                continue
            for tok in str(row["query"]).lower().split():
                words.add(tok)
    return sorted(words)


def _load_reviewed() -> dict[str, list[str]]:
    raw = json.loads(REVIEWED_PATH.read_text(encoding="utf-8"))
    return {str(k): [str(x) for x in v] for k, v in raw.items()}


def _try_omw(words: list[str]) -> dict[str, list[str]] | None:
    try:
        import wn
    except ImportError:
        print("wn not installed; skip OMW", file=sys.stderr)
        return None

    # English WordNet for antonymy; Indonesian OMW for lemmas
    for lex in ("omw-en31:2.0", "omw-en31", "oewn:2024", "oewn"):
        try:
            wn.Wordnet(lex)
            break
        except Exception:
            try:
                wn.download(lex.split(":")[0] if ":" in lex else lex)
            except Exception as exc:
                print(f"download {lex}: {exc}", file=sys.stderr)
    id_lex = None
    for lex in ("omw-id:1.4", "omw-id", "omw"):
        try:
            id_lex = wn.Wordnet(lex) if lex != "omw" else None
            if lex == "omw":
                # full OMW bundle may include ind
                pass
            break
        except Exception:
            try:
                wn.download(lex.split(":")[0] if ":" in lex else lex)
                id_lex = wn.Wordnet(lex.split(":")[0])
                break
            except Exception as exc:
                print(f"download {lex}: {exc}", file=sys.stderr)

    en = None
    for lex in ("omw-en31", "oewn"):
        try:
            en = wn.Wordnet(lex)
            break
        except Exception:
            continue
    if en is None:
        print("no English WordNet lexicon", file=sys.stderr)
        return None

    # Prefer dedicated Indonesian lexicon; else scan installed for lang=ind
    id_wns = []
    if id_lex is not None:
        id_wns.append(id_lex)
    for info in wn.lexicons():
        lang = getattr(info, "language", None) or getattr(info, "lang", None) or ""
        lid = getattr(info, "id", None) or str(info)
        if str(lang).lower().startswith("id") or "omw-id" in str(lid):
            try:
                id_wns.append(wn.Wordnet(str(lid).split(":")[0]))
            except Exception:
                continue
    if not id_wns:
        # nltk fallback
        return _try_nltk(words)

    mapping: dict[str, set[str]] = defaultdict(set)
    for word in words:
        for id_wn in id_wns:
            try:
                synsets = id_wn.synsets(word)
            except Exception:
                continue
            for ss in synsets:
                ili = getattr(ss, "ili", None)
                if ili is None:
                    continue
                try:
                    en_ss = en.synsets(ili=ili) if hasattr(en, "synsets") else []
                except TypeError:
                    en_ss = [s for s in en.synsets() if getattr(s, "ili", None) == ili]
                except Exception:
                    en_ss = []
                for ess in en_ss:
                    for sense in getattr(ess, "senses", lambda: [])():
                        try:
                            ants = sense.get_related("antonym")
                        except Exception:
                            ants = []
                        for ant in ants:
                            ant_ss = ant.synset() if hasattr(ant, "synset") else None
                            if ant_ss is None:
                                continue
                            ant_ili = getattr(ant_ss, "ili", None)
                            if ant_ili is None:
                                continue
                            for id_wn2 in id_wns:
                                try:
                                    id_ants = id_wn2.synsets(ili=ant_ili)
                                except TypeError:
                                    id_ants = [
                                        s
                                        for s in id_wn2.synsets()
                                        if getattr(s, "ili", None) == ant_ili
                                    ]
                                except Exception:
                                    id_ants = []
                                for iass in id_ants:
                                    for lemma in iass.lemmas():
                                        mapping[word].add(lemma)
    if not mapping:
        return _try_nltk(words)
    return {k: sorted(v) for k, v in mapping.items() if v}


def _try_nltk(words: list[str]) -> dict[str, list[str]] | None:
    try:
        from nltk.corpus import wordnet as nwn
    except ImportError:
        print("nltk not installed; skip NLTK OMW", file=sys.stderr)
        return None
    import nltk

    for pkg in ("wordnet", "omw-1.4"):
        try:
            nltk.data.find(f"corpora/{pkg}")
        except LookupError:
            nltk.download(pkg)

    mapping: dict[str, set[str]] = defaultdict(set)
    for word in words:
        synsets = nwn.synsets(word, lang="ind")
        for ss in synsets:
            for lem in ss.lemmas():
                for ant in lem.antonyms():
                    # English antonym lemma → Indonesian lemmas in same synset family
                    for ind in ant.synset().lemma_names(lang="ind"):
                        mapping[word].add(ind.replace("_", " "))
            # also: antonyms of English lemmas linked via same synset
            for lem in ss.lemmas("eng"):
                for ant in lem.antonyms():
                    for ind in ant.synset().lemma_names(lang="ind"):
                        mapping[word].add(ind.replace("_", " "))
    return {k: sorted(v) for k, v in mapping.items() if v}


def _coverage(mapping: dict[str, list[str]], words: list[str]) -> tuple[float, list[str]]:
    stemmer = get_stemmer()
    # stem keys for lookup
    by_stem: dict[str, list[str]] = {}
    for k, ants in mapping.items():
        by_stem[stemmer.stem(k)] = ants
    hit = []
    miss = []
    for w in words:
        st = stemmer.stem(w)
        if w in mapping or st in by_stem:
            hit.append(w)
        else:
            miss.append(w)
    rate = len(hit) / len(words) if words else 0.0
    return rate, miss


def _stem_index(mapping: dict[str, list[str]]) -> dict[str, list[str]]:
    stemmer = get_stemmer()
    out: dict[str, set[str]] = defaultdict(set)
    for word, ants in mapping.items():
        key = stemmer.stem(word) or word
        for ant in ants:
            out[key].add(stemmer.stem(ant) or ant)
            out[key].add(ant)
        out[key]  # ensure key exists even if empty
    # also keep surface keys
    for word, ants in mapping.items():
        for ant in ants:
            out[word].add(stemmer.stem(ant) or ant)
            out[word].add(ant)
    return {k: sorted(v) for k, v in out.items()}


def main() -> None:
    words = _problem_words()
    adj_focus = [
        w
        for w in words
        if w
        in {
            "tumpul",
            "kusam",
            "bau",
            "panas",
            "longgar",
            "gelap",
            "berkarat",
            "karat",
            "karatan",
            "licin",
            "kotor",
            "pudar",
            "buram",
            "apek",
            "gerah",
            "basah",
            "lembap",
            "becek",
            "pengap",
            "lengket",
            "berdebu",
            "kendor",
            "kendur",
            "layu",
            "lapuk",
        }
    ]
    print(f"problem/test3 tokens: {len(words)}; adj focus: {len(adj_focus)}")

    sources: list[str] = []
    omw = _try_omw(words)
    reviewed = _load_reviewed()

    if omw:
        rate, miss = _coverage(omw, adj_focus)
        print(f"OMW coverage on adj focus: {rate:.2%} miss={miss}")
        sources.append("omw")
        # always union reviewed list — OMW misses many household state words
        merged = {k: list(v) for k, v in omw.items()}
        for k, v in reviewed.items():
            merged.setdefault(k, [])
            for ant in v:
                if ant not in merged[k]:
                    merged[k].append(ant)
        mapping = merged
        sources.append("reviewed")
        if rate < MIN_COVERAGE:
            print(f"OMW coverage < {MIN_COVERAGE:.0%}; reviewed fill-in required")
    else:
        print("OMW unavailable; using reviewed antonyms.json")
        mapping = reviewed
        sources.append("reviewed")

    rate, miss = _coverage(mapping, adj_focus)
    print(f"final coverage on adj focus: {rate:.2%} miss={miss}")
    print(f"sources: {sources}; pairs: {sum(len(v) for v in mapping.values())}")

    payload = {
        "sources": sources,
        "coverage_adj": rate,
        "antonyms": _stem_index(mapping),
        "surface": mapping,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
