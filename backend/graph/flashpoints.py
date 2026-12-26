"""
Turns the narrative's flashpoints into ones that only claim what the data backs:
credit goes to agents that returned real data, and a headline is linked only
when it shares words with the flashpoint, never to two flashpoints.
"""

import re

from graph.narrative import AGENT_SOURCES
from models.schemas import Flashpoint, GdeltResult
from services.countries import replace_mentions

# Words too common in this subject to show that a headline is about a flashpoint
_COMMON = {
    "the", "and", "for", "with", "from", "that", "this", "into", "over", "after", "will", "could",
    "would", "about", "their", "more", "new", "may", "has", "are", "its", "amid", "says", "said",
    "bilateral", "relations", "government", "country", "countries", "potential", "increase",
    "increased", "further", "risk", "risks", "escalation", "tension", "tensions",
}
MIN_SHARED_WORDS = 2
MAX_LINKS = 2
# Template words the model sometimes copies instead of writing an indicator
_PLACEHOLDER = re.compile(r"(?:key[ _])?(?:signal|indicator|trigger|text|example)s?(?:[ _]?\d+)?|\.+|n/?a", re.I)


def headlines(gdelt) -> list[tuple[str, str]]:
    """Distinct (title, url) pairs the conflict monitor found about this pair."""
    if not isinstance(gdelt, GdeltResult):
        return []
    top = gdelt.top_articles
    found = [(e.event_description, e.news_source) for e in gdelt.top_events]
    for key in ("most_negative", "most_positive", "related"):
        found += [(a["title"], a["url"]) for a in top.get(key, [])]
    return list({url: (title, url) for title, url in found if url.startswith("http")}.values())


def _words(text: str, country_a: str, country_b: str | None) -> set[str]:
    # Every headline names the pair, so the country names prove nothing
    for country in (country_a, country_b):
        text = replace_mentions(text, country, " ")
    return {w[:6] for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in _COMMON}


def _strings(value) -> list[str]:
    if not isinstance(value, list):
        return []
    return [text for text in (str(item).strip() for item in value if item is not None) if text]


def shares_words(text: str, line: str, country_a: str, country_b: str | None) -> bool:
    """Whether a cited line is really about the same thing as the text."""
    return len(_words(text, country_a, country_b) & _words(line, country_a, country_b)) >= MIN_SHARED_WORDS


def build_flashpoints(items, status: dict, articles: list[tuple[str, str]],
                      country_a: str, country_b: str | None) -> list[Flashpoint]:
    flashpoints, used = [], set()
    for fp in (items if isinstance(items, list) else [])[:4]:
        try:
            title = str(fp.get("title") or "Untitled")
            description = str(fp.get("description") or "")
            indicators = [i for i in _strings(fp.get("key_indicators")) if not _PLACEHOLDER.fullmatch(i)]
            words = _words(" ".join([title, description, *indicators]), country_a, country_b)

            links = []
            for headline, url in articles:
                if url in used or len(links) == MAX_LINKS:
                    continue
                if len(words & _words(headline, country_a, country_b)) >= MIN_SHARED_WORDS:
                    links.append(url)

            driving = [d for d in _strings(fp.get("driving_agents"))
                       if status.get(AGENT_SOURCES.get(d)) in ("live", "stale")]
            # A linked headline is real conflict-monitor data even without an intensity score
            if links and "gdelt_monitor" not in driving:
                driving.append("gdelt_monitor")
            driving = list(dict.fromkeys(driving))
            if not driving:
                continue          # nothing backs it
            used.update(links)

            flashpoints.append(Flashpoint(
                title=title,
                description=description,
                escalation_risk=str(fp.get("escalation_risk") or "low").lower(),
                driving_agents=driving,
                sources=links,
                key_indicators=indicators,
                confidence="high" if len(driving) >= 3 else "medium" if len(driving) == 2 else "low",
            ))
        except Exception as e:
            print(f"[Orchestrator] Dropped a malformed flashpoint: {e}")
    return flashpoints
