import pytest

from services.countries import comtrade_code, mentions, normalize, pair, un_names


@pytest.mark.parametrize("raw,expected", [
    ("usa", "USA"), ("U.S.", "USA"), ("United States of America", "USA"), ("America", "USA"),
    ("uk", "UK"), ("Britain", "UK"), ("United Kingdom", "UK"), ("Great Britain", "UK"),
    ("Russian Federation", "RUSSIA"), ("DPRK", "NORTH KOREA"),
    ("Republic of Korea", "SOUTH KOREA"), ("Türkiye", "TURKEY"), ("Viet Nam", "VIETNAM"),
])
def test_normalise(raw, expected):
    assert normalize(raw) == expected


def test_pair_is_order_and_spelling_independent():
    assert pair("Britain", "America") == pair("usa", "UK")


@pytest.mark.parametrize("name", ["Niger", "South Sudan", "Guinea", "Nowhereland", "Omania"])
def test_comtrade_is_exact_match_only(name):
    assert comtrade_code(name) not in ("566", "729", "512")


def test_un_names_cover_split_spellings():
    assert "IRAN (ISLAMIC REPUBLIC OF)" in un_names("Iran")
    assert "VENEZUELA (BOLIVARIAN REPUBLIC OF)" in un_names("venezuela")
    assert "TÜRKİYE" in un_names("Turkey")


@pytest.mark.parametrize("text,country,expected", [
    ("US and Iran resume talks", "USA", True),
    ("U . S . sanctions Iran", "USA", True),
    ("Tell us more about trade", "USA", False),
    ("Latin America summit", "USA", False),
    ("Indiana governor speaks", "INDIA", False),
    ("Indian Ocean drill", "INDIA", False),
    ("Nigeria votes", "NIGER", False),
    ("South Sudan talks", "SUDAN", False),
])
def test_text_mentions(text, country, expected):
    assert mentions(text, country) is expected


def test_every_known_name_resolves_to_itself():
    from services import countries
    for cid in countries.known_ids():
        data = countries._TABLE[cid]
        for name in [cid, *data["names"], *data["acronyms"]]:
            assert normalize(name) == cid, name
            assert normalize(f"  {name.lower()}  ") == cid, name


@pytest.mark.parametrize("raw", [None, "", "   "])
def test_empty_names(raw):
    assert normalize(raw) is None


def test_unknown_names_are_cleaned_not_guessed():
    assert normalize("  Atlantis! ") == "ATLANTIS"
