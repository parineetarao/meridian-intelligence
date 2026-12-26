import asyncio
import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


from models.schemas import SentimentResult, TopicRecord, WebSocketEvent, AgentError
from graph.state import GraphState
from services.news_client import fetch_news_articles
from services.sentiment_pipeline import run_sentiment, scores_to_float
from services.keywords import has_any
from services.gdelt_client import about_pair

from collections import defaultdict
import re

# Fewer relevant articles than this and the score is marked low-confidence
LOW_CONFIDENCE_BELOW = 10

_nlp = None  # spaCy not used — replaced with keyword extraction
print("[SentimentAgent] Using keyword-based topic extraction.")

# Domain keywords for sentiment breakdown by topic area
DOMAIN_KEYWORDS = {
    "economic":   ["trade", "tariff", "economy", "gdp", "export", "import",
                   "sanction", "investment", "finance", "market", "currency"],
    "military":   ["military", "army", "troops", "missile", "nuclear", "war",
                   "defence", "defense", "weapon", "soldier", "border", "attack"],
    "diplomatic": ["diplomat", "embassy", "minister", "president", "prime minister",
                   "summit", "agreement", "treaty", "talks", "negotiation", "un"],
}


# Common geopolitical topics and their keywords
TOPIC_KEYWORDS = {
    "Border & territory":    ["border", "boundary", "line of control", "territory", "territorial", "incursion"],
    "Trade relations":       ["trade", "tariff", "export", "import", "bilateral trade", "commerce"],
    "Military":              ["military", "troops", "army", "missile", "nuclear", "defence", "weapon"],
    "Diplomatic talks":      ["diplomat", "minister", "summit", "talks", "negotiation", "agreement"],
    "Economic cooperation":  ["investment", "infrastructure", "belt and road", "project", "economic"],
    "Energy":                ["oil", "gas", "energy", "pipeline", "fuel", "petroleum"],
    "Technology":            ["technology", "tech", "cyber", "digital", "telecom", "huawei"],
    "Sanctions":             ["sanction", "ban", "restrict", "block", "embargo"],
    "United Nations":        ["united nations", "un", "security council", "resolution", "vote"],
    "Human rights":          ["human rights", "minority", "refugee", "persecution", "freedom"],
}


def _extract_topics(articles: list[dict], top_n: int = 8) -> list[dict]:
    """
    Extracts topics from article titles using keyword matching.
    Groups articles by topic and returns top N by article count.
    Pure Python — no spaCy required.
    """
    topic_articles = defaultdict(list)

    for article in articles:
        title = (article.get("title") or "").lower()
        desc  = (article.get("description") or "").lower()
        text  = f"{title} {desc}"

        for topic, keywords in TOPIC_KEYWORDS.items():
            if has_any(text, keywords):
                topic_articles[topic].append(article)

    # Sort by article count descending
    sorted_topics = sorted(
        topic_articles.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )

    return [
        {"topic": topic, "articles": arts}
        for topic, arts in sorted_topics[:top_n]
        if len(arts) > 0
    ]


def _compute_domain_sentiment(articles, sentiment_scores):
    domain_scores = {domain: [] for domain in DOMAIN_KEYWORDS}

    for i, article in enumerate(articles):
        if i >= len(sentiment_scores):
            break
        score = sentiment_scores[i]

        title = (article.get("title") or "").lower()
        desc = (article.get("description") or "").lower()
        text = title + " " + desc

        for domain, keywords in DOMAIN_KEYWORDS.items():
            if has_any(text, keywords):
                domain_scores[domain].append(score)

    result = {}
    for domain, scores in domain_scores.items():
        if scores:
            avg = sum(scores) / len(scores)
            result[domain] = round(avg, 4)
        else:
            result[domain] = None  # no matching articles

    print(f"[Sentiment] Domain scores computed: {result}")
    print(f"[Sentiment] Total articles: {len(articles)}")
    print(f"[Sentiment] Sentiment scores sample: {sentiment_scores[:3]}")

    return result


def _domain_counts(articles: list[dict]) -> dict[str, int]:
    texts = [f"{a.get('title') or ''} {a.get('description') or ''}".lower() for a in articles]
    return {domain: sum(has_any(t, keywords) for t in texts)
            for domain, keywords in DOMAIN_KEYWORDS.items()}


def _compute_sentiment_velocity(
    articles: list[dict],
    sentiment_scores: list[float]
) -> float | None:
    """
    Computes sentiment velocity — 7-day average minus 23-day baseline.
    Negative velocity = things getting worse fast (early warning signal).
    """
    from datetime import datetime, timezone

    recent_scores  = []
    baseline_scores = []
    now = datetime.now(timezone.utc)

    for i, article in enumerate(articles):
        if i >= len(sentiment_scores):
            break

        pub_date_str = article.get("publishedAt", "")
        try:
            pub_date = datetime.fromisoformat(
                pub_date_str.replace("Z", "+00:00")
            )
            days_ago = (now - pub_date).days

            if days_ago <= 7:
                recent_scores.append(sentiment_scores[i])
            elif days_ago <= 30:
                baseline_scores.append(sentiment_scores[i])
        except Exception:
            continue

    if not recent_scores or not baseline_scores:
        return None

    recent_avg   = sum(recent_scores) / len(recent_scores)
    baseline_avg = sum(baseline_scores) / len(baseline_scores)

    return round(recent_avg - baseline_avg, 4)


