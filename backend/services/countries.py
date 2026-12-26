"""
The single source of truth for country names.

Every agent, the orchestrator dictionaries, the GDELT cache key and the brief
brief builder resolve names through this module. A country is identified by its
canonical id (e.g. "USA", "UK", "RUSSIA").
"""

import re
import unicodedata

# canonical id -> data
#   names:    spellings matched case-insensitively (input aliases and in text)
#   acronyms: matched case-sensitively in text, so "us" the pronoun is ignored
#   demonyms: matched in text only
#   query:    name sent to GDELT / NewsAPI
#   comtrade: UN Comtrade reporter code
#   un:       every spelling of the country in the UN voting CSV
_TABLE: dict[str, dict] = {}


def _add(cid, *, names=(), acronyms=(), demonyms=(), query=None, comtrade=None, un=None):
    _TABLE[cid] = {
        "names": [cid.title(), *names] if cid not in ("USA", "UK", "UAE", "DRC") else list(names),
        "acronyms": list(acronyms),
        "demonyms": list(demonyms),
        "query": query or cid.title(),
        "comtrade": comtrade,
        "un": list(un) if un is not None else [cid],
    }


_add("USA", names=["United States of America", "United States", "America"],
     acronyms=["USA", "US", "U.S.A.", "U.S."], demonyms=["American", "Americans"],
     query="United States", comtrade="842", un=["UNITED STATES"])
_add("UK", names=["United Kingdom", "Great Britain", "Britain", "England"],
     acronyms=["UK", "U.K."], demonyms=["British"],
     query="United Kingdom", comtrade="826", un=["UNITED KINGDOM"])
_add("RUSSIA", names=["Russian Federation"], demonyms=["Russian", "Russians"],
     comtrade="643", un=["RUSSIAN FEDERATION"])
_add("CHINA", names=["People's Republic of China", "PRC"], demonyms=["Chinese"], comtrade="156")
_add("INDIA", demonyms=["Indian", "Indians"], comtrade="699")
_add("PAKISTAN", demonyms=["Pakistani", "Pakistanis"], comtrade="586")
_add("ISRAEL", demonyms=["Israeli", "Israelis"], comtrade="376")
_add("UKRAINE", demonyms=["Ukrainian", "Ukrainians"], comtrade="804")
_add("FRANCE", demonyms=["French"], comtrade="251")
_add("GERMANY", demonyms=["German", "Germans"], comtrade="276",
     un=["GERMANY", "GERMANY, FEDERAL REPUBLIC OF"])
_add("IRAN", names=["Islamic Republic of Iran"], demonyms=["Iranian", "Iranians"],
     comtrade="364", un=["IRAN", "IRAN (ISLAMIC REPUBLIC OF)"])
_add("JAPAN", demonyms=["Japanese"], comtrade="392")
_add("SOUTH KOREA", names=["Republic of Korea", "ROK"], demonyms=["South Korean"],
     comtrade="410", un=["REPUBLIC OF KOREA"])
_add("NORTH KOREA", names=["DPRK", "Democratic People's Republic of Korea"],
     demonyms=["North Korean"], comtrade="408",
     un=["DEMOCRATIC PEOPLE'S REPUBLIC OF KOREA"])
_add("TURKEY", names=["Türkiye", "Turkiye"], demonyms=["Turkish"], comtrade="792",
     un=["TURKEY", "TÜRKİYE", "TÜRKÝYE"])
_add("SAUDI ARABIA", demonyms=["Saudi", "Saudis"], comtrade="682")
_add("UAE", names=["United Arab Emirates", "Emirates"], acronyms=["UAE"], demonyms=["Emirati"],
     query="United Arab Emirates", comtrade="784", un=["UNITED ARAB EMIRATES"])
_add("SYRIA", names=["Syrian Arab Republic"], demonyms=["Syrian", "Syrians"],
     comtrade="760", un=["SYRIA", "SYRIAN ARAB REPUBLIC"])
