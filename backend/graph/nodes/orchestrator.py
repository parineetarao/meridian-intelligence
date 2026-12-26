import sys
import os
import asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.schemas import (
    FinalBrief, RelationshipQuality,
    WebSocketEvent, AgentError,
    GdeltResult, UnVotingResult, TradeResult, SentimentResult
)
from graph.state import GraphState
from graph.citations import apply_citations, evidence_lines
from graph.flashpoints import build_flashpoints, headlines
from graph.narrative import build_facts, classify, data_status, template_brief
from graph.validator import repair, validate
from services.countries import pair
from services.llm_client import KNOWN_CONTEXTS, generate_intelligence_brief


HOSTILE_PAIRS = {
    pair('north korea', 'usa'):           32.0,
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
    pair('china', 'australia'):           54.0,
    pair('china', 'japan'):               50.0,
    pair('china', 'philippines'):         48.0,
    pair('greece', 'turkey'):             60.0,
    pair('india', 'china'):               52.0,
}

FRIENDLY_PAIRS = {
    pair('usa', 'canada'):                82.0,
    pair('usa', 'united kingdom'):        80.0,
    pair('usa', 'australia'):             80.0,
    pair('usa', 'japan'):                 78.0,
    pair('usa', 'south korea'):           76.0,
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
    pair('saudi arabia', 'usa'):          65.0,
    pair('russia', 'iran'):               60.0,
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


MIN_DIMENSIONS = 2
WEIGHTS = {"gdelt": 0.35, "un_voting": 0.25, "trade": 0.25, "sentiment": 0.15}


def score_components(gdelt, un_voting, trade, sentiment) -> dict[str, float]:
    """Concern level (0-100) for each dimension that has real data."""
    parts = {}
    if isinstance(gdelt, GdeltResult) and gdelt.event_intensity_score is not None:
        parts["gdelt"] = gdelt.event_intensity_score
    if isinstance(un_voting, UnVotingResult) and un_voting.alignment_trend is not None:
        # trend of -20pp -> 100 (maximum concern), +20pp -> 0
        parts["un_voting"] = max(0, min(100, (-un_voting.alignment_trend + 20) * 2.5))
    if isinstance(trade, TradeResult) and trade.dependency_asymmetry_score is not None:
        parts["trade"] = abs(trade.dependency_asymmetry_score) * 100
    if isinstance(sentiment, SentimentResult):
        parts["sentiment"] = max(0, (-sentiment.overall_sentiment + 1) / 2 * 100)
    return parts


def compute_stability_score(
    gdelt:     GdeltResult  | AgentError | None,
    un_voting: UnVotingResult | AgentError | None,
    trade:     TradeResult  | AgentError | None,
    sentiment: SentimentResult | AgentError | None,
) -> float | None:
    """
    stability = 100 - (0.35 conflict + 0.25 alignment_decline
                       + 0.25 dependency + 0.15 neg_sentiment)
    A dimension without data is left out and the other weights are
    renormalised. Returns None with fewer than two real dimensions.
    """
    parts = score_components(gdelt, un_voting, trade, sentiment)
    if len(parts) < MIN_DIMENSIONS:
        return None
    raw = sum(WEIGHTS[k] * v for k, v in parts.items()) / sum(WEIGHTS[k] for k in parts)
    return round(max(0, min(100, 100 - raw)), 2)


def _safe_str(value) -> str:
    """Returns a string value, coercing None/other types safely."""
    if value is None:
        return ""
    return value if isinstance(value, str) else str(value)


def _safe_str_list(value) -> list[str]:
    """Returns list[str], coercing each item to string and dropping empty values."""
    if not isinstance(value, list):
        return []
    return [text for text in (_safe_str(item).strip() for item in value) if text]


def _escalation_probability(raw, score, sentiment, un) -> float | None:
    """The LLM estimate, held above floors derived from the data."""
    if raw is None or score is None:
        return None
    try:
        estimate = float(raw)
    except (TypeError, ValueError):
        return None

    floors = [0.65 if score < 30 else 0.35 if score < 45 else 0.18 if score < 60 else 0.05]
    if isinstance(sentiment, SentimentResult):
        if sentiment.overall_sentiment < -0.4:
            floors.append(0.30)
        elif sentiment.overall_sentiment < -0.2:
            floors.append(0.15)
    if isinstance(un, UnVotingResult) and un.alignment_trend is not None:
        if un.alignment_trend < -10:
            floors.append(0.25)
        elif un.alignment_trend < -5:
            floors.append(0.12)

    return max(0.0, min(1.0, max(estimate, *floors)))


def _evidence(context: str, gdelt, un, trade) -> str:
    """All the text a narrative may take names and events from."""
    parts = [context] + [title for title, _ in headlines(gdelt)]
    if isinstance(un, UnVotingResult):
        parts += un.notable_divergences
    if isinstance(trade, TradeResult):
        parts += trade.critical_sectors
    return " \n".join(parts)


def _finish_summary(draft: dict, facts: dict) -> None:
    """Adds the statements that must come from the data, not the model."""
    summary = str(draft.get("executive_summary") or "")
    triggers = [str(t).rstrip(".") for t in draft.get("escalation_signals") or []][:2]
    if triggers:
        summary += f" Triggers to watch: {'; '.join(triggers)}."
    if facts.get("sentiment_low"):
        summary += (f" Media sentiment is low confidence: only {facts['sentiment_articles']} "
                    f"relevant articles were found.")
    draft["executive_summary"] = summary.strip()


def _freshness(status, gdelt, un, trade, sentiment) -> dict[str, str]:
    values = {
        "gdelt": getattr(gdelt, "query_timestamp", None),
        "un_voting": getattr(un, "data_through", None),
        "trade": getattr(trade, "data_year", None),
        "sentiment": getattr(sentiment, "query_timestamp", None),
    }
    return {k: str(v) if status[k] != "unavailable" and v else "unavailable"
            for k, v in values.items()}


async def checked_narrative(facts: dict, synthesise=None) -> tuple[dict, dict]:
    """
    Gets the narrative and makes sure it agrees with the data: one LLM rewrite
    if the first draft fails, then deterministic correction. The fallback brief
    goes through the same check.
    """
    draft = await synthesise() if synthesise else None
    source = "llm" if draft is not None else "fallback"
    if draft is None:
        draft = template_brief(facts)

    violations = validate(draft, facts)
    found, regenerated = violations, False
    if violations and source == "llm":
        print(f"[Validator] {len(violations)} violation(s), regenerating")
        second = await synthesise(violations[:12])
        if second is not None and len(validate(second, facts)) < len(violations):
            draft, regenerated = second, True
            violations = validate(draft, facts)
    if violations:
        for item in violations:
            print(f"[Validator] Correcting {item}")
        draft = repair(draft, facts)

    return draft, {
        "source": source,
        "regenerated": regenerated,
        "violations_found": found,
        "corrected": violations,
    }


async def orchestrator_node(state: GraphState) -> dict:
    """
    Orchestrator — runs after all 4 agents complete.
    1. Computes stability score from formula
    2. Asks the LLM for prose analysis
    3. Assembles and returns the complete FinalBrief
    """
    queue = state["websocket_queue"]

    async def emit(**event):
        if queue is not None:
            await queue.put(WebSocketEvent(agent="orchestrator", **event))

    await emit(type="agent_started", message="All agents complete. Computing stability score...")

    gdelt = state.get("gdelt_result")
    un = state.get("un_voting_result")
    trade = state.get("trade_result")
    sentiment = state.get("sentiment_result")
    country_a, country_b = state["country_a"], state.get("country_b")

    try:
        status = data_status(gdelt, un, trade, sentiment)
        computed = compute_stability_score(gdelt, un, trade, sentiment)
        score = None if computed is None else apply_pair_limits(computed, country_a, country_b)
        model_score = None if score == computed else computed
        quality = classify(score)
        facts = build_facts(country_a, country_b, score, gdelt, un, trade, sentiment)
        context = KNOWN_CONTEXTS.get(pair(country_a, country_b), "")
        lines = evidence_lines(context, gdelt, un)
        facts["evidence"] = _evidence(context, gdelt, un, trade)
        uncited = []
        scored = score_components(gdelt, un, trade, sentiment)
        facts["unscored"] = [k for k in WEIGHTS if k not in scored]

        shown = "INSUFFICIENT DATA" if score is None else f"{score}/100"
        if model_score is not None:
            shown += f" (model score {model_score:g}, analyst adjustment applied)"
        await emit(type="agent_progress", message=f"Stability score: {shown}. Generating analysis...")

        async def synthesise(feedback=None):
            try:
                raw = await asyncio.wait_for(generate_intelligence_brief(
                    facts=facts,
                    events=[e.event_description for e in gdelt.top_events[:3]] if status["gdelt"] != "unavailable" else [],
                    evidence=lines,
                    divergences=un.notable_divergences[:3] if status["un_voting"] == "live" else [],
                    topics=[t.topic for t in sentiment.topic_salience[:5]] if status["sentiment"] == "live" else [],
                    feedback=feedback,
                ), timeout=40)
                if raw is None:
                    return None
                draft, dropped = apply_citations(raw, lines, country_a, country_b)
                uncited.extend(dropped)
                return draft
            except Exception as e:
                print(f"[Orchestrator] LLM synthesis failed: {type(e).__name__}: {e}")
                return None

        llm_output, validation = await checked_narrative(
            facts, synthesise if score is not None else None)
        validation["uncited_dropped"] = list(dict.fromkeys(uncited))
        _finish_summary(llm_output, facts)

        flashpoints = build_flashpoints(llm_output.get("top_flashpoints"), status,
                                        headlines(gdelt), country_a, country_b)
        brief = FinalBrief(
            country_a=country_a,
            country_b=country_b,
            stability_score=score,
            model_score=model_score,
            relationship_quality=RelationshipQuality(quality) if quality else None,
            executive_summary=_safe_str(llm_output.get("executive_summary")),
            top_flashpoints=flashpoints,
            economic_leverage_analysis=_safe_str(llm_output.get("economic_leverage_analysis")),
            diplomatic_tone_trajectory=_safe_str(llm_output.get("diplomatic_tone_trajectory")),
            escalation_probability_90d=_escalation_probability(
                llm_output.get("escalation_probability_90d"), score, sentiment, un),
            escalation_signals=_safe_str_list(llm_output.get("escalation_signals"))[:3],
            de_escalation_signals=_safe_str_list(llm_output.get("de_escalation_signals"))[:3],
            data_freshness=_freshness(status, gdelt, un, trade, sentiment),
            data_availability={k: v == "live" for k, v in status.items()},
            data_status=status,
            validation=validation,
        )

        payload = brief.model_dump()
        await emit(type="agent_complete", message="Intelligence brief generated", payload=payload)
        await emit(type="brief_complete", message="Intelligence brief generated", payload=payload)
        return {"final_brief": brief}
    except Exception as e:
        print(f"[Orchestrator] Exception occurred: {e}")
        await emit(type="agent_error", message=str(e))
        await emit(type="error", message=f"Orchestrator failed: {str(e)}")
        return {"final_brief": None}
