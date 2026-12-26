"""
Builds the brief from agent data. Every factual statement is a template filled
from a payload, and every flashpoint and signal is built from one evidence item.
The model only adds a short paragraph that may use no new words, and picks
headlines to quote.
"""

import re

from graph.narrative import classification_sentence, format_usd, sentiment_label, SOURCE_NAMES
from models.schemas import Flashpoint, GdeltResult, UnVotingResult
from services.countries import find_countries, mentions, pair, query_name
from services.gdelt_client import SEVERE, score_title
from services.keywords import has_any

# ── 1. Verified statements ────────────────────────────────────────────────────

DOMAINS = ("economic", "military", "diplomatic")


def trade_statements(f: dict) -> list[str]:
    if f["trade_volume"] is None:
        return []
    estimated = f["status"]["trade"] == "estimated"
    lines = [f"{'Estimated bilateral' if estimated else 'Bilateral'} trade is "
             f"{format_usd(f['trade_volume'])}."]
    balance = f["trade_balance"]
    if balance:
        side = "surplus" if balance > 0 else "deficit"
        prefix = "On estimates, " if estimated else ""
        lines.append(f"{prefix}{f['name_a']} runs a goods trade {side} of "
                     f"{format_usd(abs(balance))} with {f['name_b']}.")
    if f["leverage"] in (None, "BALANCED"):
        lines.append("Economic leverage is balanced.")
    else:
        lines.append(f"{query_name(f['leverage'])} holds the economic leverage.")
    return lines


def un_statements(f: dict) -> list[str]:
    if f["alignment"] is None:
        return []
    text = f"UN General Assembly voting alignment is {f['alignment']:.1f}%"
    trend = f["alignment_trend"]
    if trend is not None:
        change = "unchanged" if round(trend, 1) == 0 else \
            f"{'up' if trend > 0 else 'down'} {abs(trend):.1f} points"
        text += f", {change} over five years"
    return [text + "."]


def sentiment_statements(f: dict) -> list[str]:
    if f["sentiment"] is None:
        return []
    lines = [f"Media sentiment is {sentiment_label(f['sentiment'])} overall ({f['sentiment']:+.2f})."]
    for domain in DOMAINS:
        value = f["domains"].get(domain)
        if value is None:
            lines.append(f"{domain.title()} sentiment is unavailable: no {domain} coverage was found.")
        else:
            lines.append(f"{domain.title()} sentiment is {sentiment_label(value)} ({value:+.2f}).")
    if f.get("sentiment_low"):
        lines.append(f"Media sentiment is low confidence: only {f['sentiment_articles']} "
                     f"relevant articles were found.")
    return lines


def availability_statements(f: dict) -> list[str]:
    lines = []
    missing = [SOURCE_NAMES[k] for k, v in f["status"].items() if v == "unavailable"]
    if missing:
        lines.append(f"Unavailable for this brief: {', '.join(missing)}.")
    if f["status"]["gdelt"] == "stale":
        lines.append("Conflict monitoring results are stale, from an earlier cached query.")
    return lines


def conflict_statements(f: dict) -> list[str]:
    # 45-55 is baseline noise and is not cited
    if f["intensity"] is None or 45 <= f["intensity"] <= 55:
        return []
    return [f"Headline-based conflict intensity is {f['intensity']:.0f}/100."]


def summary_statements(f: dict) -> list[str]:
    return [classification_sentence(f), *availability_statements(f), *trade_statements(f),
            *un_statements(f), *conflict_statements(f), *sentiment_statements(f)]


# ── 2. The model's paragraph ──────────────────────────────────────────────────

# Words that join facts together without adding any
CONNECTIVE = """
a an and the this that these those of on in to for with by as at from but while although though
yet however also both together alongside between across over under its their it they is are be
being remains stays shows show suggests suggest indicates indicate points point reflects reflect
combines combine sits sit leaves leave gives give picture overall relationship relations ties
pair two countries side sides economic economy diplomatic diplomacy political media trade
military coverage voting data profile position footing dimension dimensions area areas taken
same time where which whereas even so more less than one other each another here there
""".split()
# Stated only by the templates, so the paragraph cannot contradict them
_TEMPLATE_ONLY = {"positive", "negative", "neutral", "mildly", "moderately", "strongly",
                  "no", "not", "never", "neither", "nor", "without"}
_WORD = re.compile(r"[a-z]+(?:[-'’][a-z]+)*")


def _words(text: str) -> list[str]:
    return [re.sub(r"['’]s?$", "", w) for w in _WORD.findall(text.lower())]


def allowed_words(f: dict, statements: list[str]) -> set[str]:
    names = set(_words(f"{f['name_a']} {f['name_b'] or ''}"))
    return (set(CONNECTIVE) | {w for s in statements for w in _words(s)}) - names - _TEMPLATE_ONLY


def paragraph_problems(text: str, allowed: set[str]) -> list[str]:
    """Why the model's paragraph cannot be shown. Empty means it can."""
    problems = []
    if re.search(r"\d", text):
        problems.append("contains a number")
    if find_countries(text):
        problems.append("names a country; say 'the two countries'")
    extra = sorted(set(_words(text)) - allowed)
    if extra and not find_countries(text):
        problems.append(f"uses words that are not in the facts: {', '.join(extra)}")
    return problems


# ── 3 and 4. Evidence items ───────────────────────────────────────────────────