_add("VENEZUELA", names=["Bolivarian Republic of Venezuela"], demonyms=["Venezuelan"],
     comtrade="862", un=["VENEZUELA", "VENEZUELA (BOLIVARIAN REPUBLIC OF)"])
_add("BOLIVIA", names=["Plurinational State of Bolivia"], demonyms=["Bolivian"],
     comtrade="068", un=["BOLIVIA", "BOLIVIA (PLURINATIONAL STATE OF)"])
_add("VIETNAM", names=["Viet Nam"], demonyms=["Vietnamese"], comtrade="704", un=["VIET NAM"])
_add("LAOS", comtrade="418", un=["LAOS", "LAO PEOPLE'S DEMOCRATIC REPUBLIC"])
_add("CZECHIA", names=["Czech Republic"], demonyms=["Czech"], comtrade="203",
     un=["CZECHIA", "CZECH REPUBLIC"])
_add("MYANMAR", names=["Burma"], demonyms=["Burmese"], comtrade="104", un=["MYANMAR", "BURMA"])
_add("MOLDOVA", names=["Republic of Moldova"], comtrade=None, un=["REPUBLIC OF MOLDOVA"])
_add("TANZANIA", names=["United Republic of Tanzania"], comtrade="834",
     un=["UNITED REPUBLIC OF TANZANIA"])
_add("LIBYA", names=["State of Libya"], demonyms=["Libyan"], comtrade="434",
     un=["LIBYA", "LIBYAN ARAB JAMAHIRIYA", "LIBYAN ARAB REPUBLIC"])
_add("DRC", names=["Democratic Republic of the Congo", "DR Congo", "Democratic Republic Congo"],
     acronyms=["DRC"], query="Democratic Republic Congo", comtrade=None,
     un=["DEMOCRATIC REPUBLIC OF THE CONGO", "ZAIRE"])
_add("CONGO", names=["Republic of the Congo"], un=["CONGO"])
_add("IVORY COAST", names=["Cote d'Ivoire", "Côte d'Ivoire"], comtrade="384",
     un=["IVORY COAST", "COTE D'IVOIRE", "CÔTE D'IVOIRE"])
_add("NETHERLANDS", demonyms=["Dutch"], comtrade="528",
     un=["NETHERLANDS", "NETHERLANDS (KINGDOM OF THE)"])
_add("NORTH MACEDONIA", names=["Macedonia"], comtrade="807",
     un=["NORTH MACEDONIA", "THE FORMER YUGOSLAV REPUBLIC OF MACEDONIA"])
_add("CABO VERDE", names=["Cape Verde"], comtrade="132", un=["CABO VERDE", "CAPE VERDE"])
_add("ESWATINI", names=["Swaziland"], comtrade="748", un=["ESWATINI", "SWAZILAND"])
_add("TIMOR-LESTE", names=["East Timor"], comtrade="626")
_add("TAIWAN", demonyms=["Taiwanese"], comtrade="490", un=[])
_add("KOSOVO", un=[])
_add("PALESTINE", demonyms=["Palestinian", "Palestinians"])

