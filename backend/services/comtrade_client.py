import os
import sys
import asyncio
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