async def sentiment_agent_node(state: GraphState) -> dict:
    """
    Agent 4 — Diplomatic Sentiment Analyser.
    Fetches news via NewsAPI, scores sentiment with XLM-RoBERTa through the
    Hugging Face API, and groups topics by keyword.
    """
    agent_name = "sentiment_analyser"
    queue      = state.get("websocket_queue")
    start_time = time.time()

    try:
        country_a = state["country_a"]
        country_b = state.get("country_b")

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_started",
                agent=agent_name,
                message=f"Fetching news articles for {country_a}..."
            ))

        # Fetch articles from NewsAPI
        articles = await fetch_news_articles(country_a, country_b)

        if not articles:
            raise ValueError(
                f"No articles found for '{country_a}'. "
                "Check NEWSAPI_KEY and query terms."
            )

        # Only articles naming both countries (title, description or URL) may influence the score
        fetched_count = len(articles)
        articles = about_pair(articles, country_a, country_b)
        if not articles:
            raise ValueError(f"None of the {fetched_count} articles fetched is about "
                             f"{'both countries' if country_b else country_a}.")

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_progress",
                agent=agent_name,
                message=(f"{len(articles)} of {fetched_count} articles passed the relevance filter. "
                         f"Scoring sentiment...")
            ))

        # Extract article texts for sentiment analysis
        texts = []
        for article in articles:
            title = article.get("title") or ""
            desc  = article.get("description") or ""
            texts.append(f"{title}. {desc}"[:512])

        # Run in a thread — the API client is blocking
        raw_results, method = await asyncio.to_thread(run_sentiment, texts)

        # Keep only the articles the model actually scored
        scored = [(a, scores_to_float(r)) for a, r in zip(articles, raw_results) if r]
        if not scored:
            raise ValueError("Sentiment model failed to score any article.")
        articles = [a for a, _ in scored]
        sentiment_scores = [s for _, s in scored]

        # Overall sentiment
        overall = round(sum(sentiment_scores) / len(sentiment_scores), 4)

        # Domain breakdown
        sentiment_by_domain = _compute_domain_sentiment(articles, sentiment_scores)

        # Velocity
        velocity = _compute_sentiment_velocity(articles, sentiment_scores)

        # Topic salience via spaCy
        topic_data = await asyncio.to_thread(_extract_topics, articles)

        topic_records = []
        for td in topic_data:
            topic_articles = td["articles"]
            topic_indices  = [
                articles.index(a)
                for a in topic_articles
                if a in articles
            ]
            topic_scores = [
                sentiment_scores[i]
                for i in topic_indices
                if i < len(sentiment_scores)
            ]
            topic_sentiment = (
                round(sum(topic_scores) / len(topic_scores), 4)
                if topic_scores else 0.0
            )
            salience = round(len(topic_articles) / len(articles), 4)

            topic_records.append(TopicRecord(
                topic=td["topic"],
                salience=salience,
                sentiment=topic_sentiment,
                article_count=len(topic_articles)
            ))

        # Sort by salience
        topic_records.sort(key=lambda x: x.salience, reverse=True)

        result = SentimentResult(
            overall_sentiment=overall,
            sentiment_by_domain=sentiment_by_domain,
            sentiment_velocity=velocity,
            topic_salience=topic_records[:8],
            article_count=len(articles),
            fetched_count=fetched_count,
            low_confidence=len(articles) < LOW_CONFIDENCE_BELOW,
            domain_counts=_domain_counts(articles),
            method=method,
        )

        elapsed = round(time.time() - start_time, 1)

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_complete",
                agent=agent_name,
                message=(
                    f"Sentiment complete. {len(articles)} of {fetched_count} articles relevant"
                    + (" (LOW CONFIDENCE). " if result.low_confidence else ". ")
                    + ("Keyword lexicon used, model API unavailable. " if method == "lexicon" else "") +
                    f"Overall: {overall:+.3f} | Velocity: "
                    + ("UNAVAILABLE" if velocity is None else f"{velocity:+.3f}")
                ),
                payload=result.model_dump(),
                elapsed_seconds=elapsed
            ))

        return {"sentiment_result": result}

    except Exception as e:
        error = AgentError(agent_name=agent_name, error_message=str(e))
        if queue:
            await queue.put(WebSocketEvent(
                type="agent_error",
                agent=agent_name,
                message=f"Sentiment analysis failed: {str(e)}"
            ))
        return {"sentiment_result": error}