# (canonical, comtrade code, demonyms)
for _cid, _code, _dem in [
    ("CANADA", "124", ["Canadian"]), ("AUSTRALIA", "036", ["Australian"]),
    ("ITALY", "381", ["Italian"]), ("SPAIN", "724", ["Spanish"]),
    ("SWITZERLAND", "757", ["Swiss"]), ("SWEDEN", "752", ["Swedish"]),
    ("NORWAY", "578", ["Norwegian"]), ("DENMARK", "208", ["Danish"]),
    ("FINLAND", "246", ["Finnish"]), ("BELGIUM", "056", ["Belgian"]),
    ("AUSTRIA", "040", ["Austrian"]), ("POLAND", "616", ["Polish"]),
    ("PORTUGAL", "620", ["Portuguese"]), ("GREECE", "300", ["Greek"]),
    ("INDONESIA", "360", ["Indonesian"]), ("THAILAND", "764", ["Thai"]),
    ("MALAYSIA", "458", ["Malaysian"]), ("PHILIPPINES", "608", ["Filipino", "Philippine"]),
    ("SINGAPORE", "702", ["Singaporean"]), ("BANGLADESH", "050", ["Bangladeshi"]),
    ("SRI LANKA", "144", ["Sri Lankan"]), ("NEPAL", "524", ["Nepali", "Nepalese"]),
    ("NEW ZEALAND", "554", []), ("QATAR", "634", ["Qatari"]),
    ("KUWAIT", "414", ["Kuwaiti"]), ("IRAQ", "368", ["Iraqi"]),
    ("JORDAN", "400", ["Jordanian"]), ("LEBANON", "422", ["Lebanese"]),
    ("YEMEN", "887", ["Yemeni"]), ("OMAN", "512", ["Omani"]),
    ("BAHRAIN", "048", ["Bahraini"]), ("BRAZIL", "076", ["Brazilian"]),
    ("MEXICO", "484", ["Mexican"]), ("ARGENTINA", "032", ["Argentine", "Argentinian"]),
    ("COLOMBIA", "170", ["Colombian"]), ("CHILE", "152", ["Chilean"]),
    ("PERU", "604", ["Peruvian"]), ("ECUADOR", "218", []), ("PARAGUAY", "600", []),
    ("URUGUAY", "858", []), ("CUBA", "192", ["Cuban"]),
    ("SOUTH AFRICA", "710", ["South African"]), ("NIGERIA", "566", ["Nigerian"]),
    ("EGYPT", "818", ["Egyptian"]), ("ETHIOPIA", "231", ["Ethiopian"]),
    ("KENYA", "404", ["Kenyan"]), ("GHANA", "288", ["Ghanaian"]),
    ("MOROCCO", "504", ["Moroccan"]), ("ALGERIA", "012", ["Algerian"]),
    ("ANGOLA", "024", ["Angolan"]), ("SUDAN", "729", ["Sudanese"]),
    ("CAMEROON", "120", []), ("SENEGAL", "686", []), ("MOZAMBIQUE", "508", []),
    ("ZAMBIA", "894", []), ("ZIMBABWE", "716", ["Zimbabwean"]), ("TUNISIA", "788", ["Tunisian"]),
    ("HUNGARY", "348", ["Hungarian"]), ("ROMANIA", "642", ["Romanian"]),
    ("KAZAKHSTAN", "398", ["Kazakh"]), ("UZBEKISTAN", "860", ["Uzbek"]),
    ("AZERBAIJAN", "031", ["Azerbaijani"]), ("GEORGIA", "268", ["Georgian"]),
    ("ARMENIA", "051", ["Armenian"]), ("BELARUS", "112", ["Belarusian"]),
    ("SERBIA", "688", ["Serbian"]), ("AFGHANISTAN", "004", ["Afghan"]),
    ("CAMBODIA", "116", ["Cambodian"]), ("SOUTH SUDAN", None, ["South Sudanese"]),
    ("NIGER", None, ["Nigerien"]), ("GUINEA", None, ["Guinean"]),
    ("SOMALIA", None, ["Somali"]), ("MALI", None, ["Malian"]), ("CHAD", None, []),
    ("HAITI", None, ["Haitian"]), ("BURKINA FASO", None, []),
    ("LUXEMBOURG", None, []), ("IRELAND", None, ["Irish"]), ("ICELAND", None, []),
]:
    _add(_cid, demonyms=_dem, comtrade=_code)


def _clean(text: str) -> str:
    """Uppercase, strip accents and punctuation, collapse whitespace."""
    text = unicodedata.normalize("NFKD", text).replace("ı", "i")
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^A-Za-z0-9]+", " ", text)
    return " ".join(text.upper().split())


