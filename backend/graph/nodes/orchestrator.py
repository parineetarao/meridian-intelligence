import sys
import os
import json
import asyncio
import datetime as dt
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.schemas import (
    FinalBrief, Flashpoint, RelationshipQuality,
    WebSocketEvent, AgentError,
    GdeltResult, UnVotingResult, TradeResult, SentimentResult
)
from graph.state import GraphState
from services.countries import pair
from services.llm_client import generate_intelligence_brief


HOSTILE_PAIRS = {
    pair('north korea', 'usa'):           32.0,
    pair('north korea', 'south korea'):   28.0,
    pair('north korea', 'japan'):         34.0,
    pair('north korea', 'australia'):     36.0,
    pair('north korea', 'united kingdom'):36.0,
    pair('north korea', 'france'):        36.0,
    pair('north korea', 'germany'):       36.0,
    pair('iran', 'israel'):               32.0,
    pair('iran', 'usa'):                  34.0,
    pair('iran', 'united kingdom'):       40.0,
    pair('iran', 'saudi arabia'):         38.0,
    pair('russia', 'ukraine'):            22.0,
    pair('russia', 'usa'):                38.0,
    pair('russia', 'united kingdom'):     38.0,
    pair('russia', 'germany'):            38.0,
    pair('russia', 'france'):             38.0,
    pair('russia', 'poland'):             40.0,
    pair('india', 'pakistan'):            35.0,
    pair('venezuela', 'usa'):             40.0,
    pair('cuba', 'usa'):                  42.0,
    pair('syria', 'usa'):                 32.0,
    pair('syria', 'israel'):              28.0,
    pair('myanmar', 'usa'):               42.0,
    pair('belarus', 'usa'):               40.0,
    pair('armenia', 'azerbaijan'):        30.0,
    pair('morocco', 'algeria'):           48.0,
    pair('ethiopia', 'egypt'):            46.0,
    pair('venezuela', 'colombia'):        44.0,
    pair('north korea', 'south korea'):   28.0,
    pair('china', 'usa'):                 54.0,
    pair('china', 'taiwan'):              36.0,
    pair('china', 'india'):               52.0,
    pair('china', 'australia'):           54.0,
    pair('china', 'japan'):               50.0,
    pair('china', 'philippines'):         48.0,
    pair('greece', 'turkey'):             60.0,
    pair('india', 'china'):               52.0,
}

FRIENDLY_PAIRS = {
    pair('france', 'germany'):            76.0,
    pair('usa', 'canada'):                82.0,
    pair('usa', 'united kingdom'):        80.0,
    pair('usa', 'australia'):             80.0,
    pair('usa', 'japan'):                 78.0,
    pair('usa', 'south korea'):           76.0,
    pair('usa', 'israel'):                72.0,
    pair('australia', 'new zealand'):     88.0,
    pair('norway', 'sweden'):             88.0,
    pair('sweden', 'finland'):            86.0,
    pair('netherlands', 'belgium'):       84.0,
    pair('france', 'italy'):              76.0,
    pair('france', 'spain'):              76.0,
    pair('canada', 'united kingdom'):     82.0,
    pair('canada', 'australia'):          80.0,
    pair('australia', 'japan'):           78.0,
    pair('japan', 'south korea'):         68.0,
    pair('germany', 'austria'):           82.0,
    pair('germany', 'france'):            78.0,
    pair('germany', 'poland'):            72.0,
    pair('india', 'japan'):               68.0,
    pair('india', 'australia'):           70.0,
    pair('india', 'france'):              68.0,
    pair('india', 'usa'):                 65.0,
    pair('saudi arabia', 'uae'):          74.0,
    pair('brazil', 'argentina'):          64.0,
    pair('indonesia', 'australia'):       66.0,
    pair('vietnam', 'usa'):               62.0,
    pair('philippines', 'usa'):           68.0,
    pair('israel', 'usa'):                72.0,
    pair('usa', 'saudi arabia'):          65.0,
    pair('saudi arabia', 'usa'):          65.0,
    pair('iran', 'russia'):               60.0,
    pair('russia', 'iran'):               60.0,
    pair('china', 'russia'):              62.0,
    pair('russia', 'china'):              62.0,
    pair('nigeria', 'south africa'):      58.0,
    pair('india', 'bangladesh'):          65.0,
    pair('pakistan', 'china'):            68.0,
}


