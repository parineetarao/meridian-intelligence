"""
Deterministic check of one statement against the agent data. The brief builder's
templates and the model's paragraph both have to pass it.
"""

import re

from graph.narrative import sentiment_label
from services.countries import find_countries, replace_mentions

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
_TONE = re.compile(r"\b(?:(very strongly|very strong|very|strongly|strong|sharply|sharp|highly|deeply|deep|"
                   r"moderately|moderate|mildly|mild|slightly|slight)\s+)?(negative|positive|neutral)\b", re.I)
# Where one statement about tone ends and the next begins
_CLAUSE = re.compile(r"[,;:—–]|\b(?:but|while|whereas|although|though|yet|with)\b", re.I)
_SUBJECT = re.compile(r"\b(overall|military|economic|diplomatic)\b", re.I)
_JOINED = re.compile(r"\s*(?:and|or|/|&)\s*", re.I)
_NOT_A_CLAIM = re.compile(r"\b(?:not|never|no longer|less|rather than|from)\s+(?:\w+\s+)?$", re.I)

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


def _tone_bucket(modifier: str | None, polarity: str) -> str | None:
    if polarity != "negative":
        return polarity
    if not modifier:
        return None  # "negative" alone fits any negative band
    if modifier.startswith(("mild", "slight")):
        return "mildly negative"
    if modifier.startswith("moderate"):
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


def _subjects(text: str) -> list[tuple[int, int, set[str]]]:
    """(start, end, {subjects}) for each subject; "economic and military" is one, ambiguous, subject."""
    found = []
    for match in _SUBJECT.finditer(text):
        name = match.group(1).lower()
        if found and _JOINED.fullmatch(text[found[-1][1]:match.start()]):
            start, _, names = found[-1]
            found[-1] = (start, match.end(), names | {name})
        else:
            found.append((match.start(), match.end(), {name}))
    return found


def _tone_claims(sentence: str):
    """
    Each tone wording with the sentiment(s) it could be describing. A wording
    with a subject on both sides is skipped: it could belong to either.
    """
    anywhere = set().union(*(names for _, _, names in _subjects(sentence)), {"overall"})
    for clause in _CLAUSE.split(sentence):
        subjects = _subjects(clause)
        for tone in _TONE.finditer(clause):
            if _NOT_A_CLAIM.search(clause[:tone.start()]):
                continue
            if any(s[1] <= tone.start() for s in subjects) and any(s[0] >= tone.end() for s in subjects):
                continue
            if subjects:
                _, _, names = min(subjects, key=lambda s: max(s[0] - tone.end(), tone.start() - s[1], 0))
            elif _SENTIMENT.search(clause) or anywhere == {"overall"}:
                names = {"overall"}
            else:
                names = anywhere
            yield tone, names


def _check_sentiment(sentence: str, f: dict) -> str | None:
    if not _SENTIMENT.search(sentence):
        return None
    if f["sentiment"] is None:
        if _UNAVAILABLE.search(sentence) or not _TONE.search(sentence):
            return None
        return "describes sentiment, which is unavailable"
    for tone, names in _tone_claims(sentence):
        values = {n: f["sentiment"] if n == "overall" else f["domains"].get(n) for n in names}
        known = [sentiment_label(v) for v in values.values() if v is not None]
        if not known:
            if len(names) == 1:
                return f"describes {next(iter(names))} sentiment, which is unavailable"
            continue
        modifier, polarity = tone.group(1), tone.group(2).lower()
        found = _tone_bucket(modifier.lower() if modifier else None, polarity)
        # Wrong only if it fits none of the sentiments it could be describing
        if not any(found == label or (found is None and label.endswith("negative")) for label in known):
            return f"says sentiment is {tone.group(0)}; it is {' or '.join(sorted(set(known)))}"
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


