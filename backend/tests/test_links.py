from urllib.parse import unquote, unquote_plus

from app.links import build_links, build_variants, marketplace_urls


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
    sense = {"examples": ["cat air", "cat minyak"], "definition": "bahan pewarna"}
    variants = build_variants("cat", sense, "pagar kayu kusam", max_extra=3)
    assert variants[0] == "cat kayu"
    assert "cat air" in variants
    assert len(variants) <= 3
    assert "cat" not in variants


def test_build_links_includes_headword_and_variants():
    links = build_links("cat", ["cat kayu", "cat air"])
    terms = [item["term"] for item in links]
    assert terms == ["cat", "cat kayu", "cat air"]
    for item in links:
        assert set(item) >= {"term", "tokopedia", "shopee", "blibli", "lazada"}