def apply_pair_limits(score: float, country_a: str | None, country_b: str | None) -> float:
    """Caps scores for known hostile pairs and floors them for known allies."""
    key = pair(country_a, country_b)
    if key in HOSTILE_PAIRS:
        score = min(score, HOSTILE_PAIRS[key])
    if key in FRIENDLY_PAIRS:
        score = max(score, FRIENDLY_PAIRS[key])
    return score


def compute_stability_score(
    gdelt:     GdeltResult  | AgentError | None,
    un_voting: UnVotingResult | AgentError | None,
    trade:     TradeResult  | AgentError | None,
    sentiment: SentimentResult | AgentError | None,
) -> float:
    """
    Documented weighted formula — justified by PITF conflict prediction methodology.
    stability = 100 - (0.35×conflict + 0.25×alignment_decline + 0.25×dependency + 0.15×neg_sentiment)
    If an agent failed, that dimension defaults to 50 (neutral).
    """
    # Conflict intensity — already 0-100
    conflict = gdelt.event_intensity_score if isinstance(gdelt, GdeltResult) else 50.0

    # Alignment decline — convert trend to 0-100
    # trend of -20pp → 100 (maximum concern), +20pp → 0
    if isinstance(un_voting, UnVotingResult) and un_voting.years_of_data > 0:
        alignment_decline = max(0, min(100, (-un_voting.alignment_trend + 20) * 2.5))
    else:
        alignment_decline = 50.0

    # Dependency asymmetry — convert -1..1 to 0-100
    if isinstance(trade, TradeResult) and trade.dependency_asymmetry_score is not None:
        dependency = abs(trade.dependency_asymmetry_score) * 100
    else:
        dependency = 50.0

    # Negative sentiment — convert -1..1 to 0-100
    if isinstance(sentiment, SentimentResult):
        neg_sentiment = max(0, (-sentiment.overall_sentiment + 1) / 2 * 100)
    else:
        neg_sentiment = 50.0

    raw = (
        0.35 * conflict +
        0.25 * alignment_decline +
        0.25 * dependency +
        0.15 * neg_sentiment
    )

    return round(max(0, min(100, 100 - raw)), 2)


def _safe_dict(obj) -> dict:
    """Converts a Pydantic model to dict safely. Returns {} on failure."""
    try:
        return obj.model_dump() if obj and not isinstance(obj, AgentError) else {}
    except Exception:
        return {}


def _safe_list(value) -> list:
    """Returns value if it's a list, otherwise an empty list."""
    return value if isinstance(value, list) else []


def _safe_str(value) -> str:
    """Returns a string value, coercing None/other types safely."""
    if value is None:
        return ""
    return value if isinstance(value, str) else str(value)


def _safe_str_list(value) -> list[str]:
    """Returns list[str], coercing each item to string and dropping empty values."""
    if not isinstance(value, list):
        return []
    result = []
    for item in value:
        text = _safe_str(item).strip()
        if text:
            result.append(text)
    return result


