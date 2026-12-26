"""Clause-level sentiment, backed flashpoints, GDELT time cap, relevance filters,
computed/adjusted scores, UN timing and sector names."""
import asyncio
import json
import time

import pytest

from graph import graph_builder  # noqa: F401
from graph.narrative import build_facts, data_status
from graph.nodes import sentiment_agent, un_voting
from graph.validator import check_sentence
from models.schemas import AgentError, GdeltResult, SentimentResult
from services import gdelt_client as g
from services.comtrade_client import HS_SECTIONS

ERR = AgentError(agent_name="x", error_message="x")


def _facts(a, b, overall, **domains):
    sentiment = SentimentResult(overall_sentiment=overall, sentiment_by_domain=domains,
                                topic_salience=[], article_count=40)
    return build_facts(a, b, 50.0, ERR, ERR, ERR, sentiment)


# ── 1. Clause-level sentiment ─────────────────────────────────────────────────

@pytest.mark.parametrize("sentence,facts", [
    ("Media sentiment is overall moderately negative, with particularly strong negative tones on "
     "military matters.", _facts("USA", "Israel", -0.2853, military=-0.5869)),
    ("Media sentiment is neutral overall but moderately negative on military matters.",
     _facts("India", "China", -0.0363, military=-0.3007)),
    ("Media sentiment is overall mildly negative and strongly negative on military matters.",
     _facts("India", "China", -0.15, military=-0.5)),
    # unsure which value is meant: keep it
    ("Economic and military sentiment is mildly negative.",
     _facts("India", "China", -0.15, economic=-0.15, military=-0.5)),
    ("Media sentiment is not strongly negative.", _facts("India", "China", -0.15)),
])
def test_sentiment_judged_clause_by_clause(sentence, facts):
    assert check_sentence(sentence, facts) == []


@pytest.mark.parametrize("sentence", [
    "Media sentiment is strongly negative, with neutral military coverage.",
    "Media sentiment is neutral overall but mildly negative on military matters.",
])
def test_each_clause_is_still_checked(sentence):
    assert check_sentence(sentence, _facts("India", "China", -0.0363, military=-0.3007))


# ── 2. Flashpoints ────────────────────────────────────────────────────────────


# ── 3. GDELT ──────────────────────────────────────────────────────────────────

