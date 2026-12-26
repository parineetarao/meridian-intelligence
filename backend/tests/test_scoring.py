import pytest

from graph import graph_builder  # noqa: F401
from graph.narrative import classify, data_status, sentiment_label
from graph.nodes.orchestrator import (
    FRIENDLY_PAIRS, HOSTILE_PAIRS, apply_pair_limits, compute_stability_score,
    score_components,
)
from models.schemas import AgentError, GdeltResult, SentimentResult, TradeResult, UnVotingResult

ERR = AgentError(agent_name="x", error_message="x")


def gdelt(value):
    return GdeltResult(event_intensity_score=value, top_events=[], cameo_distribution={})


def un(trend):
    return UnVotingResult(alignment_score=None if trend is None else 50, alignment_trend=trend,
                          topic_breakdown={}, notable_divergences=[], years_of_data=10)


def trade(asymmetry, source="comtrade"):
    return TradeResult(trade_volume_usd=1e9, trade_balance_usd=0, dependency_asymmetry_score=asymmetry,
                       leverage_holder="BALANCED", critical_sectors=[], data_year=2025, data_source=source)


def sentiment(value):
    return SentimentResult(overall_sentiment=value, sentiment_by_domain={}, topic_salience=[], article_count=1)


def test_full_formula():
    # concern: conflict 80, decline (10+20)*2.5=75, dependency 20, sentiment 70
    score = compute_stability_score(gdelt(80), un(-10), trade(-0.2), sentiment(-0.4))
    assert score == round(100 - (0.35 * 80 + 0.25 * 75 + 0.25 * 20 + 0.15 * 70), 2)


@pytest.mark.parametrize("trend,concern", [(-40, 100), (-20, 100), (0, 50), (20, 0), (40, 0)])
def test_alignment_trend_is_clamped(trend, concern):
    assert score_components(ERR, un(trend), ERR, ERR)["un_voting"] == concern


@pytest.mark.parametrize("value,concern", [(-1, 100), (0, 50), (1, 0)])
def test_sentiment_scale(value, concern):
    assert score_components(ERR, ERR, ERR, sentiment(value))["sentiment"] == concern


VALUES = {"gdelt": (gdelt(80), 80, 0.35), "un_voting": (un(-10), 75, 0.25),
          "trade": (trade(0.2), 20, 0.25), "sentiment": (sentiment(-0.4), 70, 0.15)}


@pytest.mark.parametrize("present", [
    ("gdelt", "un_voting"), ("gdelt", "trade"), ("gdelt", "sentiment"), ("un_voting", "trade"),
    ("un_voting", "sentiment"), ("trade", "sentiment"), ("gdelt", "un_voting", "trade"),
    ("un_voting", "trade", "sentiment"),
])
def test_renormalisation(present):
    args = [VALUES[k][0] if k in present else ERR for k in VALUES]
    weight = sum(VALUES[k][2] for k in present)
    expected = round(100 - sum(VALUES[k][1] * VALUES[k][2] for k in present) / weight, 2)
    assert compute_stability_score(*args) == expected


@pytest.mark.parametrize("args", [
    (ERR, ERR, ERR, ERR), (None, None, None, None), (gdelt(80), ERR, ERR, ERR),
    (ERR, un(-5), ERR, ERR), (ERR, ERR, trade(0.1), ERR), (ERR, ERR, ERR, sentiment(0)),
    (gdelt(None), un(None), trade(None, "estimated"), sentiment(0)),
])
def test_fewer_than_two_dimensions_gives_no_score(args):
    assert compute_stability_score(*args) is None


@pytest.mark.parametrize("score,expected", [
    (0, "hostile"), (41.99, "hostile"), (42, "tense"), (64.99, "tense"),
    (65, "cooperative"), (100, "cooperative"), (None, None),
])
def test_classification_bands(score, expected):
    assert classify(score) == expected


@pytest.mark.parametrize("value,expected", [
    (0.1, "positive"), (0.09, "neutral"), (-0.1, "neutral"), (-0.11, "mildly negative"),
    (-0.2, "mildly negative"), (-0.21, "moderately negative"), (-0.35, "moderately negative"),
    (-0.36, "strongly negative"),
])
def test_sentiment_thresholds(value, expected):
    assert sentiment_label(value) == expected


def test_estimated_trade_is_not_live():
    status = data_status(gdelt(None), un(None), trade(None, "estimated"), ERR)
    assert status == {"gdelt": "unavailable", "un_voting": "unavailable",
                      "trade": "estimated", "sentiment": "unavailable"}


def test_no_pair_is_both_capped_and_floored():
    assert not set(HOSTILE_PAIRS) & set(FRIENDLY_PAIRS)
