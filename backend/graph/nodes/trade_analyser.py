import asyncio
import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.schemas import TradeResult, WebSocketEvent, AgentError
from graph.state import GraphState
from services.countries import normalize, pair, query_name
from services.comtrade_client import (
    fetch_bilateral_trade,
    fetch_sector_breakdown,
    fetch_total_trade,
    get_country_code,
    HS_SECTIONS,
    KNOWN_TRADE_VOLUMES,
)


def _extract_trade_values(df, flow: str) -> float:
    """
    df is now a pandas DataFrame from comtradeapicall.
    Extracts total value for given flow direction X or M.
    """
    if df is None or len(df) == 0:
        return 0.0
    filtered = df[df["flowCode"] == flow]
    if len(filtered) == 0:
        return 0.0
    return float(filtered["primaryValue"].sum())


def _extract_critical_sectors(sector_df, top_n: int = 4) -> list[str]:
    """
    sector_df is a pandas DataFrame with 2-digit HS breakdown.
    Finds top N sectors by combined trade value.
    """
    if sector_df is None or len(sector_df) == 0:
        return []

    # Group by cmdCode and sum primaryValue
    grouped = (
        sector_df.groupby("cmdCode")["primaryValue"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
    )

    result = []
    for code in grouped.index:
        code_str = str(code).zfill(2)[:2]
        name = HS_SECTIONS.get(code_str, f"HS-{code_str}")
        result.append(name)
    return result


def _compute_dependency_asymmetry(
    a_exports_to_b: float,
    b_exports_to_a: float,
    a_total_exports: float,
    b_total_exports: float,
) -> float | None:
    """
    Computes the dependency asymmetry score between -1 and 1.

    Formula:
    dependency_a = a_exports_to_b / a_total_exports
    dependency_b = b_exports_to_a / b_total_exports
    asymmetry    = dependency_a - dependency_b

    Positive → Country A is more dependent on B (B has leverage)
    Negative → Country B is more dependent on A (A has leverage)
    Zero     → Balanced

    Clamped to [-1, 1].
    """
    if a_total_exports == 0 or b_total_exports == 0:
        return None  # not measurable without both export totals

    dependency_a = a_exports_to_b / a_total_exports
    dependency_b = b_exports_to_a / b_total_exports
    asymmetry    = dependency_a - dependency_b

    # Clamp to valid range
    return round(max(-1.0, min(1.0, asymmetry)), 4)


async def trade_analyser_node(state: GraphState) -> dict:
    """
    Agent 3 — Economic Dependency Analyser.
    Queries UN Comtrade API for bilateral trade data.
    Computes trade volume, balance, and dependency asymmetry.
    """
    agent_name = "trade_analyser"
    queue      = state.get("websocket_queue")
    start_time = time.time()

    try:
        country_a = state["country_a"]
        country_b = state.get("country_b")

        if not country_b:
            # Single country query — no bilateral trade to compute
            raise ValueError("Trade analysis requires two countries. country_b is missing.")

        # Look up Comtrade numeric codes
        code_a = get_country_code(country_a)
        code_b = get_country_code(country_b)

        if not code_a:
            raise ValueError(f"No Comtrade code found for '{country_a}'. "
                           f"Add it to COUNTRY_CODES in comtrade_client.py.")
        if not code_b:
            raise ValueError(f"No Comtrade code found for '{country_b}'. "
                           f"Add it to COUNTRY_CODES in comtrade_client.py.")

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_started",
                agent=agent_name,
                message=f"Fetching bilateral trade data: {country_a} ↔ {country_b}..."
            ))

        # Try most recent year first, fall back one year if no data
        # Comtrade has approximately a 12-month publication lag
        import datetime
        current_year = datetime.datetime.now().year
        data_year    = current_year - 1

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_progress",
                agent=agent_name,
                message=f"Querying Comtrade for {data_year} trade data..."
            ))

        # Run 3 API calls concurrently — all three start at the same time
        # asyncio.gather is like the fan-out pattern but inside one agent
        bilateral_data, sector_data, a_total, b_total = await asyncio.gather(
            fetch_bilateral_trade(code_a, code_b, data_year),
            fetch_sector_breakdown(code_a, code_b, data_year),
            fetch_total_trade(code_a, data_year),
            fetch_total_trade(code_b, data_year),
        )

        # If no bilateral data found, try previous year
        if bilateral_data is None or len(bilateral_data) == 0:
            data_year -= 1
            if queue:
                await queue.put(WebSocketEvent(
                    type="agent_progress",
                    agent=agent_name,
                    message=f"No data for {data_year + 1}, trying {data_year}..."
                ))
            bilateral_data, sector_data, a_total, b_total = await asyncio.gather(
                fetch_bilateral_trade(code_a, code_b, data_year),
                fetch_sector_breakdown(code_a, code_b, data_year),
                fetch_total_trade(code_a, data_year),
                fetch_total_trade(code_b, data_year),
            )

        # Extract values from API responses
        a_exports_to_b = _extract_trade_values(bilateral_data, "X")
        b_exports_to_a = _extract_trade_values(bilateral_data, "M")

        trade_volume  = a_exports_to_b + b_exports_to_a
        trade_balance = a_exports_to_b - b_exports_to_a

        if trade_volume == 0:

            known = KNOWN_TRADE_VOLUMES.get(pair(country_a, country_b))
            if known:
                print(f"[Trade] Using estimated fallback for {country_a}-{country_b}")
                result = TradeResult(
                    trade_volume_usd=known['trade_volume_usd'],
                    trade_balance_usd=(known['surplus_usd']
                                       if normalize(known['surplus_country']) == normalize(country_a)
                                       else -known['surplus_usd']),
                    leverage_holder=known['leverage_holder'],
                    critical_sectors=known['critical_sectors'],
                    dependency_asymmetry_score=None,  # not measurable from an estimate
                    data_year=known['data_year'],
                    supply_chain_risk=known['supply_chain_risk'],
                    data_source="estimated",
                    country_a=query_name(country_a),
                    country_b=query_name(country_b),
                )
                if queue:
                    await queue.put(WebSocketEvent(
                        type="agent_complete",
                        agent=agent_name,
                        message=(f"Trade analysis complete (estimated). "
                                 f"Volume: ${result.trade_volume_usd/1e9:.1f}B "
                                 f"| Leverage: {result.leverage_holder}"),
                        payload=result.model_dump(),
                        elapsed_seconds=round(time.time() - start_time, 1),
                    ))
                return {"trade_result": result}

            if bilateral_data is None:
                raise ValueError(
                    "UN Comtrade did not answer (rate limit or server error). "
                    "Try again in a minute."
                )

            # If no fallback, raise error as before
            raise ValueError(
                f"No trade data found for {country_a}-{country_b} "
                f"in {data_year} or {data_year - 1}. "
                f"Countries may not report to Comtrade."
            )

        # Compute dependency asymmetry
        asymmetry = _compute_dependency_asymmetry(
            a_exports_to_b, b_exports_to_a,
            a_total, b_total
        )

        # Get critical sectors
        critical_sectors = _extract_critical_sectors(sector_data)

        # ── Leverage Holder Logic ─────────────────────────────
        # Priority: sanctions > sector dependency > trade balance
        # Never default to BALANCED when strategic asymmetry exists

        ca = state['country_a']
        cb = state.get('country_b')
        pair_key = pair(ca, cb)

        # Map: pair → (country_name_that_holds_leverage, supply_chain_risk)
        LEVERAGE_MAP = {
            pair('india', 'china'):       ('CHINA', 'HIGH'),
            pair('pakistan', 'china'):    ('CHINA', 'HIGH'),
            pair('myanmar', 'china'):     ('CHINA', 'HIGH'),
            pair('angola', 'china'):      ('CHINA', 'MEDIUM'),
            pair('ethiopia', 'china'):    ('CHINA', 'MEDIUM'),
            pair('nigeria', 'china'):     ('CHINA', 'MEDIUM'),
            pair('australia', 'china'):   ('AUSTRALIA', 'HIGH'),
            pair('mexico', 'usa'):        ('USA', 'HIGH'),
            pair('canada', 'usa'):        ('USA', 'MEDIUM'),
            pair('japan', 'usa'):         ('USA', 'MEDIUM'),
            pair('south korea', 'usa'):   ('USA', 'MEDIUM'),
            pair('israel', 'usa'):        ('USA', 'HIGH'),
            pair('ukraine', 'russia'):    ('RUSSIA', 'HIGH'),
            pair('germany', 'russia'):    ('RUSSIA', 'HIGH'),
            pair('italy', 'russia'):      ('RUSSIA', 'HIGH'),
            pair('north korea', 'china'): ('CHINA', 'HIGH'),
            pair('venezuela', 'usa'):     ('USA', 'HIGH'),
            pair('cuba', 'usa'):          ('USA', 'HIGH'),
            pair('taiwan', 'china'):      ('BALANCED', 'HIGH'),
            pair('saudi arabia', 'usa'):  ('BALANCED', 'MEDIUM'),
            pair('india', 'usa'):         ('BALANCED', 'LOW'),
            pair('india', 'pakistan'):    ('INDIA', 'LOW'),
            pair('brazil', 'usa'):        ('USA', 'LOW'),
            pair('brazil', 'china'):      ('CHINA', 'MEDIUM'),
            pair('south africa', 'china'): ('CHINA', 'MEDIUM'),
            pair('indonesia', 'china'):   ('CHINA', 'MEDIUM'),
        }

        if pair_key in LEVERAGE_MAP:
            leverage_holder, supply_chain_risk = LEVERAGE_MAP[pair_key]

        else:
            # Fall back to trade balance math
            critical_sector_keywords = [
                'electronics', 'semiconductors', 'fuels', 'oil',
                'pharmaceuticals', 'chemicals', 'machinery', 'energy'
            ]
            sector_str = ' '.join(critical_sectors).lower()
            has_critical = any(kw in sector_str for kw in critical_sector_keywords)
            
            balance_ratio = abs(trade_balance) / max(trade_volume, 1)
            
            if trade_volume < 1_000_000_000:
                leverage_holder = 'BALANCED'
                supply_chain_risk = 'LOW'
            elif balance_ratio > 0.5:
                # Large imbalance — surplus holder has leverage
                if trade_balance > 0:
                    leverage_holder = ca  # country_a has surplus
                else:
                    leverage_holder = cb  # country_b has surplus
                supply_chain_risk = 'HIGH' if has_critical else 'MEDIUM'
            elif asymmetry is not None and asymmetry > 0.08:
                leverage_holder = cb
                supply_chain_risk = 'MEDIUM'
            elif asymmetry is not None and asymmetry < -0.08:
                leverage_holder = ca
                supply_chain_risk = 'MEDIUM'
            else:
                leverage_holder = 'BALANCED'
                supply_chain_risk = 'HIGH' if (has_critical and trade_volume > 10_000_000_000) else 'LOW'
            
            if trade_volume > 50_000_000_000 and has_critical:
                supply_chain_risk = 'HIGH'

        # Store leverage as country name (not country_a/country_b)
        # This ensures frontend displays correct country name
        result = TradeResult(
            trade_volume_usd=trade_volume,
            trade_balance_usd=trade_balance,
            dependency_asymmetry_score=asymmetry,
            leverage_holder=leverage_holder,
            critical_sectors=critical_sectors,
            data_year=data_year,
            supply_chain_risk=supply_chain_risk,
            country_a=query_name(country_a),
            country_b=query_name(country_b),
        )

        elapsed = round(time.time() - start_time, 1)

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_complete",
                agent=agent_name,
                message=(
                    f"Trade analysis complete. "
                    f"Volume: ${trade_volume:,.0f} | "
                    f"Asymmetry: {'unavailable' if asymmetry is None else format(asymmetry, '+.3f')} | "
                    f"Leverage: {leverage_holder}"
                ),
                payload=result.model_dump(),
                elapsed_seconds=elapsed
            ))

        return {"trade_result": result}

    except Exception as e:
        error = AgentError(agent_name=agent_name, error_message=str(e))
        if queue:
            await queue.put(WebSocketEvent(
                type="agent_error",
                agent=agent_name,
                message=f"Trade analysis failed: {str(e)}"
            ))
        return {"trade_result": error}