import pytest

from graph import graph_builder  # noqa: F401
from graph.narrative import build_facts
from graph.validator import check_sentence
from models.schemas import AgentError, GdeltResult, SentimentResult, TradeResult, UnVotingResult

ERR = AgentError(agent_name="x", error_message="x")
GDELT = GdeltResult(event_intensity_score=70, trend_direction="stable", top_events=[], cameo_distribution={})
UN = UnVotingResult(alignment_score=75.2, alignment_trend=-3.5, topic_breakdown={},
                    notable_divergences=[], years_of_data=80)
TRADE = TradeResult(trade_volume_usd=130e9, trade_balance_usd=-80e9, dependency_asymmetry_score=0.02,
                    leverage_holder="CHINA", critical_sectors=["Electronics"], data_year=2025)
SENT = SentimentResult(overall_sentiment=-0.15, sentiment_by_domain={"military": -0.4, "economic": None},
                       sentiment_velocity=None, topic_salience=[], article_count=50)
FACTS = build_facts("India", "China", 52.0, GDELT, UN, TRADE, SENT)


@pytest.mark.parametrize("sentence", [
    "The relationship is classified HOSTILE.",
    "This is a cooperative relationship.",
    "The pair scores 80/100 on stability.",
    "India holds the economic leverage.",
    "Leverage rests with India.",
    "Economic leverage is balanced.",
    "The asymmetry score of -0.0012 favours neither.",
    "Media sentiment is strongly negative.",
    "Media sentiment is positive.",
    "Economic sentiment is mildly negative.",
    "Pakistan could open a second front.",
    "Bilateral trade reached $300B.",
])
def test_contradictions_are_caught(sentence):
    assert check_sentence(sentence, FACTS)


@pytest.mark.parametrize("sentence", [
    "The India-China relationship scores 52/100 and is classified TENSE.",
    "China holds the economic leverage through electronics.",
    "Chinese leverage rests on electronics supply.",
    "Media sentiment is mildly negative.",
    "Military sentiment is strongly negative.",
    "Bilateral trade of $130B keeps both sides engaged.",
    "A new Chinese deployment on the Line of Actual Control would raise risk.",
])
def test_correct_sentences_pass(sentence):
    assert check_sentence(sentence, FACTS) == []


@pytest.mark.parametrize("sentence", [
    "UN voting alignment shows warm ties.",
    "Conflict intensity is rising.",
    "Trade dependency gives China leverage.",
    "Media sentiment is neutral.",
])
def test_unavailable_data_cannot_be_interpreted(sentence):
    facts = build_facts("India", "China", None, ERR, ERR, ERR, ERR)
    assert check_sentence(sentence, facts)


def test_baseline_intensity_is_not_cited():
    facts = build_facts("India", "China", 52.0, GDELT.model_copy(update={"event_intensity_score": 50}), UN, TRADE, SENT)
    assert check_sentence("Conflict intensity of 50/100 signals risk.", facts)
