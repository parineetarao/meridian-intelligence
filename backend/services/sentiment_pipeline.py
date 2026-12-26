"""
Sentiment scoring with cardiffnlp/twitter-xlm-roberta-base-sentiment through the
Hugging Face Inference API, so no model is held in memory. If the API cannot be
used, a keyword lexicon scores the same texts so the agent still returns data.

Both return, per text, [{"label": "positive"|"neutral"|"negative", "score": p}].
"""

import os
import time

import httpx
from dotenv import load_dotenv

from services.keywords import has_keyword

load_dotenv()

MODEL = "cardiffnlp/twitter-xlm-roberta-base-sentiment"
API_URL = f"https://router.huggingface.co/hf-inference/models/{MODEL}"
BATCH_SIZE = 16
ATTEMPTS = 3
REQUEST_TIMEOUT = 20.0
TOTAL_TIME_CAP = 45.0     # seconds for all batches of one analysis
LABELS = {"positive", "neutral", "negative"}

POSITIVE = [
    "agreement", "agree*", "deal", "partnership", "cooperat*", "peace", "ceasefire", "truce",
    "welcome*", "boost*", "strengthen*", "support*", "progress", "talks", "ally", "allies",
    "invest*", "growth", "improv*", "resum*", "normalis*", "normaliz*", "friendship", "success*",
]
NEGATIVE = [
    "war", "attack*", "kill*", "dead", "died", "strike*", "missile*", "bomb*", "clash*",
    "conflict", "crisis", "tension*", "sanction*", "tariff*", "threat*", "warn*", "accus*",
    "condemn*", "dispute*", "reject*", "protest*", "ban", "invasion", "troops", "violat*",
    "retaliat*", "collapse*", "fear*", "concern*",
]


def _request_batch(client: httpx.Client, batch: list[str], deadline: float) -> list:
    """One batch, retried on rate limits and server errors. Raises when it gives up."""
    last_error = "out of time"
    for attempt in range(ATTEMPTS):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            response = client.post(API_URL, json={"inputs": batch, "parameters": {"top_k": 3}},
                                   timeout=min(REQUEST_TIMEOUT, remaining))
            if response.status_code == 200:
                results = response.json()
                if (isinstance(results, list) and len(results) == len(batch) and all(
                        isinstance(r, list) and r and {str(i.get("label", "")).lower() for i in r} <= LABELS
                        for r in results)):
                    return results
                raise RuntimeError("unexpected response shape")
            last_error = f"HTTP {response.status_code}"
            if response.status_code != 429 and response.status_code < 500:
                break              # a bad token or request will not fix itself
        except (httpx.HTTPError, ValueError) as e:
            last_error = f"{type(e).__name__}: {e}"
        wait = 2.0 * (attempt + 1)
        if attempt + 1 < ATTEMPTS and time.monotonic() + wait < deadline:
            time.sleep(wait)
    raise RuntimeError(last_error)


def lexicon_scores(text: str) -> list[dict]:
    positive = sum(has_keyword(text, word) for word in POSITIVE)
    negative = sum(has_keyword(text, word) for word in NEGATIVE)
    total = positive + negative + 2       # so one keyword alone never reads as certain
    return [
        {"label": "positive", "score": positive / total},
        {"label": "negative", "score": negative / total},
        {"label": "neutral", "score": 2 / total},
    ]


def run_sentiment(texts: list[str]) -> tuple[list[list[dict]], str]:
    """(scores per text, "model" or "lexicon"). Blocking: call through asyncio.to_thread."""
    if not texts:
        return [], "model"
    token = os.getenv("HF_TOKEN", "").strip()
    if token:
        deadline = time.monotonic() + TOTAL_TIME_CAP
        headers = {"Authorization": f"Bearer {token}", "x-wait-for-model": "true"}
        try:
            with httpx.Client(headers=headers) as client:
                results = []
                for start in range(0, len(texts), BATCH_SIZE):
                    results += _request_batch(client, texts[start:start + BATCH_SIZE], deadline)
            return results, "model"
        except Exception as e:
            print(f"[Sentiment] Inference API failed ({e}); using the lexicon")
    else:
        print("[Sentiment] HF_TOKEN is not set; using the lexicon")
    # All or nothing: mixing two scorers would make the average meaningless
    return [lexicon_scores(text) for text in texts], "lexicon"


def scores_to_float(label_scores: list[dict]) -> float:
    """Converts label scores to a single float -1 to +1: positive minus negative."""
    score_map = {item["label"].lower(): item["score"] for item in label_scores}
    return round(score_map.get("positive", 0.0) - score_map.get("negative", 0.0), 4)
