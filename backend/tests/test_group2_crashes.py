import asyncio

import pytest

from graph import graph_builder  # noqa: F401  (resolves import order)
from graph.nodes import trade_analyser
from graph.nodes.gdelt_monitor import compute_trend_from_articles
from graph.nodes.orchestrator import apply_pair_limits
from models.schemas import TradeResult
from services.gdelt_client import score_title
from services.keywords import has_keyword


def _articles(newest_tone, oldest_tone):
    newest = [{"computed_tone": newest_tone, "seendate": f"202612{d:02d}"} for d in range(20, 10, -1)]
    middle = [{"computed_tone": 0, "seendate": "20261105"}] * 10
    oldest = [{"computed_tone": oldest_tone, "seendate": "20261001"}] * 10
    return newest + middle + oldest


def test_trend_direction_reads_newest_first_input():
    assert compute_trend_from_articles(_articles(-6, 0)) == "escalating"
    assert compute_trend_from_articles(_articles(0, -6)) == "de_escalating"


def test_no_substring_hits():
    assert score_title("Software firm wins award") == 0
    assert score_title("She said it was really nice") == 0
    assert not has_keyword("a place in the black market", "lac")
    assert not has_keyword("under the fund", "un")
    assert has_keyword("Sanctions escalating", "sanction")
    assert has_keyword("Sanctions escalating", "escalat*")


def test_uk_pairs_are_capped_and_floored():
    assert apply_pair_limits(90, "UK", "RUSSIA") == 38.0
    assert apply_pair_limits(10, "USA", "Britain") == 80.0


@pytest.mark.parametrize("a,b", [("FRANCE", "GERMANY"), ("GERMANY", "FRANCE")])
def test_trade_fallback(monkeypatch, a, b):
    async def nothing(*args):
        return None

    async def zero(*args):
        return 0.0

    monkeypatch.setattr(trade_analyser, "fetch_bilateral_trade", nothing)
    monkeypatch.setattr(trade_analyser, "fetch_sector_breakdown", nothing)
    monkeypatch.setattr(trade_analyser, "fetch_total_trade", zero)

    out = asyncio.run(trade_analyser.trade_analyser_node(
        {"country_a": a, "country_b": b, "websocket_queue": None}))
    assert list(out) == ["trade_result"]
    result = out["trade_result"]
    assert isinstance(result, TradeResult)
    assert result.data_source == "estimated"
    assert result.dependency_asymmetry_score is None
