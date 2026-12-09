from app.kbbi_parser import assign_ids, filter_stage, parse_entry, parse_structured_row

CAT_RAW = (
    "cat  n 1 bahan pewarna (berupa barang cair, cairan yang kental, atau tepung): "
    "-- air, -- alis, -- bibir; 2 Tek bahan cair kental yang dibuat dari bahan pigmen "
    "dan zat pengikat, dapat diberi zat pewarna (untuk mewarnai suatu permukaan kayu, "
    "logam yang berfungsi sebagai lapisan pelindung atau dekorasi);"
)

CAT_SENSE_1 = {
    "word": "cat",
    "pos": "n",
    "label": None,
    "definition": "bahan pewarna (berupa barang cair, cairan yang kental, atau tepung)",
    "examples": ["cat air", "cat alis", "cat bibir"],
}

CAT_SENSE_2 = {
    "word": "cat",
    "pos": "n",
    "label": "Tek",
    "definition": (
        "bahan cair kental yang dibuat dari bahan pigmen dan zat pengikat, "
        "dapat diberi zat pewarna (untuk mewarnai suatu permukaan kayu, logam "
        "yang berfungsi sebagai lapisan pelindung atau dekorasi)"
    ),
    "examples": [],
}


def test_cat_raw_entry_matches_plan():
    senses = parse_entry("cat", CAT_RAW)
    assert senses == [CAT_SENSE_1, CAT_SENSE_2]
    numbered = assign_ids(senses)
    assert [sense["id"] for sense in numbered] == ["cat#1", "cat#2"]


def test_real_entries_from_download():
    lem, _ = parse_structured_row(
        {
            "key": "lem",
            "kelas": "Nomina",
            "submakna": "barang cair atau liat, dipakai untuk merekatkan sesuatu pada barang lain; perekat",
            "contoh": None,
        }
    )
    assert lem == {
        "word": "lem",
        "pos": "n",
        "label": None,
        "definition": "barang cair atau liat, dipakai untuk merekatkan sesuatu pada barang lain; perekat",
        "examples": [],
    }
    assert filter_stage(lem) == "function"

    sapu, _ = parse_structured_row(
        {
            "key": "sapu",
            "kelas": "Nomina",
            "submakna": (
                "alat rumah tangga dibuat dari ijuk (lidi, sabut, dan sebagainya) "
                "yang diikat menjadi berkas, diberi tangkai pendek atau panjang "
                "untuk membersihkan debu, sampah, dan sebagainya"
            ),
            "contoh": "-- ijuk; -- lidi",
        }
    )
    assert sapu["word"] == "sapu"
    assert sapu["pos"] == "n"
    assert sapu["label"] is None
    assert sapu["examples"] == ["sapu ijuk", "sapu lidi"]
    assert "membersihkan" in sapu["definition"]
    assert filter_stage(sapu) == "function"

    bercat, unknown = parse_structured_row(
        {
            "key": "bercat",
            "kelas": "Verba",
            "submakna": "diwarnai dengan cat",
            "contoh": "temboknya ~ hijau",
        }
    )
    assert unknown == []
    assert bercat == {
        "word": "bercat",
        "pos": "v",
        "label": None,
        "definition": "diwarnai dengan cat",
        "examples": ["temboknya bercat hijau"],
    }


def test_real_cat_teknik_row_maps_label():
    sense, unknown = parse_structured_row(
        {
            "key": "cat",
            "kelas": "Nomina; Teknik",
            "submakna": CAT_SENSE_2["definition"],
            "contoh": None,
        }
    )
    assert unknown == []
    assert sense["pos"] == "n"
    assert sense["label"] == "Tek"
    assert sense["definition"] == CAT_SENSE_2["definition"]
    assert sense["examples"] == []


def test_filter_drops_ki_and_non_function():
    ki, _ = parse_structured_row(
        {
            "key": "adiratna",
            "kelas": "Nomina; kiasan",
            "submakna": "perempuan yang cantik",
            "contoh": None,
        }
    )
    plain, _ = parse_structured_row(
        {
            "key": "a",
            "kelas": "Nomina",
            "submakna": "huruf pertama abjad Indonesia",
            "contoh": None,
        }
    )
    assert ki["label"] == "ki"
    assert filter_stage(ki) == "pos"
    assert filter_stage(plain) == "label"
