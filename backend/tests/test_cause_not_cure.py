from app.nlp.ranker import _cause_not_cure_hit


def test_penalizes_cause_tool_definition():
    assert _cause_not_cure_hit("alat untuk merobek", {"robek", "baju"})


def test_skips_agar_tidak_style_definition():
    assert not _cause_not_cure_hit(
        "bahan perekat untuk menutup celah agar tidak bocor",
        {"bocor", "keran"},
    )


def test_no_hit_when_stem_not_in_query():
    assert not _cause_not_cure_hit("alat untuk merobek", {"bocor", "keran"})
