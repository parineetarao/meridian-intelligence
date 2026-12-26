"""What a small, ephemeral, public host needs: no local model, a committed data
file, a cache that survives a bad disk, restricted origins and keepalives."""
import asyncio
import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import main
from graph.nodes import un_voting
from services import gdelt_client as g
from services import sentiment_pipeline as sp

BACKEND = Path(__file__).resolve().parent.parent
SCORES = [{"label": "positive", "score": 0.1}, {"label": "neutral", "score": 0.2},
          {"label": "negative", "score": 0.7}]


def _api(monkeypatch, responder):
    """Routes the pipeline's HTTP client to `responder(request, batch)`."""
    calls = []

    def handle(request):
        calls.append(json.loads(request.content)["inputs"])
        return responder(request, calls[-1])

    real = httpx.Client
    monkeypatch.setattr(sp.httpx, "Client",
                        lambda **kw: real(transport=httpx.MockTransport(handle), **kw))
    monkeypatch.setattr(sp.time, "sleep", lambda s: None)
    monkeypatch.setenv("HF_TOKEN", "test-token")
    return calls


def test_texts_are_sent_in_batches(monkeypatch):
    def ok(request, batch):
        assert request.headers["authorization"] == "Bearer test-token"
        return httpx.Response(200, json=[SCORES] * len(batch))

    calls = _api(monkeypatch, ok)
    results, method = sp.run_sentiment([f"t{i}" for i in range(40)])
    assert method == "model" and len(results) == 40 and [len(c) for c in calls] == [16, 16, 8]
    assert sp.scores_to_float(results[0]) == -0.6


@pytest.mark.parametrize("status,attempts", [(429, 3), (503, 3), (401, 1)])
def test_api_failures_fall_back_to_the_lexicon(monkeypatch, status, attempts):
    calls = _api(monkeypatch, lambda request, batch: httpx.Response(status, json={"error": "x"}))
    results, method = sp.run_sentiment(["Peace agreement signed", "Missile attack kills two"])
    assert method == "lexicon" and len(calls) == attempts
    assert sp.scores_to_float(results[0]) > 0 > sp.scores_to_float(results[1])


def test_a_retry_can_succeed(monkeypatch):
    replies = iter([429, 200])
    _api(monkeypatch, lambda request, batch: httpx.Response(next(replies), json=[SCORES] * len(batch)))
    assert sp.run_sentiment(["a"])[1] == "model"


@pytest.mark.parametrize("body", [{"error": "loading"}, [SCORES], [[{"label": "LABEL_0", "score": 1}]] * 2])
def test_unexpected_responses_fall_back(monkeypatch, body):
    _api(monkeypatch, lambda request, batch: httpx.Response(200, json=body))
    assert sp.run_sentiment(["a", "b"])[1] == "lexicon"


def test_timeouts_fall_back(monkeypatch):
    def timeout(request, batch):
        raise httpx.ReadTimeout("slow", request=request)

    _api(monkeypatch, timeout)
    assert sp.run_sentiment(["a"])[1] == "lexicon"


def test_no_token_means_no_request(monkeypatch):
    calls = _api(monkeypatch, lambda request, batch: httpx.Response(200, json=[SCORES]))
    monkeypatch.delenv("HF_TOKEN")
    assert sp.run_sentiment(["a"])[1] == "lexicon" and calls == []


def test_no_local_ml_dependency():
    wanted = (BACKEND / "requirements.txt").read_text(encoding="utf-8").lower()
    for package in ("torch", "transformers", "sentencepiece", "protobuf"):
        assert f"{package}==" not in wanted


def test_committed_un_file_answers_without_the_csv():
    result, _ = un_voting._analyse("INDIA", "CHINA")
    assert 0 < result.alignment_score < 100 and result.data_through


def test_missing_un_file_is_reported_not_raised(monkeypatch):
    monkeypatch.setattr(un_voting, "_DATA_PATH", "does-not-exist.json")
    monkeypatch.setattr(un_voting, "_data", None)
    result, message = un_voting._analyse("INDIA", "CHINA")
    assert result.alignment_score is None and "missing" in message


def test_cache_works_from_memory_when_the_disk_cannot_be_written(monkeypatch, tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("")
    monkeypatch.setattr(g, "CACHE_DIR", blocker / "cache")
    g._write_cache("India", "China", 60, [{"title": "t"}])
    assert g._read_cache("China", "India", 60) == [{"title": "t"}]


def test_cache_starts_from_an_empty_directory(monkeypatch, tmp_path):
    monkeypatch.setattr(g, "CACHE_DIR", tmp_path / "not-there")
    assert g._read_cache("India", "China", 60) is None
    assert g._read_stale("India", "China", 60) == []


def test_memory_cache_is_bounded(monkeypatch, tmp_path):
    monkeypatch.setattr(g, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(g, "_memory", {})
    for i in range(g.MEMORY_CACHE_SIZE + 5):
        g._write_cache(f"A{i}", "B", 60, [])
    assert len(g._memory) == g.MEMORY_CACHE_SIZE


def test_health_and_ping():
    client = TestClient(main.app)
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/ping").status_code == 200


def test_cors_names_origins_and_has_no_wildcard():
    assert "*" not in main.ALLOWED_ORIGINS
    client = TestClient(main.app)
    site = "https://meridian-intelligence-eight.vercel.app"
    assert client.get("/health", headers={"Origin": site}).headers["access-control-allow-origin"] == site
    other = client.get("/health", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in other.headers


def test_websocket_refuses_other_origins():
    client = TestClient(main.app)
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/analyze", headers={"Origin": "https://evil.example"}) as ws:
            ws.receive_json()


def test_quiet_analysis_sends_keepalives(monkeypatch):
    async def quiet(data, queue):
        await asyncio.sleep(0.25)
        await queue.put(main.WebSocketEvent(type="error", message="done"))

    monkeypatch.setattr(main, "run_graph", quiet)
    monkeypatch.setattr(main, "KEEPALIVE_SECONDS", 0.05)
    seen = []
    origin = {"Origin": "http://localhost:5173"}
    with TestClient(main.app).websocket_connect("/ws/analyze", headers=origin) as ws:
        ws.send_json({"country_a": "India", "country_b": "China"})
        while not seen or seen[-1] != "error":
            seen.append(ws.receive_json()["type"])
    assert seen.count("keepalive") >= 2
