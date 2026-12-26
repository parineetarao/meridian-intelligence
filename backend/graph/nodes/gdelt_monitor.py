import asyncio
import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.schemas import (
    GdeltResult, TrendDirection, EventRecord,
    WebSocketEvent, AgentError
)
from graph.state import GraphState
from services.gdelt_client import (
    fetch_gdelt_articles,
    compute_event_intensity,
    extract_top_events,
    get_top_articles,
    select_relevant,
    about_pair,
    classify_articles_by_tone,
)


# Fewer on-pair articles than this is too thin to score
MIN_SCORING_ARTICLES = 5


def compute_trend_from_articles(articles: list[dict]) -> str | None:
    if not articles or len(articles) < 10:
        return None  # too little data to call a trend
    # Order oldest -> newest explicitly; the API returns newest first
    ordered = sorted(articles, key=lambda a: a.get("seendate", ""))
    if ordered[0].get("seendate", "") == ordered[-1].get("seendate", ""):
        ordered = list(reversed(articles))
    tones = [a.get("computed_tone", 0) for a in ordered]
    third = len(tones) // 3
    early = tones[:third]
    late = tones[-third:]
    early_avg = sum(early) / len(early) if early else 0
    late_avg = sum(late) / len(late) if late else 0
    delta = late_avg - early_avg
    if delta < -1.5:
        return "escalating"
    elif delta > 1.5:
        return "de_escalating"
    return "stable"


async def gdelt_monitor_node(state: GraphState) -> dict:
    """
    Agent 1 — GDELT Conflict Monitor.
    Queries GDELT DOC 2.0 API for real-time global news events.
    No API key required. Updates every 15 minutes.
    """
    agent_name = "gdelt_monitor"
    queue      = state.get("websocket_queue")
    start_time = time.time()

    try:
        country_a = state["country_a"]
        country_b = state.get("country_b")

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_started",
                agent=agent_name,
                message=(
                    f"Querying GDELT for {country_a}"
                    f"{f' + {country_b}' if country_b else ''} "
                    f"events in past 60 days..."
                )
            ))

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_progress",
                agent=agent_name,
                message="Querying GDELT event stream..."
            ))

        articles = await fetch_gdelt_articles(country_a, country_b, timespan_days=60)


        if queue:
            await queue.put(WebSocketEvent(
                type="agent_progress",
                agent=agent_name,
                message=f"Retrieved {len(articles)} articles. Analysing tone and events..."
            ))

        stale_age = articles[0].get("stale_age_hours") if articles else None

        # Compute all metrics
        # Only articles about both countries may influence the score
        on_pair = about_pair(articles, country_a, country_b)
        scoring = on_pair if len(on_pair) >= MIN_SCORING_ARTICLES else []
        intensity        = compute_event_intensity(scoring)
        has_real_data = intensity is not None
        trend_str = compute_trend_from_articles(scoring)
        relevant, _      = select_relevant(articles, country_a, country_b)
        top_event_dicts  = extract_top_events(relevant, n=5)
        top_articles     = get_top_articles(articles, country_a, country_b)
        tone_signal      = classify_articles_by_tone(scoring)

        trend_map = {
            "escalating":    TrendDirection.ESCALATING,
            "stable":        TrendDirection.STABLE,
            "de_escalating": TrendDirection.DE_ESCALATING,
        }
        trend_direction = trend_map.get(trend_str)

        # Convert top event dicts to EventRecord objects
        top_events = []
        for ev in top_event_dicts:
            try:
                top_events.append(EventRecord(
                    date=ev["date"],
                    actor_a=ev["actor_a"],
                    actor_b=ev["actor_b"],
                    event_description=ev["event_description"],
                    goldstein_scale=ev["goldstein_scale"],
                    news_source=ev["news_source"],
                    country=ev["country"],
                ))
            except Exception:
                continue

        result = GdeltResult(
            event_intensity_score=intensity,
            trend_direction=trend_direction,
            top_events=top_events,
            cameo_distribution={},
            cameo_signal=tone_signal,
            top_articles=top_articles,
            data_period_days=60,
            stale_age_hours=stale_age,
            # when the articles were actually fetched, which may be a cache hit
            **({"query_timestamp": articles[0]["fetched_at"]}
               if articles and articles[0].get("fetched_at") else {}),
        )

        elapsed = round(time.time() - start_time, 1)

        if queue:
            payload = {
                "event_intensity_score": intensity,
                "trend_direction": trend_str,
                "cameo_signal": tone_signal,
                "top_articles": top_articles,
                "article_count": len(articles),
                "scoring_article_count": len(on_pair),
                "gdelt_has_data": has_real_data,
                "data_unavailable": top_articles.get("data_unavailable", False),
                "data_period_days": 60,
                "stale_age_hours": stale_age,
                "avg_tone": tone_signal.get("avg_tone"),
            }

            await queue.put(WebSocketEvent(
                type="agent_complete",
                agent=agent_name,
                message=(
                    f"GDELT complete. {len(articles)} articles. " +
                    (f"STALE: cached {stale_age}h ago. " if stale_age is not None else "") +
                    (f"Intensity: UNAVAILABLE ({len(on_pair)} on-pair articles, need {MIN_SCORING_ARTICLES})"
                     if not has_real_data
                     else f"Intensity: {intensity:.1f}/100 | Trend: {trend_str or 'UNAVAILABLE'}")
                ),
                payload=payload,
                elapsed_seconds=elapsed
            ))

        return {"gdelt_result": result}

    except Exception as e:
        error_text = str(e) or repr(e)
        error = AgentError(agent_name=agent_name, error_message=error_text)
        if queue:
            await queue.put(WebSocketEvent(
                type="agent_error",
                agent=agent_name,
                message=f"GDELT failed: {error_text}"
            ))
        return {"gdelt_result": error}