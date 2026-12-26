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
    classify_articles_by_tone,
    score_title,
)


def compute_trend_from_articles(articles: list[dict]) -> str:
    if not articles or len(articles) < 10:
        return "stable"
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


def compute_cameo_signal(cameo_distribution: dict) -> dict:
    if not cameo_distribution:
        return {
            "conflict_ratio": 0.0,
            "cooperation_ratio": 0.0,
            "violence_ratio": 0.0,
            "signal": "NO_DATA",
            "total_events": 0
        }

    cooperative_prefixes = {1, 2, 3, 4, 5, 6, 7, 8}
    conflict_prefixes = {10, 11, 12, 13, 14, 15, 16, 17}
    violence_prefixes = {18, 19, 20}

    total = 0
    cooperative = 0
    conflict = 0
    violence = 0

    for raw_code, count in cameo_distribution.items():
        try:
            # GDELT codes can be "010", "0251", "14" etc
            # Take first 2 numeric digits
            digits = str(raw_code).lstrip('0') or '0'
            # Get first 1-2 digit prefix
            prefix = int(str(digits)[:2]) if len(digits) >= 2 else int(digits)
        except (ValueError, TypeError):
            continue

        count_int = int(count) if count else 0
        total += count_int

        if prefix in cooperative_prefixes:
            cooperative += count_int
        elif prefix in violence_prefixes:
            violence += count_int
            conflict += count_int
        elif prefix in conflict_prefixes:
            conflict += count_int

    if total == 0:
        return {
            "conflict_ratio": 0.0,
            "cooperation_ratio": 0.0,
            "violence_ratio": 0.0,
            "signal": "NO_DATA",
            "total_events": 0
        }

    conflict_ratio = round(conflict / total, 3)
    cooperation_ratio = round(cooperative / total, 3)
    violence_ratio = round(violence / total, 3)
    neutral_ratio = round(1 - conflict_ratio - cooperation_ratio, 3)

    if violence_ratio > 0.12:
        signal = "ACTIVE_HOSTILITY"
    elif conflict_ratio > 0.45:
        signal = "ELEVATED_TENSION"
    elif conflict_ratio > 0.25:
        signal = "MODERATE_TENSION"
    elif cooperation_ratio > 0.45:
        signal = "COOPERATIVE"
    else:
        signal = "MIXED"

    print(f"[GDELT] CAMEO sample keys: {list(cameo_distribution.keys())[:5]}")
    print(
        f"[GDELT] CAMEO signal: {signal} | conflict: {conflict_ratio} | "
        f"coop: {cooperation_ratio}"
    )

    return {
        "conflict_ratio": conflict_ratio,
        "cooperation_ratio": cooperation_ratio,
        "violence_ratio": violence_ratio,
        "neutral_ratio": max(0, neutral_ratio),
        "signal": signal,
        "total_events": total
    }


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

        # Compute all metrics
        intensity        = compute_event_intensity(articles)
        has_real_data = len(articles) > 0
        if not has_real_data:
            intensity = -1.0
        trend_str = compute_trend_from_articles(articles)
        top_event_dicts  = extract_top_events(articles, n=5)
        top_articles     = get_top_articles(articles)
        tone_signal      = classify_articles_by_tone(articles)

        trend_map = {
            "escalating":    TrendDirection.ESCALATING,
            "stable":        TrendDirection.STABLE,
            "de_escalating": TrendDirection.DE_ESCALATING,
        }
        trend_direction = trend_map.get(trend_str, TrendDirection.STABLE)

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

        # Pad to at least 1 event if GDELT returned nothing
        if not top_events:
            top_events.append(EventRecord(
                date="Unknown",
                actor_a=country_a,
                actor_b=country_b or "Unknown",
                event_description="No significant events found in GDELT for this period.",
                goldstein_scale=0.0,
                news_source="",
                country=country_a,
            ))

        result = GdeltResult(
            event_intensity_score=max(0.0, intensity),
            trend_direction=trend_direction,
            top_events=top_events,
            cameo_distribution={},
            cameo_signal=tone_signal,
            top_articles=top_articles,
            data_period_days=60
        )

        elapsed = round(time.time() - start_time, 1)

        if queue:
            payload = {
                "event_intensity_score": intensity,
                "trend_direction": trend_str,
                "cameo_signal": tone_signal,
                "top_articles": top_articles,
                "article_count": len(articles),
                "gdelt_has_data": has_real_data,
                "data_unavailable": top_articles.get("data_unavailable", False),
                "data_period_days": 60,
                "avg_tone": tone_signal.get("avg_tone", 0),
            }

            await queue.put(WebSocketEvent(
                type="agent_complete",
                agent=agent_name,
                message=(
                    f"GDELT complete. {len(articles)} articles. " +
                    ("Intensity: UNAVAILABLE (API returned no data)"
                     if not has_real_data
                     else f"Intensity: {intensity:.1f}/100 | Trend: {trend_str}")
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