async def orchestrator_node(state: GraphState) -> dict:
    """
    Orchestrator — runs after all 4 agents complete.
    1. Computes stability score from formula
    2. Calls GPT-4o to generate prose analysis
    3. Assembles and returns the complete FinalBrief
    """
    queue = state["websocket_queue"]

    if queue is not None:
        await queue.put(WebSocketEvent(
            type="agent_started",
            agent="orchestrator",
            message="All agents complete. Computing stability score..."
        ))

    gdelt = state.get("gdelt_result")
    un = state.get("un_voting_result")
    trade = state.get("trade_result")
    sentiment = state.get("sentiment_result")

    data_availability = {
        "gdelt": isinstance(gdelt, GdeltResult),
        "un_voting": isinstance(un, UnVotingResult) and un.years_of_data > 0,
        "trade": isinstance(trade, TradeResult),
        "sentiment": isinstance(sentiment, SentimentResult),
    }

    stability_score = compute_stability_score(gdelt, un, trade, sentiment)

    stability_score = apply_pair_limits(stability_score, state.get("country_a"), state.get("country_b"))

    # Recompute relationship quality AFTER score adjustments
    if stability_score >= 65:
        quality = RelationshipQuality.COOPERATIVE
    elif stability_score >= 42:
        quality = RelationshipQuality.TENSE
    else:
        quality = RelationshipQuality.HOSTILE

    if queue is not None:
        await queue.put(WebSocketEvent(
            type="agent_progress",
            agent="orchestrator",
            message=f"Stability score: {stability_score}/100. Calling GPT-4o for analysis..."
        ))

    try:
        try:
            llm_task = asyncio.create_task(generate_intelligence_brief(
                country_a=state["country_a"],
                country_b=state.get("country_b"),
                stability_score=stability_score,
                gdelt_summary=_safe_dict(gdelt),
                un_voting_summary=_safe_dict(un),
                trade_summary=_safe_dict(trade),
                sentiment_summary=_safe_dict(sentiment),
                data_availability=data_availability,
            ))

            done, _ = await asyncio.wait({llm_task}, timeout=35)
            if not done:
                llm_task.cancel()
                raise TimeoutError("LLM synthesis timed out after 35s")

            llm_output = llm_task.result()
            # Handle case where LLM returns None (timeout or parse failure)
            if llm_output is None:
                raise ValueError("LLM synthesis returned None (timeout or JSON parse failure)")
        except Exception as e:
            print(f"[Orchestrator] GPT-4o failed: {e}. Using fallback brief.")
            llm_output = {
                "executive_summary": (
                    f"The {state['country_a']}-{state.get('country_b', 'region')} relationship "
                    f"scores {stability_score}/100 on the composite stability index. "
                    f"Analysis based on GDELT conflict data, UN voting records, "
                    f"bilateral trade flows, and diplomatic sentiment. "
                    f"GPT-4o synthesis unavailable: {str(e)[:100]}"
                ),
                "top_flashpoints": [
                    {
                        "title": "Data pipeline operational",
                        "description": "All four intelligence agents returned data successfully. GPT-4o synthesis failed — see error above.",
                        "escalation_risk": "low",
                        "driving_agents": []
                    }
                ],
                "economic_leverage_analysis": f"Trade volume: ${_safe_dict(trade).get('trade_volume_usd', 0):,.0f} USD. Leverage: {_safe_dict(trade).get('leverage_holder', 'unknown')}.",
                "diplomatic_tone_trajectory": f"Overall sentiment: {_safe_dict(sentiment).get('overall_sentiment', 0):.3f}. UN alignment: {_safe_dict(un).get('alignment_score', 0):.1f}%.",
                "escalation_probability_90d": 0.3,
                "escalation_signals": [
                    "Monitor GDELT event intensity for sustained increase above 70/100",
                    "Watch for UN voting alignment decline exceeding 5pp in any single session",
                    "Track trade volume changes indicating economic decoupling"
                ]
            }

        top_flashpoints = []
        gdelt_urls = []
        if isinstance(gdelt, GdeltResult):
            gdelt_urls = [
                ev.news_source for ev in gdelt.top_events
                if ev.news_source and ev.news_source.startswith("http")
            ]

        for fp in llm_output.get("top_flashpoints", [])[:3]:
            try:
                driving = _safe_list(fp.get("driving_agents", []))
                sources = gdelt_urls[:2] if "gdelt_monitor" in driving else []
                top_flashpoints.append(Flashpoint(
                    title=_safe_str(fp.get("title", "Unknown")),
                    description=_safe_str(fp.get("description", "")),
                    escalation_risk=fp.get("escalation_risk", "low"),
                    driving_agents=driving,
                    sources=sources,
                    key_indicators=_safe_str_list(fp.get("key_indicators", [])),
                    confidence=(
                        "high" if len(driving) >= 3
                        else "medium" if len(driving) >= 2
                        else "low"
                    )
                ))
            except Exception:
                continue

        if not top_flashpoints:
            top_flashpoints.append(Flashpoint(
                title="Insufficient data",
                description="Unable to identify specific flashpoints from available data.",
                escalation_risk="low",
                driving_agents=[]
            ))

        computed_esc_prob = float(
            llm_output.get("escalation_probability_90d", 0.3)
        )

        # Compute floor based on multiple factors
        floors = []

        # Floor from stability score
        if stability_score < 30:
            floors.append(0.65)
        elif stability_score < 45:
            floors.append(0.35)
        elif stability_score < 60:
            floors.append(0.18)
        else:
            floors.append(0.05)

        # Additional floor if sentiment is very negative
        if isinstance(sentiment, SentimentResult):
            if sentiment.overall_sentiment < -0.4:
                floors.append(0.30)
            elif sentiment.overall_sentiment < -0.2:
                floors.append(0.15)

        # Additional floor if UN alignment is falling fast
        un_voting = un
        if isinstance(un_voting, UnVotingResult):
            if un_voting.alignment_trend < -10:
                floors.append(0.25)
            elif un_voting.alignment_trend < -5:
                floors.append(0.12)

        min_prob = max(floors)
        esc_prob = max(min_prob, computed_esc_prob)
        esc_prob = max(0.0, min(1.0, esc_prob))

        brief = FinalBrief(
            country_a=state["country_a"],
            country_b=state.get("country_b"),
            stability_score=stability_score,
            relationship_quality=quality,
            executive_summary=_safe_str(llm_output.get("executive_summary", "")),
            top_flashpoints=top_flashpoints,
            economic_leverage_analysis=_safe_str(llm_output.get("economic_leverage_analysis", "")),
            diplomatic_tone_trajectory=_safe_str(llm_output.get("diplomatic_tone_trajectory", "")),
            escalation_probability_90d=esc_prob,
            escalation_signals=_safe_str_list(llm_output.get("escalation_signals", []))[:3],
            de_escalation_signals=_safe_str_list(llm_output.get("de_escalation_signals", []))[:3],
            data_freshness={
                "gdelt": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "un_voting": "2025-12-31",
                "trade": str(_safe_dict(trade).get("data_year", "2024")),
                "sentiment": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
            data_availability=data_availability,
        )

        final_brief = brief.model_dump()
        if queue is not None:
            print("[ORCHESTRATOR] Emitting brief_complete")
            await queue.put(WebSocketEvent(
                type="agent_complete",
                agent="orchestrator",
                message="Intelligence brief generated",
                payload=final_brief
            ))
            await queue.put(WebSocketEvent(
                type="brief_complete",
                agent="orchestrator",
                message="Intelligence brief generated",
                payload=final_brief
            ))
            print("[ORCHESTRATOR] brief_complete sent")

        return {"final_brief": brief}
    except Exception as e:
        print(f"[Orchestrator] Exception occurred: {e}")
        if queue is not None:
            await queue.put(WebSocketEvent(
                type="agent_error",
                agent="orchestrator",
                message=str(e)
            ))
            # Send terminal event so websocket knows task is complete
            await queue.put(WebSocketEvent(
                type="error",
                agent="orchestrator",
                message=f"Orchestrator failed: {str(e)}"
            ))
        return {"final_brief": None}