_INDEX: dict[str, str] = {}
for _cid, _data in _TABLE.items():
    for _name in [_cid, *_data["names"], *_data["acronyms"]]:
        _INDEX[_clean(_name)] = _cid
_INDEX.update({"U S": "USA", "U S A": "USA", "U K": "UK", "AMERICA": "USA"})


def normalize(name: str | None) -> str | None:
    """Resolve any spelling to a canonical id. Unknown names come back cleaned."""
    if not name or not name.strip():
        return None
    cleaned = _clean(name)
    if cleaned.startswith("THE "):
        cleaned = cleaned[4:]
    return _INDEX.get(cleaned, cleaned) or None


def pair(a: str | None, b: str | None) -> frozenset:
    """Order-independent dictionary key for a country pair."""
    return frozenset((normalize(a), normalize(b)))


def query_name(name: str) -> str:
    cid = normalize(name)
    return _TABLE[cid]["query"] if cid in _TABLE else cid.title()


def comtrade_code(name: str | None) -> str | None:
    """Exact match only: an unknown country has no code."""
    return _TABLE.get(normalize(name) or "", {}).get("comtrade")


def un_names(name: str) -> list[str]:
    cid = normalize(name)
    return _TABLE[cid]["un"] if cid in _TABLE else [cid]


# ── Matching countries in free text ───────────────────────────────────────────

# Phrases that contain a country's name but refer to something else
_NOT_PRECEDED = {
    "AMERICA": ["Latin ", "South ", "North ", "Central "],
    "SUDAN": ["South "],
    "SUDANESE": ["South "],
    "GUINEA": ["Equatorial ", "New "],
    "CONGO": ["DR "],
}
_NOT_FOLLOWED = {"GUINEA": r"(?!-Bissau)", "INDIAN": r"(?!\s+Ocean)"}


def _term(term: str) -> str:
    before = "".join(f"(?<!{re.escape(p)})" for p in _NOT_PRECEDED.get(term.upper(), []))
    return before + re.escape(term) + _NOT_FOLLOWED.get(term.upper(), "")


def _acronym(term: str) -> str:
    # GDELT titles often space punctuation: "U . S ."
    if "." in term:
        return "".join(rf"{c}\s?\.\s?" for c in term if c != ".").rstrip(r"\s?")
    return re.escape(term)


def _compile(cid: str):
    data = _TABLE.get(cid)
    if not data:
        words = [cid.title()]
        return [re.compile(rf"\b{re.escape(words[0])}\b", re.I)]
    patterns = []
    words = sorted({*data["names"], *data["demonyms"]}, key=len, reverse=True)
    if words:
        patterns.append(re.compile(r"\b(?:" + "|".join(map(_term, words)) + r")\b", re.I))
    if data["acronyms"]:
        acronyms = sorted(data["acronyms"], key=len, reverse=True)
        patterns.append(re.compile(
            r"(?<![A-Za-z])(?:" + "|".join(map(_acronym, acronyms)) + r")(?![A-Za-z])"
        ))
    return patterns


_PATTERNS: dict[str, list] = {}


def mentions(text: str, name: str) -> bool:
    cid = normalize(name)
    if not text or not cid:
        return False
    if cid not in _PATTERNS:
        _PATTERNS[cid] = _compile(cid)
    return any(p.search(text) for p in _PATTERNS[cid])


def replace_mentions(text: str, name: str | None, token: str) -> str:
    """Replaces every reference to a country with `token`."""
    cid = normalize(name)
    if not cid:
        return text
    if cid not in _PATTERNS:
        _PATTERNS[cid] = _compile(cid)
    for pattern in _PATTERNS[cid]:
        text = pattern.sub(token, text)
    return text


def find_countries(text: str) -> set[str]:
    """Every known country referred to in the text."""
    return {cid for cid in _TABLE if mentions(text, cid)}


def known_ids() -> list[str]:
    return list(_TABLE)
