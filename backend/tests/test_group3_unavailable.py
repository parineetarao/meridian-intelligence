import asyncio

from graph import graph_builder  # noqa: F401
from graph.narrative import build_facts, template_brief
from graph.nodes import gdelt_monitor, orchestrator, sentiment_agent, un_voting
from models.schemas import AgentError, GdeltResult, SentimentResult, TradeResult, UnVotingResult
from services.llm_client import build_context

ERR = AgentError(agent_name="x", error_message="boom")


def _gdelt(intensity):
    return GdeltResult(event_intensity_score=intensity, top_events=[], cameo_distribution={})


def _sentiment(value):
    return SentimentResult(overall_sentiment=value, sentiment_by_domain={},
                           sentiment_velocity=None, topic_salience=[], article_count=5)


def test_unknown_conflict_is_excluded_and_weights_renormalised():
    sentiment = _sentiment(0.0)  # concern 50
    trade = TradeResult(trade_volume_usd=1e9, trade_balance_usd=0, dependency_asymmetry_score=0.1,
                        leverage_holder="BALANCED", critical_sectors=[], data_year=2025)
    score = orchestrator.compute_stability_score(_gdelt(None), ERR, trade, sentiment)
    assert score == round(100 - (0.25 * 10 + 0.15 * 50) / 0.40, 2)


def test_no_data_gives_no_score():
    assert orchestrator.compute_stability_score(_gdelt(None), ERR, ERR, ERR) is None


def test_gdelt_without_articles_is_unknown(monkeypatch):
    async def empty(*args, **kwargs):
        return []

    monkeypatch.setattr(gdelt_monitor, "fetch_gdelt_articles", empty)
    queue = asyncio.Queue()
    out = asyncio.run(gdelt_monitor.gdelt_monitor_node(
        {"country_a": "INDIA", "country_b": "CHINA", "websocket_queue": queue}))
    result = out["gdelt_result"]
    assert result.event_intensity_score is None and result.trend_direction is None
    payload = [queue.get_nowait() for _ in range(queue.qsize())][-1].payload
    assert payload["event_intensity_score"] is None
    assert payload["gdelt_has_data"] is False


def test_un_unavailable_result_has_no_numbers():
    result = un_voting._unavailable_result()
    assert result.alignment_score is None and result.alignment_trend is None


def test_sentiment_domain_without_articles_is_none():
    out = sentiment_agent._compute_domain_sentiment([{"title": "hello"}], [0.5])
    assert set(out.values()) == {None}


def test_prompt_and_fallback_never_invent_values():
    facts = build_facts("India", "China", 50.0, ERR, ERR, ERR, ERR)
    context = build_context(facts, [], [], [])
    assert "$0" not in context and context.count("UNAVAILABLE") >= 4
    text = str(template_brief(facts))
    assert "0.0%" not in text and "$0" not in text and "0.000" not in text


def test_all_agents_failed_brief(monkeypatch):
    out = asyncio.run(orchestrator.orchestrator_node({
        "country_a": "USA", "country_b": "UK", "websocket_queue": None,
        "gdelt_result": ERR, "un_voting_result": UnVotingResult(
            topic_breakdown={}, notable_divergences=[], years_of_data=0),
        "trade_result": ERR, "sentiment_result": ERR}))
    brief = out["final_brief"]
    assert brief.stability_score is None and brief.relationship_quality is None
    assert brief.escalation_probability_90d is None
    assert not any(brief.data_availability.values())
