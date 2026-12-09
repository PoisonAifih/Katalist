from urllib.parse import unquote, unquote_plus

from app.links import build_links, build_variants, clear_links_cache, marketplace_urls


def test_marketplace_url_encoding_spaces_and_ampersand():
    urls = marketplace_urls("cat kayu & besi")
    assert " " not in urls["tokopedia"]
    assert " " not in urls["shopee"]
    assert " " not in urls["blibli"]
    assert " " not in urls["lazada"]
    assert unquote_plus(urls["tokopedia"].split("q=", 1)[1]) == "cat kayu & besi"
    assert unquote_plus(urls["shopee"].split("keyword=", 1)[1]) == "cat kayu & besi"
    assert unquote(urls["blibli"].rsplit("/", 1)[1]) == "cat kayu & besi"
    assert unquote_plus(urls["lazada"].split("q=", 1)[1]) == "cat kayu & besi"
    assert "%26" in urls["tokopedia"] or "&amp;" not in urls["tokopedia"]


def test_build_variants_context_first():
    clear_links_cache()
    sense = {"examples": ["cat air", "cat minyak"], "definition": "bahan pewarna"}
    variants = build_variants("cat", sense, "pagar kayu kusam", max_extra=3)
    assert variants[0] == "cat kayu"
    assert "cat air" in variants
    assert "cat batik" not in variants
    assert len(variants) <= 3
    assert "cat" not in variants


def test_no_duplicate_context_or_idiom_compounds():
    clear_links_cache()
    wastafel = build_variants("wastafel", {"examples": []}, "wastafel mampet")
    assert "wastafel wastafel" not in wastafel
    penyedot = build_variants(
        "penyedot wc",
        {"examples": ["penyedot wc kloset"]},
        "wastafel mampet",
    )
    assert "penyedot wc wastafel" not in penyedot
    assert all(v != "turus negara" for v in build_variants("turus", {"examples": []}, "pagar kayu"))
    assert all(v != "tap mpr" for v in build_variants("tap", {"examples": []}, "keran bocor"))
    assert all(v != "kunci leter t" for v in build_variants("kunci", {"examples": []}, "baut kendor"))
    assert all(v != "paku banten" for v in build_variants("paku", {"examples": []}, "baut kendor"))


def test_build_links_one_entry_per_variant_term():
    variants = ["cat kayu", "cat air"]
    links = build_links("cat", variants)
    terms = [item["term"] for item in links]
    assert terms == ["cat", "cat kayu", "cat air"]
    assert len(links) == 1 + len(variants)
    for variant in variants:
        row = next(item for item in links if item["term"] == variant)
        assert set(row) >= {"term", "tokopedia", "shopee", "blibli", "lazada"}
        assert variant.replace(" ", "+") in row["tokopedia"] or "cat" in row["tokopedia"]
