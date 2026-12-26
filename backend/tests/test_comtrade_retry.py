import pandas as pd

from graph.nodes.trade_analyser import _compute_dependency_asymmetry
from services import comtrade_client


def _fake(monkeypatch, responses):
    calls = []

    def preview(**params):
        calls.append(params)
        return responses[min(len(calls), len(responses)) - 1]

    monkeypatch.setattr(comtrade_client.comtradeapicall, "previewFinalData", preview)
    monkeypatch.setattr(comtrade_client.time, "sleep", lambda seconds: None)
    return calls


def test_rejected_request_is_retried(monkeypatch):
    data = pd.DataFrame({"primaryValue": [5.0]})
    calls = _fake(monkeypatch, [None, data])
    assert comtrade_client._fetch_total_exports_sync("699", 2024) == 5.0
    assert len(calls) == 2


def test_gives_up_after_three_attempts(monkeypatch):
    calls = _fake(monkeypatch, [None])
    assert comtrade_client._preview() is None
    assert len(calls) == 3


def test_asymmetry_is_unavailable_without_totals():
    assert _compute_dependency_asymmetry(10, 5, 0, 100) is None
