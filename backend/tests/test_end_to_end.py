"""Full request through the WebSocket and graph, with every external service mocked."""
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import main
from graph.narrative import build_facts  # noqa: F401
from graph.nodes import gdelt_monitor, orchestrator, sentiment_agent, trade_analyser, un_voting
from graph.validator import validate
from services.countries import query_name, un_names


def _votes(countries):
    rows = []
    for i in range(40):
        year = 2025 if i < 20 else 2018
        for n, country in enumerate(countries):
            vote = "Y" if (i + n) % 4 else "N"
            rows.append({"undl_id": i, "ms_name": un_names(country)[0], "ms_vote": vote,
                         "date": pd.Timestamp(year, 6, 1), "year": year,
                         "title": f"Resolution {i}", "subjects": "HUMAN RIGHTS"})
    return pd.DataFrame(rows)


@pytest.fixture
def services(monkeypatch):
    """Mocks every network call, dataset and model. Returns knobs to vary."""
    knobs = {"articles": 8, "trade": True, "draft": None}

    async def gdelt(a, b=None, timespan_days=60):
        return [{"title": f"{query_name(a)} and {query_name(b)} tension {i}",
                 "url": f"https://example.com/{i}", "computed_tone": -3,
                 "seendate": f"202612{i + 1:02d}"} for i in range(knobs["articles"])]

    async def flows(code_a, code_b, year):
        if not knobs["trade"]:
            return None
        return pd.DataFrame([{"flowCode": "X", "primaryValue": 30e9, "cmdCode": "85"},
                             {"flowCode": "M", "primaryValue": 70e9, "cmdCode": "85"}])

    async def total(code, year):
        return 500e9

    async def news(a, b):
        return [{"title": f"{query_name(a)} and {query_name(b)} trade news {i}", "description": "",
                 "url": f"https://news.example/{i}", "publishedAt": "2026-12-20T00:00:00Z"}
                for i in range(4)]

    async def llm(facts, events, divergences, topics, feedback=None):
        return knobs["draft"]

    monkeypatch.setattr(gdelt_monitor, "fetch_gdelt_articles", gdelt)
    monkeypatch.setattr(trade_analyser, "fetch_bilateral_trade", flows)
    monkeypatch.setattr(trade_analyser, "fetch_sector_breakdown", flows)
    monkeypatch.setattr(trade_analyser, "fetch_total_trade", total)
    monkeypatch.setattr(sentiment_agent, "fetch_news_articles", news)
    monkeypatch.setattr(sentiment_agent, "run_sentiment", lambda texts: [
        [{"label": "positive", "score": 0.2}, {"label": "negative", "score": 0.35}]] * len(texts))
    monkeypatch.setattr(orchestrator, "generate_intelligence_brief", llm)
    monkeypatch.setattr(un_voting, "_df", _votes(["India", "China", "USA", "Israel", "France", "Germany"]))
    return knobs


def _run(a, b):
    events = []
    with TestClient(main.app).websocket_connect("/ws/analyze") as ws:
        ws.send_json({"country_a": a, "country_b": b})
        while not events or events[-1]["type"] not in ("brief_complete", "error"):
            events.append(ws.receive_json())
    assert events[-1]["type"] == "brief_complete", events[-1]
    payloads = {e["agent"]: e["payload"] for e in events if e["type"] == "agent_complete"}
    return events[-1]["payload"], payloads, events


@pytest.fixture(autouse=True)
def _no_csv_download(monkeypatch):
    monkeypatch.setattr(un_voting, "_DATA_PATH", "does-not-exist.csv")


def test_india_china_full_data(services):
    brief, payloads, events = _run("india", "China")
    assert set(payloads) == {"gdelt_monitor", "un_voting", "trade_analyser", "sentiment_analyser", "orchestrator"}
    assert all(brief["data_availability"].values())
    final = brief["adjusted_score"] or brief["stability_score"]
    assert final <= 52 and brief["relationship_quality"] in ("tense", "hostile")
    assert payloads["sentiment_analyser"]["low_confidence"] is True
    assert payloads["trade_analyser"]["leverage_holder"] == "CHINA"
    assert "China holds" in brief["economic_leverage_analysis"]
    assert not [e for e in events if e["type"] == "agent_error"]


def test_usa_israel_bad_llm_draft_is_corrected(services):
    services["draft"] = {
        "executive_summary": "The relationship is HOSTILE. Israel holds the economic leverage.",
        "economic_leverage_analysis": "Israel wields leverage.",
        "diplomatic_tone_trajectory": "Iran drives the tone.",
        "escalation_signals": ["Iran test"], "de_escalation_signals": [],
        "top_flashpoints": [], "escalation_probability_90d": 0.1,
    }
    brief, payloads, _ = _run("America", "Israel")
    assert brief["relationship_quality"] == "cooperative" and brief["adjusted_score"] == 72
    assert brief["stability_score"] < 72
    assert brief["validation"]["corrected"]
    text = str({k: brief[k] for k in ("executive_summary", "economic_leverage_analysis",
                                      "diplomatic_tone_trajectory", "escalation_signals")})
    assert "HOSTILE" not in text and "Iran" not in text
    assert "United States holds the economic leverage" in brief["executive_summary"]


def test_france_germany_with_two_sources_down(services):
    services["articles"], services["trade"] = 0, False
    brief, payloads, _ = _run("France", "Germany")
    assert brief["data_status"] == {"gdelt": "unavailable", "un_voting": "live",
                                    "trade": "estimated", "sentiment": "live"}
    assert payloads["gdelt_monitor"]["event_intensity_score"] is None
    assert payloads["trade_analyser"]["dependency_asymmetry_score"] is None
    assert brief["adjusted_score"] == 78 and brief["stability_score"] < 65
    assert brief["relationship_quality"] == "cooperative"
    assert "analyst adjustment" in brief["executive_summary"]
    assert "Estimated" in brief["economic_leverage_analysis"]
