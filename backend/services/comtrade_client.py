import os
import sys
import asyncio
import threading
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

import comtradeapicall

from services.countries import comtrade_code as get_country_code, pair

# Estimates used only when Comtrade returns nothing. The surplus country is
# named explicitly so the balance has the right sign for either input order.
# Surplus directions were checked against UN Comtrade 2024.
KNOWN_TRADE_VOLUMES = {
    pair('france', 'germany'): {
        'trade_volume_usd': 180_000_000_000,
        'surplus_usd': 15_000_000_000,
        'surplus_country': 'GERMANY',
        'leverage_holder': 'GERMANY',
        'critical_sectors': ['Machinery', 'Vehicles', 'Electronics', 'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
    },
    pair('usa', 'india'): {
        'trade_volume_usd': 190_000_000_000,
        'surplus_usd': 45_000_000_000,
        'surplus_country': 'INDIA',
        'leverage_holder': 'USA',
        'critical_sectors': ['Electronics', 'Pharmaceuticals', 'Machinery'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
    },
    pair('france', 'uk'): {
        'trade_volume_usd': 85_000_000_000,
        'surplus_usd': 8_000_000_000,
        'surplus_country': 'FRANCE',
        'leverage_holder': 'BALANCED',
        'critical_sectors': ['Vehicles', 'Machinery', 'Pharmaceuticals'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
    },
    pair('germany', 'uk'): {
        'trade_volume_usd': 120_000_000_000,
        'surplus_usd': 20_000_000_000,
        'surplus_country': 'GERMANY',
        'leverage_holder': 'GERMANY',
        'critical_sectors': ['Vehicles', 'Machinery', 'Electronics'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
    },
    pair('russia', 'china'): {
        'trade_volume_usd': 240_000_000_000,
        'surplus_usd': 15_000_000_000,
        'surplus_country': 'RUSSIA',
        'leverage_holder': 'CHINA',
        'critical_sectors': ['Fuels/Oil', 'Machinery', 'Electronics', 'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'HIGH',
    },
    pair('usa', 'saudi arabia'): {
        'trade_volume_usd': 25_000_000_000,
        'surplus_usd': 0,
        'surplus_country': 'USA',
        'leverage_holder': 'SAUDI ARABIA',
        'critical_sectors': ['Fuels/Oil', 'Machinery', 'Electronics'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
    },
    pair('nigeria', 'south africa'): {
        'trade_volume_usd': 4_500_000_000,
        'surplus_usd': 2_000_000_000,
        'surplus_country': 'NIGERIA',
        'leverage_holder': 'NIGERIA',
        'critical_sectors': ['Fuels/Oil', 'Chemicals', 'Plastics'],
        'data_year': 2024,
        'supply_chain_risk': 'LOW',
    },
    pair('iran', 'russia'): {
        'trade_volume_usd': 5_000_000_000,
        'surplus_usd': 1_000_000_000,
        'surplus_country': 'RUSSIA',
        'leverage_holder': 'RUSSIA',
        'critical_sectors': ['Fuels/Oil', 'Machinery', 'Electronics'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
    },
    pair('india', 'bangladesh'): {
        'trade_volume_usd': 14_000_000_000,
        'surplus_usd': 12_000_000_000,
        'surplus_country': 'INDIA',
        'leverage_holder': 'INDIA',
        'critical_sectors': ['Cotton', 'Machinery', 'Pharmaceuticals'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
    },
    pair('pakistan', 'afghanistan'): {
        'trade_volume_usd': 2_500_000_000,
        'surplus_usd': 1_500_000_000,
        'surplus_country': 'PAKISTAN',
        'leverage_holder': 'PAKISTAN',
        'critical_sectors': ['Fuels/Oil', 'Cereals', 'Chemicals'],
        'data_year': 2024,
        'supply_chain_risk': 'MEDIUM',
    },
}

# Sector name for every HS chapter (77 is reserved and unused)
HS_SECTIONS = {
    "01": "Live animals", "02": "Meat", "03": "Fish and seafood", "04": "Dairy and eggs",
    "05": "Animal products", "06": "Live plants and flowers", "07": "Vegetables",
    "08": "Fruit and nuts", "09": "Coffee, tea and spices", "10": "Cereals",
    "11": "Milling products", "12": "Oil seeds", "13": "Gums and resins",
    "14": "Vegetable materials", "15": "Fats and vegetable oils",
    "16": "Prepared meat and fish", "17": "Sugar", "18": "Cocoa", "19": "Prepared cereal foods",
    "20": "Prepared fruit and vegetables", "21": "Other food preparations", "22": "Beverages",
    "23": "Animal feed", "24": "Tobacco", "25": "Salt, stone and cement", "26": "Metal ores",
    "27": "Fuels/Oil", "28": "Chemicals", "29": "Organic chemicals", "30": "Pharmaceuticals",
    "31": "Fertilisers", "32": "Dyes and paints", "33": "Cosmetics and perfumes",
    "34": "Soaps and waxes", "35": "Glues and enzymes", "36": "Explosives",
    "37": "Photographic goods", "38": "Industrial chemicals", "39": "Plastics", "40": "Rubber",
    "41": "Hides and leather", "42": "Leather goods", "43": "Furskins", "44": "Wood",
    "45": "Cork", "46": "Basketware", "47": "Wood pulp", "48": "Paper", "49": "Printed matter",
    "50": "Silk", "51": "Wool", "52": "Cotton", "53": "Plant textile fibres",
    "54": "Synthetic filaments", "55": "Synthetic staple fibres", "56": "Felt and cordage",
    "57": "Carpets", "58": "Special fabrics", "59": "Coated textiles", "60": "Knitted fabrics",
    "61": "Clothing (knit)", "62": "Clothing (woven)", "63": "Other textile goods",
    "64": "Footwear", "65": "Headgear", "66": "Umbrellas and canes",
    "67": "Feathers and artificial flowers", "68": "Stone and plaster goods", "69": "Ceramics",
    "70": "Glass", "71": "Gems/Jewellery", "72": "Iron/Steel", "73": "Steel articles",
    "74": "Copper", "75": "Nickel", "76": "Aluminium", "78": "Lead", "79": "Zinc", "80": "Tin",
    "81": "Other base metals", "82": "Tools and cutlery", "83": "Metal hardware",
    "84": "Machinery", "85": "Electronics", "86": "Railway equipment", "87": "Vehicles",
    "88": "Aircraft and spacecraft", "89": "Ships", "90": "Optical/Medical instruments",
    "91": "Clocks and watches", "92": "Musical instruments", "93": "Arms and ammunition",
    "94": "Furniture and lighting", "95": "Toys and sports goods",
    "96": "Miscellaneous manufactures", "97": "Art and antiques",
    "99": "Unclassified commodities",
}


# The keyless preview API rejects concurrent calls, so send one at a time
_request_lock = threading.Lock()
ATTEMPTS = 3
RETRY_DELAY = 2.0


def _preview(**params):
    """previewFinalData returns None when a request fails; retry those."""
    for attempt in range(ATTEMPTS):
        with _request_lock:
            df = comtradeapicall.previewFinalData(**params)
        if df is not None:
            return df
        if attempt < ATTEMPTS - 1:
            time.sleep(RETRY_DELAY * (attempt + 1))
    return None


def _fetch_bilateral_sync(reporter_code: str, partner_code: str, year: int):
    df = _preview(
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
    df = _preview(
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
    df = _preview(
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