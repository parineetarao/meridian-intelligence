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
from graph.brief import (
    allowed_words, evidence_items, flashpoints_from, headline_pool, paragraph_problems,
    sentiment_statements, signal_text, summary_statements, trade_statements, un_statements,
)
from graph.narrative import build_facts, classify, data_status
from graph.validator import check_sentence
from services.countries import pair
from services.llm_client import KNOWN_CONTEXTS, generate_analysis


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


# Score at or above which a listed friendly pair counts as allied
ALLIED_FLOOR = 65.0


def escalation_probability(score, country_a, country_b, sentiment, un) -> float | None:
    """Rule-based 90-day estimate, capped by the type of relationship."""
    if score is None:
        return None
    estimate = 0.65 if score < 30 else 0.40 if score < 45 else 0.20 if score < 60 \
        else 0.15 if score < 65 else 0.05
    if isinstance(sentiment, SentimentResult):
        if sentiment.overall_sentiment < -0.4:
            estimate = max(estimate, 0.30)
        elif sentiment.overall_sentiment < -0.2:
            estimate = max(estimate, 0.15)
    if isinstance(un, UnVotingResult) and un.alignment_trend is not None:
        if un.alignment_trend < -10:
            estimate = max(estimate, 0.25)
        elif un.alignment_trend < -5:
            estimate = max(estimate, 0.12)

    if FRIENDLY_PAIRS.get(pair(country_a, country_b), 0) >= ALLIED_FLOOR:
        cap = 0.10
    else:
        cap = {"cooperative": 0.15, "tense": 0.35, "hostile": 0.80}[classify(score)]
    return min(estimate, cap)


def _freshness(status, gdelt, un, trade, sentiment) -> dict[str, str]:
    values = {
        "gdelt": getattr(gdelt, "query_timestamp", None),
        "un_voting": getattr(un, "data_through", None),
        "trade": getattr(trade, "data_year", None),
        "sentiment": getattr(sentiment, "query_timestamp", None),
    }
    return {k: str(v) if status[k] != "unavailable" and v else "unavailable"
            for k, v in values.items()}


async def model_analysis(facts: dict, statements: list[str], headlines: list[dict]) -> tuple[str, list[dict], str]:
    """
    The model's paragraph and headline picks. Returns (paragraph, picks, outcome);
    a paragraph that adds anything to the facts is retried once, then left out.
    """
    allowed = allowed_words(facts, statements)
    titles = [h["title"] for h in headlines]
    feedback, picks = None, []
    for _ in range(2):
        try:
            answer = await asyncio.wait_for(
                generate_analysis(statements, titles, sorted(allowed), feedback), timeout=40)
        except Exception as e:
            print(f"[Orchestrator] LLM analysis failed: {type(e).__name__}: {e}")
            answer = None
        if not answer:
            return "", picks, "model unavailable"
        ids = answer.get("headline_ids")
        chosen = [str(i).strip(" []").upper() for i in ids] if isinstance(ids, list) else []
        picks = [headlines[n] for n in range(len(headlines)) if f"H{n + 1}" in chosen][:3]
        text = str(answer.get("analysis") or "").strip()
        feedback = paragraph_problems(text, allowed) + check_sentence(text, facts)
        if text and not feedback:
            return text, picks, "accepted"
        print(f"[Orchestrator] Rejected analysis: {'; '.join(feedback) or 'empty'}")
    return "", picks, f"left out: {'; '.join(feedback) or 'empty'}"


async def orchestrator_node(state: GraphState) -> dict:
    """
    Orchestrator — runs after all 4 agents complete.
    1. Computes the stability score
    2. Builds every statement, flashpoint and signal from agent data
    3. Asks the model only for a restricted paragraph and headline picks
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
        scored = score_components(gdelt, un, trade, sentiment)
        facts["unscored"] = [k for k in WEIGHTS if k not in scored]

        shown = "INSUFFICIENT DATA" if score is None else f"{score:g}/100"
        if model_score is not None:
            shown += f" (model score {model_score:g}, analyst adjustment applied)"
        await emit(type="agent_progress", message=f"Stability score: {shown}. Building the brief...")

        statements = summary_statements(facts)
        failed = [f"{problem} ({s!r})" for s in statements for problem in check_sentence(s, facts)]
        for item in failed:
            print(f"[Orchestrator] A templated statement failed its check: {item}")

        context = KNOWN_CONTEXTS.get(pair(country_a, country_b), "")
        risks, stabilisers = evidence_items(country_a, country_b, context, gdelt, un)

        analysis, picks, outcome = "", [], "not requested: no score"
        if score is not None:
            analysis, picks, outcome = await model_analysis(
                facts, statements, headline_pool(gdelt, country_a, country_b))

        brief = FinalBrief(
            country_a=country_a,
            country_b=country_b,
            stability_score=score,
            model_score=model_score,
            relationship_quality=RelationshipQuality(quality) if quality else None,
            executive_summary=" ".join(statements),
            analysis=analysis,
            selected_headlines=[{"title": h["title"], "url": h["url"]} for h in picks],
            top_flashpoints=flashpoints_from(risks),
            economic_leverage_analysis=" ".join(trade_statements(facts))
                                       or "Bilateral trade data was unavailable.",
            diplomatic_tone_trajectory=" ".join(un_statements(facts) + sentiment_statements(facts))
                                       or "UN voting and media sentiment data were unavailable.",
            escalation_probability_90d=escalation_probability(score, country_a, country_b, sentiment, un),
            escalation_signals=[signal_text(i) for i in risks[:4]],
            de_escalation_signals=[signal_text(i) for i in stabilisers[:4]],
            data_freshness=_freshness(status, gdelt, un, trade, sentiment),
            data_availability={k: v == "live" for k, v in status.items()},
            data_status=status,
            validation={"analysis": outcome, "statement_failures": failed},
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
