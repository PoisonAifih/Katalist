import json
import sys
from pathlib import Path

import pytest

from app import config
from app.nlp.solves import (
    agent_item,
    antonym_solves,
    reverse_sources,
    does_root,
    extract_sense,
    pattern_solves,
    purpose_does,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_opposites  # noqa: E402

LEX = {"terang", "pukul", "asah", "sapu", "usir", "kilap", "tajam", "tutup", "kencang", "nyala"}


def test_morphology_men_drop():
    assert does_root("menerangi", LEX) == "terang"
    assert does_root("memukul", LEX) == "pukul"
    assert does_root("mengasah", LEX) == "asah"
    assert does_root("menyapu", LEX) == "sapu"
    assert does_root("mengencangkan", LEX) == "kencang"


def test_pattern_agar_tidak_and_atau_chain():
    hits = pattern_solves("bahan supaya tidak bocor pada sambungan pipa")
    assert any(problem == "bocor" for _, problem, _ in hits)
    chain = pattern_solves("obat untuk mengusir atau membunuh nyamuk")
    assert any(problem == "nyamuk" for _, problem, _ in chain)


def test_stoplist_drops_common_words():
    hits = pattern_solves("alat untuk mengusir sesuatu agar tidak makan dan masuk")
    problems = {problem for _, problem, _ in hits}
    assert "makan" not in problems
    assert "masuk" not in problems
    assert "sesuatu" not in problems
    assert "dapat" not in {p for _, p, _ in pattern_solves("untuk mencegah dapat")}
    assert "makhluk" not in {p for _, p, _ in pattern_solves("untuk mengusir makhluk")}


def test_antonym_reverse_terang_gelap():
    antonyms = reverse_sources({"antonym": {"gelap": ["terang"], "tumpul": ["tajam", "asah"]}})
    does = purpose_does("alat untuk menerangi ruangan", LEX)
    added = antonym_solves(does, antonyms)
    assert any(problem == "gelap" and name == "antonym" for problem, _, name in added)
    blocked = antonym_solves(
        [("terang", "menerangkan", "untuk menerangkan")],
        antonyms,
    )
    assert blocked == []


def test_agent_noun_pengilap():
    rows = extract_sense(
        {
            "id": "pelitur#1",
            "word": "pelitur",
            "definition": "cat pengilap kayu",
        },
        reverse_sources({"antonym": {"kusam": ["kilap"]}}),
        LEX | {"kilap"},
    )
    assert any(row.get("does") == "kilap" for row in rows)
    assert any(row.get("solves") == "kusam" and row.get("pattern") == "antonym" for row in rows)


def test_problem_actions_have_no_items():
    payload = json.loads(config.PROBLEM_ACTIONS_PATH.read_text(encoding="utf-8"))
    assert payload
    for problem, entry in payload.items():
        assert "items" not in entry, problem
        assert entry.get("actions"), problem


def test_antonym_sources_keep_their_pattern_name():
    revs = reverse_sources({"antonym": {"gelap": ["terang"]}, "wordhoard": {"kusam": ["kilap"]}})
    does = [("terang", "menerangi", "untuk menerangi"), ("kilap", "mengilapkan", "untuk mengilapkan")]
    added = {(problem, name) for problem, _, name in antonym_solves(does, revs)}
    assert added == {("gelap", "antonym"), ("kusam", "wordhoard")}


def test_agent_item_needs_item_head_and_known_root():
    assert agent_item("cat pengilap kayu (kursi, meja)", {"kilap"})
    assert not agent_item("orang pengajar bahasa", {"ajar"})
    assert not agent_item("cat pengilap kayu", {"warna"})


def test_wordnet_opposites_adjectives_only():
    wn = pytest.importorskip("wn")
    try:
        id_wn, en_wn = build_opposites.load_wordnets()
    except wn.Error:
        pytest.skip("omw lexicons not installed")
    id_by_ili, en_by_ili = build_opposites.wordnet_maps(id_wn, en_wn)
    ops = build_opposites.wordnet_opposites(id_by_ili, en_by_ili)
    assert "bersih" in ops["kotor"]
    assert "tajam" in ops["tumpul"]