def _fake_http(monkeypatch, tmp_path, respond):
    calls = []

    class Client:
        def __init__(self, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return False
        async def get(self, url, params):
            calls.append(params["query"])
            return await respond()

    monkeypatch.setattr(g.httpx, "AsyncClient", Client)
    monkeypatch.setattr(g, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(g, "FETCH_TIME_CAP", 0.5)
    monkeypatch.setattr(g, "REQUEST_SPACING", 0.2)
    monkeypatch.setattr(g, "_last_request", float("-inf"))
    monkeypatch.setattr(g, "_request_lock", asyncio.Lock())
    return calls


class _Limited:
    status_code = 429


def test_rate_limit_retries_stop_at_the_cap(monkeypatch, tmp_path):
    async def respond():
        return _Limited()

    calls = _fake_http(monkeypatch, tmp_path, respond)
    start = time.monotonic()
    assert asyncio.run(g.fetch_gdelt_articles("India", "China")) == []
    assert time.monotonic() - start < 1.0 and 2 <= len(calls) <= 3
    assert "sourcelang:english" in calls[0]


def test_hanging_request_is_cut_off(monkeypatch, tmp_path):
    async def respond():
        await asyncio.sleep(30)

    _fake_http(monkeypatch, tmp_path, respond)
    start = time.monotonic()
    assert asyncio.run(g.fetch_gdelt_articles("India", "China")) == []
    assert time.monotonic() - start < 1.0


def test_only_one_request_at_a_time(monkeypatch, tmp_path):
    active, peak = [0], [0]

    async def respond():
        active[0] += 1
        peak[0] = max(peak[0], active[0])
        await asyncio.sleep(0.05)
        active[0] -= 1
        return _Limited()

    _fake_http(monkeypatch, tmp_path, respond)

    async def both():
        await asyncio.gather(g.fetch_gdelt_articles("India", "China"),
                             g.fetch_gdelt_articles("France", "Germany"))

    asyncio.run(both())
    assert peak[0] == 1


# ── 4 and 5. Related coverage and sentiment relevance ─────────────────────────

def test_neutral_two_country_headlines_are_related_coverage():
    articles = [{"title": "India and China publish statistics", "url": "https://x/1", "computed_tone": 0},
                {"title": "India and China troops clash", "url": "https://x/2", "computed_tone": -2},
                {"title": "India publishes statistics", "url": "https://x/3", "computed_tone": 0}]
    top = g.get_top_articles(articles, "INDIA", "CHINA")
    assert [a["url"] for a in top["related"]] == ["https://x/1"]


def _sentiment(monkeypatch, relevant, other):
    async def news(a, b):
        return ([{"title": f"India China story {i}", "url": f"https://x/{i}"} for i in range(relevant)]
                + [{"title": f"Weather {i}", "url": f"https://y/{i}"} for i in range(other)])

    monkeypatch.setattr(sentiment_agent, "fetch_news_articles", news)
    monkeypatch.setattr(sentiment_agent, "run_sentiment", lambda texts: [
        [{"label": "negative", "score": 0.3}]] * len(texts))
    state = {"country_a": "INDIA", "country_b": "CHINA", "websocket_queue": None}
    return asyncio.run(sentiment_agent.sentiment_agent_node(state))["sentiment_result"]


@pytest.mark.parametrize("relevant,low", [(3, True), (9, True), (10, False)])
def test_sentiment_uses_only_relevant_articles(monkeypatch, relevant, low):
    result = _sentiment(monkeypatch, relevant, 20)
    assert (result.article_count, result.fetched_count, result.low_confidence) == (relevant, relevant + 20, low)


def test_no_relevant_article_means_unavailable(monkeypatch):
    assert isinstance(_sentiment(monkeypatch, 0, 5), AgentError)


# ── 6. Headline score and analyst override ────────────────────────────────────


# ── 7 and 8. UN timing and sector names ───────────────────────────────────────

def test_un_voting_reports_real_time_and_does_not_block(monkeypatch):
    def slow_load():
        time.sleep(0.3)
        monkeypatch.setattr(un_voting, "_df", object())
        return un_voting._df

    monkeypatch.setattr(un_voting, "_df", None)
    monkeypatch.setattr(un_voting, "_load_df", slow_load)
    monkeypatch.setattr(un_voting, "_analyse", lambda a, b: (un_voting._unavailable_result(), "done"))

    async def run():
        queue, ticks = asyncio.Queue(), []

        async def tick():
            while True:
                ticks.append(1)
                await asyncio.sleep(0.02)

        ticker = asyncio.create_task(tick())
        await un_voting.un_voting_node({"country_a": "INDIA", "country_b": "CHINA", "websocket_queue": queue})
        ticker.cancel()
        events = [queue.get_nowait() for _ in range(queue.qsize())]
        return events[-1].elapsed_seconds, len(ticks)

    elapsed, ticks = asyncio.run(run())
    assert elapsed >= 0.3 and ticks > 5


def test_every_hs_chapter_has_a_name():
    assert {f"{n:02d}" for n in range(1, 98) if n != 77} <= set(HS_SECTIONS)
    assert HS_SECTIONS["88"] == "Aircraft and spacecraft"


# ── Second round ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize("sentence", [
    "Media sentiment is overall neutral, with economic and military coverage moderately negative "
    "and diplomatic coverage positive.",
    "Media sentiment shows military coverage strongly negative and economic coverage moderately negative.",
])
def test_wording_between_two_subjects_is_left_alone(sentence):
    facts = _facts("India", "China", 0.0124, economic=-0.2293, military=-0.2114, diplomatic=0.4314)
    assert check_sentence(sentence, facts) == []


def test_description_counts_for_relevance():
    article = {"title": "Trade update", "url": "https://x/a",
               "description": "Officials from India and China met."}
    assert g.about_pair([article], "INDIA", "CHINA") == [article]


def test_no_partial_relevance_headlines():
    top = g.get_top_articles([{"title": "India faces border threat", "url": "https://x/1",
                               "computed_tone": -2}], "INDIA", "CHINA")
    assert top["relevance"] == "none" and not top["most_negative"] and not top["related"]


def _old_cache(tmp_path, monkeypatch, hours):
    monkeypatch.setattr(g, "CACHE_DIR", tmp_path)
    path = g._cache_path("India", "China", 60)
    path.write_text(json.dumps({"fetched_at": time.time() - hours * 3600,
                                "articles": [{"title": "India China", "url": "https://x/1"}]}))


@pytest.mark.parametrize("hours", [30, 200])
def test_rate_limit_serves_the_last_good_result(monkeypatch, tmp_path, hours):
    async def respond():
        return _Limited()

    _fake_http(monkeypatch, tmp_path, respond)
    _old_cache(tmp_path, monkeypatch, hours)
    articles = asyncio.run(g.fetch_gdelt_articles("India", "China"))
    assert articles[0]["stale_age_hours"] == pytest.approx(hours, abs=0.2)


def test_very_old_results_are_not_served(monkeypatch, tmp_path):
    async def respond():
        return _Limited()

    _fake_http(monkeypatch, tmp_path, respond)
    _old_cache(tmp_path, monkeypatch, 31 * 24)
    assert asyncio.run(g.fetch_gdelt_articles("India", "China")) == []


def test_stale_conflict_data_is_labelled():
    result = GdeltResult(event_intensity_score=60, top_events=[], cameo_distribution={}, stale_age_hours=30)
    assert data_status(result, ERR, ERR, ERR)["gdelt"] == "stale"
