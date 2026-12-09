from app.nlp.aliases import build_aliases, clean_target
from app.nlp.expand import expand
from app.nlp.normalize import collapse_repeats, normalize
from app import config


def test_normalize_basic_and_collapse():
    assert collapse_repeats("bocooor") == "bocor"
    assert collapse_repeats("saat") == "saat"
    assert collapse_repeats("maaf") == "maaf"
    assert normalize("Keran Bocooor!!! 😂 https://x.test") == "keran bocor"


def test_normalize_slang_and_english():
    text = normalize("my sink is clogged and rusty, need glue and tape")
    assert "wastafel" in text
    assert "tersumbat" in text
    assert "karatan" in text
    assert "lem" in text
    assert "selotip" in text


def test_normalize_aliases_amplas_not_selang(tmp_path, monkeypatch):
    aliases = {"amplas": "ampelas"}
    assert normalize("mau ngamplas kayu", aliases=aliases) == "mau ampelas kayu"
    assert normalize("selang air bocor", aliases=aliases) == "selang air bocor"


def test_build_aliases_safety():
    aliases = build_aliases(config.RAW_PATH)
    assert aliases.get("amplas") == "ampelas"
    assert "selang" not in aliases
    assert clean_target("→ slang (2)") == "slang"


def test_expand_bocor_and_mati_lampu():
    text, terms, items = expand("keran bocor")
    assert "tambal" in terms
    assert "selotip pipa" in items
    assert "sumbat" not in items
    assert "keran bocor" in text
    text2, terms2, items2 = expand("kamar mati lampu")
    assert "lampu" in terms2 or "terang" in terms2
    assert "cahaya" in terms2
    assert "lampu" in items2

