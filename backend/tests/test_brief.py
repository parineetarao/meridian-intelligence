"""The brief is built from data: statements, evidence items, headlines, probability."""
import asyncio
import itertools

import pytest

from graph import graph_builder  # noqa: F401
from graph.brief import (
    CONTEXT_TAGS, allowed_words, context_sentences, evidence_items, flashpoints_from,
    headline_pool, paragraph_problems, summary_statements,
)
from graph.narrative import build_facts
from graph.nodes import orchestrator
from graph.validator import check_sentence
from models.schemas import (
    AgentError, GdeltResult, SentimentResult, TradeResult, UnVotingResult,
)
from services.gdelt_client import score_title
from services.llm_client import KNOWN_CONTEXTS

ERR = AgentError(agent_name="x", error_message="x")


def _gdelt(*titles, intensity=60):
    top = {"most_negative": [{"title": t, "url": f"https://x/{i}"} for i, t in enumerate(titles)]}
    return GdeltResult(event_intensity_score=intensity, top_events=[], cameo_distribution={}, top_articles=top)


UN = UnVotingResult(alignment_score=80.9, alignment_trend=-4.12, topic_breakdown={},
                    notable_divergences=["Nuclear disarmament", "Nuclear disarmament"], years_of_data=10)
TRADE = TradeResult(trade_volume_usd=167.6e9, trade_balance_usd=-131.4e9, dependency_asymmetry_score=0.0,
                    leverage_holder="CHINA", critical_sectors=["Electronics"], data_year=2025)
SENT = SentimentResult(overall_sentiment=-0.417, article_count=5, low_confidence=True, topic_salience=[],
                       sentiment_by_domain={"economic": -0.393, "military": -0.66, "diplomatic": 0.093})


def test_statements_match_the_payloads():
    text = " ".join(summary_statements(build_facts("India", "China", 52.0, _gdelt(), UN, TRADE, SENT)))
    for expected in ("scores 52/100", "classified TENSE", "Bilateral trade is $167.6B.",
                     "India runs a goods trade deficit of $131.4B with China.",
                     "China holds the economic leverage.", "80.9%, down 4.1 points over five years",
                     "Media sentiment is strongly negative overall (-0.42).",
                     "Diplomatic sentiment is neutral (+0.09).", "conflict intensity is 60/100",
                     "low confidence: only 5 relevant articles"):
        assert expected in text


def test_statements_never_fail_their_own_check():
    estimated = TRADE.model_copy(update={"data_source": "estimated", "leverage_holder": "BALANCED"})
    options = [(_gdelt(), _gdelt(intensity=50), ERR), (UN, ERR), (TRADE, estimated, ERR), (SENT, ERR)]
    for gdelt, un, trade, sent in itertools.product(*options):
        for score in (22.0, 52.0, 78.0, None):
            facts = build_facts("India", "China", score, gdelt, un, trade, sent)
            for statement in summary_statements(facts):
                assert check_sentence(statement, facts) == [], statement


@pytest.mark.parametrize("text", [
    "China deployed missiles near the border.",
    "India holds more leverage than the other side.",
    "The relationship shows 3 risks.",
    "The relationship is not tense.",
    "Diplomatic sentiment is positive.",
    "Both countries face casualties.",
])
def test_model_paragraph_cannot_add_anything(text):
    facts = build_facts("India", "China", 52.0, ERR, UN, TRADE, SENT)
    assert paragraph_problems(text, allowed_words(facts, summary_statements(facts)))


def test_model_paragraph_from_the_facts_is_accepted():
    facts = build_facts("India", "China", 52.0, ERR, UN, TRADE, SENT)
    text = ("The relationship is classified tense, while trade ties and voting alignment "
            "show another side of the picture between the two countries.")
    assert paragraph_problems(text, allowed_words(facts, summary_statements(facts))) == []


@pytest.mark.parametrize("title", [
    "An hourslong Russian barrage on the eve of a Christmas ceasefire kills 17 in Ukraine",
    "Missile strike hits peace talks venue", "Two dead despite cooperation agreement",
])
def test_violent_headlines_are_never_cooperative(title):
    assert score_title(title) < 0


def test_quiet_cooperation_stays_cooperative():
    assert score_title("Leaders sign cooperation agreement") > 0


def test_flashpoints_quote_evidence_and_code_assigns_credit():
    headline = "Russia kills 4 in Ukraine as Kyiv attacks Crimea Kerch Bridge"
    risks, stable = evidence_items("Russia", "Ukraine",
                                   KNOWN_CONTEXTS[next(k for k in KNOWN_CONTEXTS if "UKRAINE" in k)],
                                   _gdelt(headline), UN)
    cards = flashpoints_from(risks)
    assert cards[0].description == f'Headline: "{headline}"'
    assert cards[0].driving_agents == ["gdelt_monitor"] and cards[0].sources == ["https://x/0"]
    assert [c.driving_agents for c in cards if c.evidence_type == "context"] == [[], []]
    assert cards[-1].driving_agents == ["un_voting"] and len(cards) == 4
    assert stable == []


def test_headline_must_name_both_countries_in_its_title_and_is_not_repeated():
    gdelt = _gdelt("Russia blamed for Serbia factory blast", "Russia and Ukraine trade blame over truce",
                   "Ukraine and Russia trade blame over truce violations")
    assert [h["title"] for h in headline_pool(gdelt, "Russia", "Ukraine")] == \
        ["Russia and Ukraine trade blame over truce"]


def test_no_evidence_gives_empty_lists():
    assert evidence_items("Peru", "Kenya", "", ERR, ERR) == ([], [])


@pytest.mark.parametrize("key", list(CONTEXT_TAGS))
def test_every_context_tag_points_at_one_sentence(key):
    sentences = context_sentences(KNOWN_CONTEXTS[key])
    for start in CONTEXT_TAGS[key][0] + CONTEXT_TAGS[key][1]:
        assert len([s for s in sentences if s.startswith(start)]) == 1, start


def test_every_context_is_tagged():
    assert set(CONTEXT_TAGS) == set(KNOWN_CONTEXTS)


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


def test_rejected_paragraph_is_retried_once_then_left_out(monkeypatch):
    calls = []

    async def llm(statements, headlines, allowed, feedback=None):
        calls.append(feedback)
        return {"analysis": "China mobilised troops.", "headline_ids": []}

    monkeypatch.setattr(orchestrator, "generate_analysis", llm)
    facts = build_facts("India", "China", 52.0, ERR, UN, TRADE, SENT)
    text, _, outcome = asyncio.run(orchestrator.model_analysis(facts, summary_statements(facts), []))
    assert text == "" and outcome.startswith("left out") and len(calls) == 2 and calls[1]