# Which KNOWN_CONTEXTS sentences describe a risk and which a stabiliser, by how they start
CONTEXT_TAGS = {
    pair("north korea", "usa"): (["No diplomatic relations", "North Korea has an active",
                                  "Maximum US sanctions", "The Korean War never"], []),
    pair("russia", "ukraine"): (["Russia launched", "Western sanctions", "This is an active"], []),
    pair("israel", "iran"): (["No diplomatic relations", "Iran's Supreme Leader", "Iran arms",
                              "In April 2024", "Israel has repeatedly", "Iran has enriched"], []),
    pair("brazil", "argentina"): (["Political differences"],
                                  ["The two largest economies", "No military rivalry"]),
    pair("france", "germany"): (["Friction points"],
                                ["Founding axis", "The Aachen Treaty", "No border disputes"]),
    pair("north korea", "south korea"): (["Technically at war", "North Korea regularly",
                                          "The DMZ", "North Korea demolished", "UNSC"], []),
    pair("cuba", "usa"): (["US embargo", "The USA designates"], []),
    pair("india", "pakistan"): (["Nuclear-armed rivals", "Ongoing Kashmir"], []),
    pair("india", "china"): (["Ongoing border dispute", "The 2020 Galwan", "Economic rivalry"], []),
    pair("usa", "iran"): (["No diplomatic relations", "Maximum sanctions", "The US killed",
                           "Proxy conflicts"], []),
    pair("china", "taiwan"): (["China claims", "Regular PLA", "Intelligence agencies"], []),
    pair("saudi arabia", "iran"): (["Regional rivals", "Relations ruptured"], []),
    pair("usa", "canada"): ([], ["Close allies", "NATO partners"]),
    pair("greece", "turkey"): (["Aegean territorial"], []),
    pair("russia", "china"): ([], ["Strategic partnership", "China is Russia"]),
    pair("usa", "saudi arabia"): (["Friction"], ["Built on", "The USA is"]),
    pair("nigeria", "south africa"): (["Tensions"], ["Africa's two largest"]),
    pair("iran", "russia"): ([], ["Strategic partners"]),
}


def context_sentences(context: str) -> list[str]:
    text = context.replace("KNOWN CONTEXT:", "").strip()
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def headline_pool(gdelt, country_a: str, country_b: str | None) -> list[dict]:
    """Headlines whose own title names both countries, so a quote stands alone."""
    if not isinstance(gdelt, GdeltResult):
        return []
    found = [(a["title"], a["url"]) for key in ("most_negative", "most_positive", "related")
             for a in gdelt.top_articles.get(key, [])]
    found += [(e.event_description, e.news_source) for e in gdelt.top_events]
    pool, seen = [], []
    for title, url in found:
        words = set(_words(title))
        if not all(mentions(title, c) for c in (country_a, country_b) if c):
            continue
        if any(len(words & other) >= 0.6 * min(len(words), len(other)) for other in seen):
            continue          # the same story reworded
        seen.append(words)
        pool.append({"title": title, "url": url, "tone": score_title(title)})
    return pool


def evidence_items(country_a, country_b, context: str, gdelt, un) -> tuple[list[dict], list[dict]]:
    """(risks, stabilisers). Each item is one headline, context line or UN vote."""
    pool = headline_pool(gdelt, country_a, country_b)
    bad = sorted((h for h in pool if h["tone"] < 0), key=lambda h: h["tone"])
    good = sorted((h for h in pool if h["tone"] > 0), key=lambda h: -h["tone"])

    def headline(h):
        return {"type": "headline", "text": h["title"], "url": h["url"],
                "level": "high" if has_any(h["title"], SEVERE) else "medium"}

    def line(text, level):
        return {"type": "context", "text": text, "url": None, "level": level}

    risk_starts, stable_starts = CONTEXT_TAGS.get(pair(country_a, country_b), ([], []))
    sentences = context_sentences(context)
    risk_lines = [line(s, "medium") for s in sentences if s.startswith(tuple(risk_starts))]
    stable_lines = [line(s, "low") for s in sentences if s.startswith(tuple(stable_starts))]

    votes = []
    if isinstance(un, UnVotingResult):
        votes = [{"type": "un_divergence", "text": t, "url": None, "level": "low"}
                 for t in dict.fromkeys(un.notable_divergences)]

    risks = [headline(h) for h in bad[:2]] + risk_lines[:2] + votes[:1]
    stabilisers = [headline(h) for h in good[:2]] + stable_lines[:2]
    return risks, stabilisers


_LABEL = {"headline": "Headline", "context": "Background", "un_divergence": "UN vote split"}
_TITLE = {"headline": "Reported headline", "context": "Standing background issue",
          "un_divergence": "UN voting divergence"}
_CREDIT = {"headline": ["gdelt_monitor"], "un_divergence": ["un_voting"], "context": []}


def signal_text(item: dict) -> str:
    return f'{_LABEL[item["type"]]}: "{item["text"]}"'


def flashpoints_from(risks: list[dict]) -> list[Flashpoint]:
    """Credit and confidence follow from the evidence type; nothing is claimed by the model."""
    return [Flashpoint(
        title=_TITLE[item["type"]],
        description=signal_text(item),
        escalation_risk=item["level"],
        driving_agents=_CREDIT[item["type"]],
        sources=[item["url"]] if item["url"] else [],
        key_indicators=[],
        confidence="medium" if item["type"] == "headline" else "low",
        evidence_type=item["type"],
    ) for item in risks[:4]]
