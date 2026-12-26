"""
Facts and deterministic wording derived from agent data.

Used by the LLM prompt, the fallback brief and the brief validator, so all
three describe the same numbers the same way.
"""

from models.schemas import (
    GdeltResult, UnVotingResult, TradeResult, SentimentResult,
)
from services.countries import normalize, query_name

AGENT_SOURCES = {
    "gdelt_monitor": "gdelt",
    "un_voting": "un_voting",
    "trade_analyser": "trade",
    "sentiment_analyser": "sentiment",
}


def classify(score: float | None) -> str | None:
    if score is None:
        return None
    if score >= 65:
        return "cooperative"
    if score >= 42:
        return "tense"
    return "hostile"


def sentiment_label(value: float | None) -> str | None:
    if value is None:
        return None
    if value >= 0.10:
        return "positive"
    if value >= -0.10:
        return "neutral"
    if value >= -0.20:
        return "mildly negative"
    if value >= -0.35:
        return "moderately negative"
    return "strongly negative"


def format_usd(value: float) -> str:
    for size, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M")):
        if abs(value) >= size:
            return f"${value / size:.1f}{suffix}"
    return f"${value:,.0f}"


def data_status(gdelt, un, trade, sentiment) -> dict[str, str]:
    """'live', 'estimated' or 'unavailable' for each source."""
    status = {
        "gdelt": isinstance(gdelt, GdeltResult) and gdelt.event_intensity_score is not None,
        "un_voting": isinstance(un, UnVotingResult) and un.alignment_score is not None,
        "trade": isinstance(trade, TradeResult),
        "sentiment": isinstance(sentiment, SentimentResult),
    }
    status = {k: "live" if v else "unavailable" for k, v in status.items()}
    if status["trade"] == "live" and trade.data_source == "estimated":
        status["trade"] = "estimated"
    return status


def build_facts(country_a, country_b, score, gdelt, un, trade, sentiment, adjusted=None) -> dict:
    """`score` is the computed score; `adjusted` is set only if a cap or floor changes it."""
    status = data_status(gdelt, un, trade, sentiment)
    has = {k: v != "unavailable" for k, v in status.items()}
    leverage = trade.leverage_holder if has["trade"] else None
    if leverage and leverage != "BALANCED":
        leverage = normalize(leverage)
    return {
        "country_a": normalize(country_a),
        "country_b": normalize(country_b),
        "name_a": query_name(country_a),
        "name_b": query_name(country_b) if country_b else None,
        "score": score,
        "adjusted_score": adjusted,
        "quality": classify(score if adjusted is None else adjusted),
        "status": status,
        "intensity": gdelt.event_intensity_score if has["gdelt"] else None,
        "conflict_trend": (gdelt.trend_direction.value
                           if has["gdelt"] and gdelt.trend_direction else None),
        "alignment": un.alignment_score if has["un_voting"] else None,
        "alignment_trend": un.alignment_trend if has["un_voting"] else None,
        "trade_volume": trade.trade_volume_usd if has["trade"] else None,
        "trade_balance": trade.trade_balance_usd if has["trade"] else None,
        "asymmetry": trade.dependency_asymmetry_score if has["trade"] else None,
        "leverage": leverage,
        "sectors": trade.critical_sectors[:4] if has["trade"] else [],
        "sentiment": sentiment.overall_sentiment if has["sentiment"] else None,
        "domains": sentiment.sentiment_by_domain if has["sentiment"] else {},
        "velocity": sentiment.sentiment_velocity if has["sentiment"] else None,
        "sentiment_articles": sentiment.article_count if has["sentiment"] else 0,
        "sentiment_low": sentiment.low_confidence if has["sentiment"] else False,
    }


# ── Deterministic sentences ───────────────────────────────────────────────────

def pair_label(f: dict) -> str:
    return f"{f['name_a']}-{f['name_b']}" if f["name_b"] else f["name_a"]


SOURCE_NAMES = {
    "gdelt": "conflict monitoring",
    "un_voting": "UN voting",
    "trade": "trade dependency",
    "sentiment": "media sentiment",
}


def classification_sentence(f: dict) -> str:
    if f["score"] is None:
        missing = f.get("unscored") or [k for k, v in f["status"].items() if v != "live"]
        names = ", ".join(SOURCE_NAMES[k] for k in missing) or "none"
        return (f"Insufficient data for a {pair_label(f)} stability score, which needs "
                f"at least two sources; unavailable for scoring: {names}.")
    text = f"The {pair_label(f)} relationship scores {f['score']:.0f}/100 on the stability index"
    if f.get("adjusted_score") is not None:
        text += (f"; an analyst adjustment sets it to {f['adjusted_score']:.0f}/100 "
                 f"(computed {f['score']:.0f})")
    return f"{text} and is classified {f['quality'].upper()}."


def trade_sentence(f: dict) -> str:
    if f["trade_volume"] is None:
        return "Bilateral trade data was unavailable."
    estimated = "Estimated bilateral" if f["status"]["trade"] == "estimated" else "Bilateral"
    if f["leverage"] in (None, "BALANCED"):
        leverage = "with balanced economic leverage"
    else:
        leverage = f"and {query_name(f['leverage'])} holds the economic leverage"
    return f"{estimated} trade is {format_usd(f['trade_volume'])}, {leverage}."


def un_sentence(f: dict) -> str:
    if f["alignment"] is None:
        return "UN voting data was unavailable."
    text = f"UN General Assembly voting alignment is {f['alignment']:.1f}%"
    if f["alignment_trend"] is not None:
        text += f", a change of {f['alignment_trend']:+.1f} points over five years"
    return text + "."


def sentiment_sentence(f: dict) -> str:
    if f["sentiment"] is None:
        return "Media sentiment data was unavailable."
    caveat = (f", low confidence on {f['sentiment_articles']} relevant articles"
              if f.get("sentiment_low") else "")
    return (f"Media sentiment is {sentiment_label(f['sentiment'])} "
            f"({f['sentiment']:+.2f}{caveat}).")


def template_brief(f: dict) -> dict:
    """A brief made only from the data, used when the LLM is unavailable."""
    return {
        "executive_summary": " ".join([
            classification_sentence(f), trade_sentence(f), un_sentence(f),
            sentiment_sentence(f),
            "Narrative analysis was unavailable, so this summary comes directly from the source data.",
        ]),
        "top_flashpoints": [],
        "economic_leverage_analysis": trade_sentence(f),
        "diplomatic_tone_trajectory": f"{un_sentence(f)} {sentiment_sentence(f)}",
        "escalation_probability_90d": None,
        "escalation_signals": [],
        "de_escalation_signals": [],
    }
