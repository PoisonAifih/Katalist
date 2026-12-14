from app.nlp.auto_links import build_links, pattern_problems, purpose_verbs, stem_phrase


def test_purpose_verbs_untuk_and_agar():
    defs = "alat untuk menajamkan pisau agar tajam"
    verbs = purpose_verbs(defs)
    assert "menajamkan" in verbs or any("menajamkan" in v for v in verbs)


def test_stem_causative():
    from app.nlp.auto_links import verb_root_candidates

    assert "tajam" in verb_root_candidates("menajamkan")
    assert "kilap" in verb_root_candidates("mengilapkan")
    assert stem_phrase("membersihkan") == "bersih"


def test_pattern_agar_tidak_and_pembasmi():
    d1 = "bahan supaya tidak bocor pada sambungan pipa"
    assert any(p == "bocor" for _, p in pattern_problems(d1))
    d2 = "obat pembasmi nyamuk di rumah"
    hits = pattern_problems(d2)
    assert any("nyamuk" in p for _, p in hits)


def test_antonym_bridge_links_asahan():
    antonyms = {"tumpul": ["tajam"]}
    senses = [
        {
            "word": "asahan",
            "definition": "alat untuk menajamkan pisau yang tumpul",
        },
        {
            "word": "alegori",
            "definition": "cerita untuk menerangkan suatu maksud",
        },
    ]
    links = build_links(senses, antonyms, seed={"asahan"}, extras=set())
    words = {row["word"] for row in links.get("tumpul", [])}
    assert "asahan" in words
    # menerangkan → terang is stoplisted
    alegori_probs = [
        p for p, rows in links.items() if any(r["word"] == "alegori" for r in rows)
    ]
    assert not alegori_probs


def test_pattern_link_obat_nyamuk():
    antonyms = {}
    senses = [
        {
            "word": "obat nyamuk",
            "definition": "obat untuk mengusir nyamuk di kamar",
        }
    ]
    links = build_links(senses, antonyms, seed=set(), extras={"obat nyamuk"})
    assert any(r["word"] == "obat nyamuk" for r in links.get("nyamuk", []))
