import os
import sys
import asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

import comtradeapicall

KNOWN_TRADE_VOLUMES = {
    frozenset(['france', 'germany']): {
        'trade_volume_usd': 180_000_000_000,
        'trade_balance_usd': -15_000_000_000,
        'leverage_holder': 'GERMANY',
        'critical_sectors': ['Machinery', 'Vehicles', 'Electronics', 'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
        'data_source': 'estimated'
    },
    frozenset(['usa', 'india']): {
        'trade_volume_usd': 190_000_000_000,
        'trade_balance_usd': 45_000_000_000,
        'leverage_holder': 'USA',
        'critical_sectors': ['Electronics', 'Pharmaceuticals', 'Machinery'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
        'data_source': 'estimated'
    },
    frozenset(['france', 'uk']): {
        'trade_volume_usd': 85_000_000_000,
        'trade_balance_usd': -8_000_000_000,
        'leverage_holder': 'BALANCED',
        'critical_sectors': ['Vehicles', 'Machinery', 'Pharmaceuticals'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
        'data_source': 'estimated'
    },
    frozenset(['germany', 'uk']): {
        'trade_volume_usd': 120_000_000_000,
        'trade_balance_usd': 20_000_000_000,
        'leverage_holder': 'GERMANY',
        'critical_sectors': ['Vehicles', 'Machinery', 'Electronics'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
        'data_source': 'estimated'
    },
    frozenset(['germany', 'france']): {
        'trade_volume_usd': 180_000_000_000,
        'trade_balance_usd': 15_000_000_000,
        'leverage_holder': 'GERMANY',
        'critical_sectors': ['Machinery', 'Vehicles', 'Electronics', 'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
        'data_source': 'estimated'
    },
    frozenset(['russia', 'china']): {
        'trade_volume_usd': 240_000_000_000,
        'trade_balance_usd': -60_000_000_000,
        'leverage_holder': 'CHINA',
        'critical_sectors': ['Fuels/Oil', 'Machinery', 
                             'Electronics', 'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'HIGH',
        'data_source': 'estimated'
    },
    frozenset(['china', 'russia']): {
        'trade_volume_usd': 240_000_000_000,
        'trade_balance_usd': 60_000_000_000,
        'leverage_holder': 'CHINA',
        'critical_sectors': ['Fuels/Oil', 'Machinery',
                             'Electronics', 'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'HIGH',
        'data_source': 'estimated'
    },
    frozenset(['usa', 'saudi arabia']): {
        'trade_volume_usd': 25_000_000_000,
        'trade_balance_usd': -12_000_000_000,
        'leverage_holder': 'SAUDI ARABIA',
        'critical_sectors': ['Fuels/Oil', 'Machinery',
                             'Electronics'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
        'data_source': 'estimated'
    },
    frozenset(['nigeria', 'south africa']): {
        'trade_volume_usd': 4_500_000_000,
        'trade_balance_usd': 2_000_000_000,
        'leverage_holder': 'NIGERIA',
        'critical_sectors': ['Fuels/Oil', 'Chemicals',
                             'Plastics'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
        'data_source': 'estimated'
    },
    frozenset(['iran', 'russia']): {
        'trade_volume_usd': 5_000_000_000,
        'trade_balance_usd': -1_000_000_000,
        'leverage_holder': 'RUSSIA',
        'critical_sectors': ['Fuels/Oil', 'Machinery',
                             'Electronics'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
        'data_source': 'estimated'
    },
    frozenset(['india', 'bangladesh']): {
        'trade_volume_usd': 14_000_000_000,
        'trade_balance_usd': 12_000_000_000,
        'leverage_holder': 'INDIA',
        'critical_sectors': ['Cotton', 'Machinery',
                             'Pharmaceuticals'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
        'data_source': 'estimated'
    },
    frozenset(['pakistan', 'afghanistan']): {
        'trade_volume_usd': 2_500_000_000,
        'trade_balance_usd': 1_500_000_000,
        'leverage_holder': 'PAKISTAN',
        'critical_sectors': ['Fuels/Oil', 'Cereals',
                             'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
        'data_source': 'estimated'
    },
}
API_KEY = os.getenv("COMTRADE_API_KEY", "")

# Country name → Comtrade numeric reporter code
COUNTRY_CODES = {
    # Major powers
    "INDIA":                         "699",
    "CHINA":                         "156",
    "UNITED STATES OF AMERICA":      "842",
    "USA":                           "842",
    "US":                            "842",
    "RUSSIA":                        "643",
    "RUSSIAN FEDERATION":            "643",
    "GERMANY":                       "276",
    "FRANCE":                        "251",
    "UNITED KINGDOM":                "826",
    "UK":                            "826",
    "BRITAIN":                       "826",
    "JAPAN":                         "392",
    "CANADA":                        "124",
    "AUSTRALIA":                     "036",
    "ITALY":                         "381",
    "SPAIN":                         "724",
    "NETHERLANDS":                   "528",
    "SWITZERLAND":                   "757",
    "SWEDEN":                        "752",
    "NORWAY":                        "578",
    "DENMARK":                       "208",
    "FINLAND":                       "246",
    "BELGIUM":                       "056",
    "AUSTRIA":                       "040",
    "POLAND":                        "616",
    "PORTUGAL":                      "620",
    "GREECE":                        "300",

    # Asia Pacific
    "SOUTH KOREA":                   "410",
    "NORTH KOREA":                   "408",
    "INDONESIA":                     "360",
    "THAILAND":                      "764",
    "VIETNAM":                       "704",
    "VIET NAM":                      "704",
    "MALAYSIA":                      "458",
    "PHILIPPINES":                   "608",
    "SINGAPORE":                     "702",
    "MYANMAR":                       "104",
    "BANGLADESH":                    "050",
    "PAKISTAN":                      "586",
    "SRI LANKA":                     "144",
    "NEPAL":                         "524",
    "NEW ZEALAND":                   "554",
    "TAIWAN":                        "490",

    # Middle East
    "SAUDI ARABIA":                  "682",
    "IRAN":                          "364",
    "ISLAMIC REPUBLIC OF IRAN":      "364",
    "ISRAEL":                        "376",
    "TURKEY":                        "792",
    "UAE":                           "784",
    "UNITED ARAB EMIRATES":          "784",
    "QATAR":                         "634",
    "KUWAIT":                        "414",
    "IRAQ":                          "368",
    "JORDAN":                        "400",
    "LEBANON":                       "422",
    "SYRIA":                         "760",
    "SYRIAN ARAB REPUBLIC":          "760",
    "YEMEN":                         "887",
    "OMAN":                          "512",
    "BAHRAIN":                       "048",

    # Americas
    "BRAZIL":                        "076",
    "MEXICO":                        "484",
    "ARGENTINA":                     "032",
    "COLOMBIA":                      "170",
    "CHILE":                         "152",
    "PERU":                          "604",
    "VENEZUELA":                     "862",
    "BOLIVARIAN REPUBLIC OF VENEZUELA": "862",
    "ECUADOR":                       "218",
    "BOLIVIA":                       "068",
    "PARAGUAY":                      "600",
    "URUGUAY":                       "858",
    "CUBA":                          "192",

    # Africa
    "SOUTH AFRICA":                  "710",
    "NIGERIA":                       "566",
    "EGYPT":                         "818",
    "ETHIOPIA":                      "231",
    "KENYA":                         "404",
    "GHANA":                         "288",
    "TANZANIA":                      "834",
    "UNITED REPUBLIC OF TANZANIA":   "834",
    "MOROCCO":                       "504",
    "ALGERIA":                       "012",
    "ANGOLA":                        "024",
    "SUDAN":                         "729",
    "LIBYA":                         "434",
    "CAMEROON":                      "120",
    "SENEGAL":                       "686",
    "MOZAMBIQUE":                    "508",
    "ZAMBIA":                        "894",
    "ZIMBABWE":                      "716",
    "TUNISIA":                       "788",

    # Eastern Europe / Central Asia
    "UKRAINE":                       "804",
    "POLAND":                        "616",
    "CZECH REPUBLIC":                "203",
    "HUNGARY":                       "348",
    "ROMANIA":                       "642",
    "KAZAKHSTAN":                    "398",
    "UZBEKISTAN":                    "860",
    "AZERBAIJAN":                    "031",
    "GEORGIA":                       "268",
    "ARMENIA":                       "051",
    "BELARUS":                       "112",
    "SERBIA":                        "688",

    # South/Southeast Asia additions
    "AFGHANISTAN":                   "004",
    "CAMBODIA":                      "116",
    "LAOS":                          "418",
}

HS_SECTIONS = {
    "27": "Fuels/Oil",
    "85": "Electronics",
    "84": "Machinery",
    "30": "Pharmaceuticals",
    "72": "Iron/Steel",
    "87": "Vehicles",
    "39": "Plastics",
    "71": "Gems/Jewellery",
    "29": "Organic chemicals",
    "28": "Chemicals",
    "76": "Aluminium",
    "74": "Copper",
    "90": "Optical/Medical instruments",
    "62": "Clothing (woven)",
    "61": "Clothing (knit)",
    "52": "Cotton",
    "26": "Metal ores",
    "10": "Cereals",
    "73": "Steel articles",
    "38": "Industrial chemicals",
}


def get_country_code(name: str) -> str | None:
    if not name:
        return None

    # Normalise input
    normalised = name.strip().upper()

    # Direct lookup first
    code = COUNTRY_CODES.get(normalised)
    if code:
        return code

    # Try common aliases
    ALIASES = {
        "US":                        "842",
        "AMERICA":                   "842",
        "UNITED STATES":             "842",
        "GREAT BRITAIN":             "826",
        "ENGLAND":                   "826",
        "BRITAIN":                   "826",
        "RUSSIAN FEDERATION":        "643",
        "REPUBLIC OF KOREA":         "410",
        "DEMOCRATIC PEOPLE'S REPUBLIC OF KOREA": "408",
        "ISLAMIC REPUBLIC OF IRAN":  "364",
        "SYRIAN ARAB REPUBLIC":      "760",
        "BOLIVARIAN REPUBLIC OF VENEZUELA": "862",
        "PLURINATIONAL STATE OF BOLIVIA": "068",
        "UNITED REPUBLIC OF TANZANIA": "834",
        "VIET NAM":                  "704",
        "LAO PEOPLE'S DEMOCRATIC REPUBLIC": "418",
        "CZECHIA":                   "203",
        "CZECH REPUBLIC":            "203",
        "UAE":                       "784",
        "IVORY COAST":               "384",
        "COTE D'IVOIRE":             "384",
        "NORTH MACEDONIA":           "807",
        "CABO VERDE":                "132",
        "ESWATINI":                  "748",
        "TIMOR-LESTE":               "626",
        "MYANMAR":                   "104",
        "BURMA":                     "104",
        "TAIWAN":                    "490",
    }

    code = ALIASES.get(normalised)
    if code:
        return code

    # Partial match as last resort
    for key, val in COUNTRY_CODES.items():
        if normalised in key or key in normalised:
            return val

    return None


def _fetch_bilateral_sync(reporter_code: str, partner_code: str, year: int) -> object:
    """
    Calls comtradeapicall.previewFinalData synchronously.
    Returns a pandas DataFrame.
    comtradeapicall is a synchronous library — we run it in
    a thread via asyncio.to_thread so it doesn't block the event loop.
    """
    df = comtradeapicall.previewFinalData(
        typeCode="C",
        freqCode="A",
        clCode="HS",
        period=str(year),
        reporterCode=reporter_code,
        cmdCode="TOTAL",
        flowCode="X,M",
        partnerCode=partner_code,
        partner2Code=None,
        customsCode=None,
        motCode=None,
        maxRecords=500,
        format_output="JSON",
        aggregateBy=None,
        breakdownMode="classic",
        countOnly=None,
        includeDesc=True,
        subscription_key=API_KEY
    )
    return df


def _fetch_bilateral_sync(reporter_code: str, partner_code: str, year: int):
    df = comtradeapicall.previewFinalData(
        typeCode="C",
        freqCode="A",
        clCode="HS",
        period=str(year),
        reporterCode=reporter_code,
        cmdCode="TOTAL",
        flowCode="X,M",
        partnerCode=partner_code,
        partner2Code=None,
        customsCode=None,
        motCode=None,
        maxRecords=500,
        format_output="JSON",
        aggregateBy=None,
        breakdownMode="classic",
        countOnly=None,
        includeDesc=True
    )
    return df


def _fetch_sector_sync(reporter_code: str, partner_code: str, year: int):
    df = comtradeapicall.previewFinalData(
        typeCode="C",
        freqCode="A",
        clCode="HS",
        period=str(year),
        reporterCode=reporter_code,
        cmdCode="AG2",
        flowCode="X,M",
        partnerCode=partner_code,
        partner2Code=None,
        customsCode=None,
        motCode=None,
        maxRecords=500,
        format_output="JSON",
        aggregateBy=None,
        breakdownMode="classic",
        countOnly=None,
        includeDesc=True
    )
    return df


def _fetch_total_exports_sync(reporter_code: str, year: int) -> float:
    df = comtradeapicall.previewFinalData(
        typeCode="C",
        freqCode="A",
        clCode="HS",
        period=str(year),
        reporterCode=reporter_code,
        cmdCode="TOTAL",
        flowCode="X",
        partnerCode="0",
        partner2Code=None,
        customsCode=None,
        motCode=None,
        maxRecords=500,
        format_output="JSON",
        aggregateBy=None,
        breakdownMode="classic",
        countOnly=None,
        includeDesc=True
    )
    if df is None or len(df) == 0:
        return 0.0
    return float(df["primaryValue"].sum())


# ── Async wrappers ─────────────────────────────────────────────────────────────
# comtradeapicall is synchronous. asyncio.to_thread runs it in a
# separate thread so it doesn't block the async event loop.

async def fetch_bilateral_trade(reporter_code: str, partner_code: str, year: int):
    return await asyncio.to_thread(_fetch_bilateral_sync, reporter_code, partner_code, year)

async def fetch_sector_breakdown(reporter_code: str, partner_code: str, year: int):
    return await asyncio.to_thread(_fetch_sector_sync, reporter_code, partner_code, year)

async def fetch_total_trade(reporter_code: str, year: int) -> float:
    return await asyncio.to_thread(_fetch_total_exports_sync, reporter_code, year)