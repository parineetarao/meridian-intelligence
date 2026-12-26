"""The brief is built from data: statements, evidence items, headlines, probability."""

import asyncio

import pytest

from graph import graph_builder  # noqa: F401
from graph.brief import (
    CONTEXT_RISKS, context_sentences, evidence_items, flashpoints_from, headline_pool,
    sentiment_statements, summary_statements,
)
from graph.narrative import build_facts
from graph.nodes import orchestrator
from models.schemas import (
    AgentError, GdeltResult, SentimentResult, TradeResult, UnVotingResult,
)
from services.gdelt_client import score_title
from services.countries import pair
from services.known_contexts import KNOWN_CONTEXTS

ERR = AgentError(agent_name="x", error_message="x")


def _gdelt(*titles, intensity=60):
    top = {"most_negative": [{"title": t, "url": f"https://x/{i}"} for i, t in enumerate(titles)]}
    return GdeltResult(event_intensity_score=intensity, top_events=[], cameo_distribution={}, top_articles=top)


UN = UnVotingResult(alignment_score=80.9, alignment_trend=-4.12, topic_breakdown={},
                    notable_divergences=["Nuclear disarmament", "Nuclear disarmament"], years_of_data=10)
TRADE = TradeResult(trade_volume_usd=167.6e9, trade_balance_usd=-131.4e9, dependency_asymmetry_score=0.0,
                    leverage_holder="CHINA", critical_sectors=["Electronics"], data_year=2025)
SENT = SentimentResult(overall_sentiment=-0.417, article_count=12, topic_salience=[],
                       domain_counts={"economic": 11, "military": 3, "diplomatic": 4},
                       sentiment_by_domain={"economic": -0.393, "military": -0.66, "diplomatic": 0.093})


def test_statements_match_the_payloads():
    text = " ".join(summary_statements(build_facts("India", "China", 52.0, _gdelt(), UN, TRADE, SENT)))
    for expected in ("scores 52/100", "classified TENSE", "Bilateral trade is $167.6B.",
                     "India runs a goods trade deficit of $131.4B with China.",
                     "China holds the economic leverage.", "80.9%, down 4.1 points over five years",
                     "Media sentiment is strongly negative overall (-0.42).",
                     "Economic sentiment is strongly negative (-0.39).",
                     "Military sentiment is a mixed signal, low confidence (-0.66).",
                     "Diplomatic sentiment is neutral (+0.09).", "conflict intensity is 60/100"):
        assert expected in text


@pytest.mark.parametrize("title", [
    "An hourslong Russian barrage on the eve of a Christmas ceasefire kills 17 in Ukraine",
    "Missile strike hits peace talks venue", "Two dead despite cooperation agreement",
])
def test_violent_headlines_are_never_cooperative(title):
    assert score_title(title) < 0


def test_quiet_cooperation_stays_cooperative():
    assert score_title("Leaders sign cooperation agreement") > 0


def test_headline_must_name_both_countries_in_its_title_and_is_not_repeated():
    gdelt = _gdelt("Russia blamed for Serbia factory blast", "Russia and Ukraine trade blame over truce",
                   "Ukraine and Russia trade blame over truce violations")
    assert [h["title"] for h in headline_pool(gdelt, "Russia", "Ukraine")] == \
        ["Russia and Ukraine trade blame over truce"]


@pytest.mark.parametrize("a,b,score,overall,expected", [
    ("France", "Germany", 78, -0.9, 0.10),     # allied: capped whatever the media says
    ("USA", "Israel", 72, -0.3, 0.10),
    ("Peru", "Kenya", 80, -0.9, 0.15),
    ("India", "China", 52, -0.9, 0.30),
    ("Russia", "Ukraine", 22, -0.6, 0.65),
])
def test_escalation_probability_is_capped_by_relationship(a, b, score, overall, expected):
    sentiment = SentimentResult(overall_sentiment=overall, sentiment_by_domain={},
                                topic_salience=[], article_count=40)
    assert orchestrator.escalation_probability(score, a, b, sentiment, ERR) == expected
    assert orchestrator.escalation_probability(None, a, b, sentiment, ERR) is None


@pytest.mark.parametrize("articles,wording", [(9, "a mixed signal, low confidence"), (10, "strongly negative")])
def test_strongly_negative_needs_ten_articles(articles, wording):
    sentiment = SentimentResult(overall_sentiment=-0.5, article_count=articles, topic_salience=[],
                                sentiment_by_domain={}, low_confidence=articles < 10)
    facts = build_facts("India", "China", 52.0, ERR, ERR, ERR, sentiment)
    assert sentiment_statements(facts)[0] == f"Media sentiment is {wording} overall (-0.50)."


def test_flashpoints_quote_evidence_and_code_assigns_credit():
    headline = "Russia kills 4 in Ukraine as Kyiv attacks Crimea Kerch Bridge"
    risks, stable = evidence_items("Russia", "Ukraine", KNOWN_CONTEXTS[pair("Russia", "Ukraine")],
                                   _gdelt(headline))
    cards = flashpoints_from(risks)
    assert cards[0].description == f'Headline: "{headline}"'
    assert cards[0].driving_agents == ["gdelt_monitor"] and cards[0].sources == ["https://x/0"]
    assert [(c.evidence_type, c.driving_agents) for c in cards[1:]] == [("context", []), ("context", [])]
    assert stable == []


def test_background_and_un_votes_are_never_signals():
    state = {"country_a": "India", "country_b": "China", "websocket_queue": None, "gdelt_result": ERR,
             "un_voting_result": UN, "trade_result": TRADE, "sentiment_result": SENT}
    brief = asyncio.run(orchestrator.orchestrator_node(state))["final_brief"]
    assert brief.escalation_signals == [] and brief.de_escalation_signals == []
    assert len(brief.background_context) == 4 and brief.context_reviewed is None
    assert {f.evidence_type for f in brief.top_flashpoints} == {"context"}
    assert "Nuclear disarmament" not in brief.model_dump_json()


def test_no_evidence_gives_empty_lists():
    assert evidence_items("Peru", "Kenya", "", ERR) == ([], [])


@pytest.mark.parametrize("key", list(CONTEXT_RISKS))
def test_every_context_tag_points_at_one_sentence(key):
    sentences = context_sentences(KNOWN_CONTEXTS[key])
    for start in CONTEXT_RISKS[key]:
        assert len([s for s in sentences if s.startswith(start)]) == 1, start


def test_every_context_is_tagged():
    assert set(CONTEXT_RISKS) == set(KNOWN_CONTEXTS)
