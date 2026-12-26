import asyncio

import pytest

from graph import graph_builder  # noqa: F401
from graph.brief import summary_statements
from graph.narrative import build_facts
from graph.nodes import gdelt_monitor, orchestrator, trade_analyser
from graph.validator import check_sentence
from models.schemas import AgentError, SentimentResult
from services.comtrade_client import KNOWN_TRADE_VOLUMES
from services.countries import normalize

ERR = AgentError(agent_name="x", error_message="x")


def _fallback(a, b, monkeypatch):
    async def nothing(*args):
        return None

    async def zero(*args):
        return 0.0

    monkeypatch.setattr(trade_analyser, "fetch_bilateral_trade", nothing)
    monkeypatch.setattr(trade_analyser, "fetch_sector_breakdown", nothing)
    monkeypatch.setattr(trade_analyser, "fetch_total_trade", zero)
    return asyncio.run(trade_analyser.trade_analyser_node(
        {"country_a": a, "country_b": b, "websocket_queue": None}))["trade_result"]


@pytest.mark.parametrize("key", list(KNOWN_TRADE_VOLUMES), ids=lambda k: "-".join(sorted(k)))
def test_estimates_agree_in_both_input_orders(key, monkeypatch):
    a, b = sorted(key)
    one, two = _fallback(a, b, monkeypatch), _fallback(b, a, monkeypatch)
    assert one.leverage_holder == two.leverage_holder
    assert one.trade_balance_usd == -two.trade_balance_usd
    surplus = normalize(KNOWN_TRADE_VOLUMES[key]["surplus_country"])
    assert surplus in key
    assert one.trade_balance_usd == (1 if surplus == a else -1) * KNOWN_TRADE_VOLUMES[key]["surplus_usd"]


@pytest.mark.parametrize("a,b,surplus", [("USA", "INDIA", "INDIA"), ("UK", "FRANCE", "FRANCE"),
                                         ("CHINA", "RUSSIA", "RUSSIA")])
def test_surplus_country(a, b, surplus, monkeypatch):
    balance = _fallback(a, b, monkeypatch).trade_balance_usd
    assert (balance > 0) == (a == surplus)


def _gdelt(monkeypatch, on_pair, off_pair):
    articles = [{"title": f"India and China clash {i}", "url": f"https://x.com/{i}",
                 "computed_tone": -2, "seendate": "20261201"} for i in range(on_pair)]
    articles += [{"title": f"War elsewhere {i}", "url": f"https://x.com/o{i}",
                  "computed_tone": -10, "seendate": "20261201"} for i in range(off_pair)]

    async def fetch(*args, **kwargs):
        return articles

    monkeypatch.setattr(gdelt_monitor, "fetch_gdelt_articles", fetch)
    return asyncio.run(gdelt_monitor.gdelt_monitor_node(
        {"country_a": "INDIA", "country_b": "CHINA", "websocket_queue": None}))["gdelt_result"]


def test_intensity_ignores_off_pair_articles(monkeypatch):
    alone = _gdelt(monkeypatch, 6, 0).event_intensity_score
    assert _gdelt(monkeypatch, 6, 100).event_intensity_score == alone


def test_intensity_unknown_below_five_on_pair_articles(monkeypatch):
    assert _gdelt(monkeypatch, 4, 100).event_intensity_score is None


def test_one_dimension_is_not_enough(monkeypatch):
    sentiment = SentimentResult(overall_sentiment=0.0, sentiment_by_domain={}, topic_salience=[], article_count=1)
    brief = asyncio.run(orchestrator.orchestrator_node({
        "country_a": "RUSSIA", "country_b": "UKRAINE", "websocket_queue": None, "gdelt_result": ERR,
        "un_voting_result": ERR, "trade_result": ERR, "sentiment_result": sentiment}))["final_brief"]
    assert brief.stability_score is None and brief.relationship_quality is None
    for word in ("Insufficient data", "conflict monitoring", "UN voting", "trade dependency"):
        assert word in brief.executive_summary
    facts = build_facts("RUSSIA", "UKRAINE", None, ERR, ERR, ERR, sentiment)
    assert all(check_sentence(s, facts) == [] for s in summary_statements(facts))
