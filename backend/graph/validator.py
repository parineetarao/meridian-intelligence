"""
Deterministic check of a brief against the agent data.

`validate` lists what is wrong; `repair` removes the offending sentences and
puts back correct ones built from the data. No LLM is involved in either.
"""

import copy
import re

from graph.narrative import (
    classification_sentence, sentiment_label, sentiment_sentence,
    trade_sentence, un_sentence,
)
from services.countries import find_countries, replace_mentions

PROSE_FIELDS = ("executive_summary", "economic_leverage_analysis", "diplomatic_tone_trajectory")
LIST_FIELDS = ("escalation_signals", "de_escalation_signals")

_CLASS = r"(hostile|tense|cooperative)"
_CLASSIFICATION = [
    re.compile(rf"\b(?:classified|classification|rated|assessed|categori[sz]ed)\b[^.]{{0,30}}?\b{_CLASS}\b", re.I),
    re.compile(rf"\b{_CLASS}\s+(?:relationship|classification|pair|footing|relations|ties)\b", re.I),
    re.compile(rf"\brelationship\s+(?:is|remains|stays)\s+(?:\w+\s+)?{_CLASS}\b", re.I),
    re.compile(r"\b(HOSTILE|TENSE|COOPERATIVE)\b"),
]
_SCORE = re.compile(r"(\d{1,3}(?:\.\d+)?)\s*/\s*100")
_RAW_SCORE = re.compile(r"\b(?:asymmetry|dependency)\s+(?:score|index|ratio|value)\b"
                        r"|\basymmetry\b[^.]{0,25}?-?0\.\d+", re.I)
_INTENSITY = re.compile(r"\b(?:GDELT|conflict intensity|event intensity|intensity score)\b", re.I)
_UN = re.compile(r"\b(?:UN (?:General Assembly )?vot\w*|voting alignment|UN alignment|General Assembly)", re.I)
_TRADE = re.compile(r"\$\s?\d|\bleverage\b|\btrade (?:volume|balance|surplus|deficit)\b|\bdependenc[ey]\b", re.I)
_SENTIMENT = re.compile(r"\b(?:sentiment|media tone|tone of (?:media )?coverage|media coverage)\b", re.I)
_UNAVAILABLE = re.compile(r"\b(?:unavailable|not available|could not be)\b", re.I)
_MONEY = re.compile(r"\$\s?(\d+(?:\.\d+)?)\s?(trillion|billion|million|bn|T|B|M)\b")
_TONE = re.compile(r"\b(?:(very strongly|very|strongly|sharply|highly|deeply|moderately|mildly|slightly)\s+)?"
                   r"(negative|positive|neutral)\b", re.I)

_HOLDS = (r"(?:holds?|has|have|retains?|wields?|enjoys?|maintains?|gains?|commands?|"
          r"possess(?:es)?|exerts?)")
_CLAIMS = [
    re.compile(rf"__([AB])__(?:['’]s)?\s+(?:\w+\s+){{0,2}}?{_HOLDS}\s+(?:[\w-]+\s+){{0,4}}?leverage", re.I),
    re.compile(r"__([AB])__['’]s\s+(?:[\w-]+\s+){0,3}?leverage", re.I),
    re.compile(r"\bleverage\s+(?:[\w-]+\s+){0,3}?(?:lies with|rests with|held by|belongs to|favou?rs|"
               r"sits with|is with|holder is)\s+(?:the\s+)?__([AB])__", re.I),
    re.compile(r"\bgiv(?:es|ing)\s+(?:the\s+)?__([AB])__\s+(?:[\w-]+\s+){0,4}?leverage", re.I),
]
_NEGATED = re.compile(r"\b(?:neither|no side|no clear|nobody|balanced)\b", re.I)


def split_sentences(text: str) -> list[str]:
    text = text.replace("U.S.", "US").replace("U.K.", "UK")
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'$0-9])", text.strip()) if s]


def _tone_bucket(modifier: str | None, polarity: str) -> str | None:
    if polarity != "negative":
        return polarity
    if not modifier:
        return None  # "negative" alone fits any negative band
    if modifier in ("mildly", "slightly"):
        return "mildly negative"
    if modifier == "moderately":
        return "moderately negative"
    return "strongly negative"


def _check_leverage(sentence: str, f: dict) -> str | None:
    if "leverage" not in sentence.lower() or f["trade_volume"] is None:
        return None
    marked = replace_mentions(sentence, f["country_a"], "__A__")
    marked = replace_mentions(marked, f["country_b"], "__B__")
    holder = f["leverage"]
    claimed = {f["country_a"] if m == "A" else f["country_b"]
               for pattern in _CLAIMS for m in pattern.findall(marked)}
    if holder in (None, "BALANCED"):
        if claimed:
            return "attributes leverage to a country, but trade data says leverage is balanced"
    elif claimed - {holder}:
        return f"gives leverage to the wrong country; the holder is {holder.title()}"
    elif not claimed and _NEGATED.search(sentence):
        return f"calls leverage balanced; the holder is {holder.title()}"
    return None


def _check_sentiment(sentence: str, f: dict) -> str | None:
    if not _SENTIMENT.search(sentence):
        return None
    if f["sentiment"] is None:
        if _UNAVAILABLE.search(sentence) or not _TONE.search(sentence):
            return None
        return "describes sentiment, which is unavailable"
    domain = next((d for d in f["domains"] if re.search(rf"\b{d}\b", sentence, re.I)), None)
    value = f["domains"][domain] if domain else f["sentiment"]
    for modifier, polarity in _TONE.findall(sentence):
        if value is None:
            return f"describes {domain} sentiment, which is unavailable"
        expected = sentiment_label(value)
        found = _tone_bucket(modifier.lower() or None, polarity.lower())
        if found is None and expected.endswith("negative"):
            continue
        if found != expected:
            return f"says sentiment is {(modifier + ' ' + polarity).strip()}; it is {expected}"
    return None


def check_sentence(sentence: str, f: dict) -> list[str]:
    problems = []

    for pattern in _CLASSIFICATION:
        for word in pattern.findall(sentence):
            if word.lower() != f["quality"]:
                problems.append(f"classifies the pair as {word.lower()}; it is "
                                f"{f['quality'] or 'unclassified'}")

    for value in map(float, _SCORE.findall(sentence)):
        expected = f["intensity"] if _INTENSITY.search(sentence) else f["score"]
        if expected is None or abs(value - expected) > 1:
            problems.append(f"quotes a score of {value:g}/100 that does not match the data")

    if _RAW_SCORE.search(sentence):
        problems.append("prints a raw dependency or asymmetry score")

    outside = find_countries(sentence) - {f["country_a"], f["country_b"]}
    if outside:
        problems.append(f"names a country outside the pair: {', '.join(sorted(outside)).title()}")

    stated_missing = _UNAVAILABLE.search(sentence)
    if _INTENSITY.search(sentence):
        if f["intensity"] is None and not stated_missing:
            problems.append("interprets conflict intensity, which is unavailable")
        elif f["intensity"] is not None and 45 <= f["intensity"] <= 55:
            problems.append("cites baseline-noise conflict intensity (45-55)")
    if _UN.search(sentence) and f["alignment"] is None and not stated_missing:
        problems.append("interprets UN voting, which is unavailable")
    if _TRADE.search(sentence) and f["trade_volume"] is None and not stated_missing:
        problems.append("interprets trade data, which is unavailable")

    if f["trade_volume"] is not None and re.search(r"\btrade\b", sentence, re.I):
        scale = {"t": 1e12, "trillion": 1e12, "b": 1e9, "bn": 1e9, "billion": 1e9,
                 "m": 1e6, "million": 1e6}
        real = [abs(v) for v in (f["trade_volume"], f["trade_balance"]) if v]
        for number, unit in _MONEY.findall(sentence):
            amount = float(number) * scale[unit.lower()]
            if not any(abs(amount - v) <= 0.1 * v for v in real):
                problems.append(f"quotes a trade figure (${number}{unit}) that is not in the data")
        if f["status"]["trade"] == "estimated" and _MONEY.search(sentence) \
                and not re.search(r"estimat", sentence, re.I):
            problems.append("presents an estimated trade figure as measured")

    for check in (_check_leverage, _check_sentiment):
        problem = check(sentence, f)
        if problem:
            problems.append(problem)
    return problems


def _texts(brief: dict):
    """Every (location, sentence) in the brief that a reader can see."""
    for field in PROSE_FIELDS:
        for sentence in split_sentences(str(brief.get(field) or "")):
            yield field, sentence
    for field in LIST_FIELDS:
        for item in brief.get(field) or []:
            yield field, str(item)
    for fp in brief.get("top_flashpoints") or []:
        if not isinstance(fp, dict):
            continue
        yield "flashpoint title", str(fp.get("title") or "")
        for sentence in split_sentences(str(fp.get("description") or "")):
            yield "flashpoint description", sentence
        for item in fp.get("key_indicators") or []:
            yield "flashpoint indicator", str(item)


def validate(brief: dict, facts: dict) -> list[str]:
    return [f"{where}: {problem} ({sentence[:90]!r})"
            for where, sentence in _texts(brief)
            for problem in check_sentence(sentence, facts)]


def repair(brief: dict, facts: dict) -> dict:
    """Drops every failing sentence and restores correct statements from the data."""
    out = copy.deepcopy(brief)

    def ok(text):
        return not check_sentence(str(text), facts)

    def clean(text):
        return " ".join(s for s in split_sentences(str(text or "")) if ok(s))

    for field in LIST_FIELDS:
        out[field] = [item for item in out.get(field) or [] if ok(item)]

    flashpoints = []
    for fp in out.get("top_flashpoints") or []:
        if not isinstance(fp, dict) or not ok(fp.get("title", "")):
            continue
        fp["description"] = clean(fp.get("description"))
        fp["key_indicators"] = [i for i in fp.get("key_indicators") or [] if ok(i)]
        if fp["description"]:
            flashpoints.append(fp)
    out["top_flashpoints"] = flashpoints

    original = str(out.get("executive_summary") or "")
    summary = clean(original)
    if summary != " ".join(split_sentences(original)) or not summary:
        if not any(p.search(summary) for p in _CLASSIFICATION):
            summary = f"{classification_sentence(facts)} {summary}".strip()
        if facts["trade_volume"] is not None and "leverage" not in summary.lower():
            summary += f" {trade_sentence(facts)}"
        if facts["sentiment"] is not None and not _SENTIMENT.search(summary):
            summary += f" {sentiment_sentence(facts)}"
    out["executive_summary"] = summary

    out["economic_leverage_analysis"] = (clean(out.get("economic_leverage_analysis"))
                                         or trade_sentence(facts))
    out["diplomatic_tone_trajectory"] = (clean(out.get("diplomatic_tone_trajectory"))
                                         or f"{un_sentence(facts)} {sentiment_sentence(facts)}")
    return out
