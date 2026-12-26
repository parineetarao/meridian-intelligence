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
_TONE = re.compile(r"\b(?:(very strongly|very strong|very|strongly|strong|sharply|sharp|highly|deeply|deep|"
                   r"moderately|moderate|mildly|mild|slightly|slight)\s+)?(negative|positive|neutral)\b", re.I)
# Where one statement about tone ends and the next begins
_CLAUSE = re.compile(r"[,;:—–]|\b(?:but|while|whereas|although|though|yet|with)\b", re.I)
_SUBJECT = re.compile(r"\b(overall|military|economic|diplomatic)\b", re.I)
_JOINED = re.compile(r"\s*(?:and|or|/|&)\s*", re.I)
_NOT_A_CLAIM = re.compile(r"\b(?:not|never|no longer|less|rather than|from)\s+(?:\w+\s+)?$", re.I)

# Words that assert a concrete event or instrument; they must appear in the data
_DETAIL = re.compile(r"\b(exercise|drill|summit|talk|meeting|visit|treaty|treaties|pact|accord|agreement|"
                     r"deal|outreach|forum|conference|handover)s?\b", re.I)
_WORD = re.compile(r"[A-Za-z][A-Za-z'’\-]*")
_EVERYDAY_NAMES = {
    "un", "general", "assembly", "united", "nations", "security", "council", "gdelt", "comtrade",
    "us", "media", "insufficient", "stability", "hostile", "tense", "cooperative", "i",
    "january", "february", "march", "april", "may", "june", "july", "august", "september",
    "october", "november", "december",
}
_FILLER = {
    "the", "a", "an", "of", "on", "in", "to", "and", "or", "for", "by", "at", "with", "from",
    "new", "further", "possible", "potential", "joint", "bilateral", "continued",
}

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


_CAPITAL_RUN = re.compile(r"[A-Z][\w'’]*(?:[ -](?:(?:of|the|and|for)\s+)*[A-Z][\w'’]*)+")


def _acronyms(evidence: str) -> set[str]:
    """Initials of every multi-word name, with and without the small words."""
    found = set()
    for run in _CAPITAL_RUN.findall(evidence):
        words = re.split(r"[ -]+", run)
        for chosen in (words, [w for w in words if w[0].isupper()]):
            initials = "".join(w[0] for w in chosen).upper()
            found |= {initials[i:j] for i in range(len(initials)) for j in range(i + 2, len(initials) + 1)}
    return found


def _check_traceable(sentence: str, f: dict) -> str | None:
    """Names and concrete events must come from the agent data or the known context."""
    evidence = f.get("evidence")
    if evidence is None:
        return None
    acronyms = _acronyms(evidence)
    evidence = evidence.lower()

    def known(word):
        return re.search(rf"\b{re.escape(word)}", evidence) is not None

    for match in _DETAIL.finditer(sentence):
        stem = "treat" if match.group(1).lower() == "treaties" else match.group(1).lower()
        if not known(stem):
            return f"mentions a '{match.group(0).lower()}' that is not in the data"

    text = replace_mentions(sentence, f["country_a"], "x")
    text = replace_mentions(text, f["country_b"], "x")
    words = _WORD.findall(text)
    long_words = [w for w in words if len(w) > 3]
    # In a Title Case heading capitals say nothing about whether a word is a name
    title_case = len(long_words) > 1 and sum(w[0].isupper() for w in long_words) >= 0.7 * len(long_words)
    for position, word in enumerate(words):
        bare = re.sub(r"['’]s?$", "", word)
        acronym = len(bare) > 1 and bare.isupper()
        if len(bare) < 2 or not (acronym or (position and word[0].isupper() and not title_case)):
            continue
        if sum(c.isupper() for c in bare) > 1 and bare.upper() in acronyms:
            continue
        if bare.lower() not in _EVERYDAY_NAMES and not known(bare.lower()):
            return f"names '{bare}', which is not in the data"
    return None


def _stems(text: str, f: dict) -> set[str]:
    text = replace_mentions(text, f["country_a"], " ")
    text = replace_mentions(text, f["country_b"], " ")
    words = (re.sub(r"['’]s?$", "", w.lower()) for w in _WORD.findall(text))
    return {w[:6] for w in words if len(w) > 2 and w not in _FILLER}


def contradictions(brief: dict, f: dict) -> list[str]:
    """Stabilisation signals that repeat an escalation signal or a flashpoint."""
    risks = [_stems(str(item), f) for item in brief.get("escalation_signals") or []]
    risks += [_stems(str(fp.get("title") or ""), f)
              for fp in brief.get("top_flashpoints") or [] if isinstance(fp, dict)]

    def same(a, b):
        return bool(a and b) and (a == b or (len(a & b) >= 2 and len(a & b) >= 0.75 * min(len(a), len(b))))

    return [item for item in brief.get("de_escalation_signals") or []
            if any(same(_stems(str(item), f), risk) for risk in risks)]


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

    for check in (_check_leverage, _check_sentiment, _check_traceable):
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
            for problem in check_sentence(sentence, facts)] + [
        f"de_escalation_signals: also listed as a risk ({str(item)[:90]!r})"
        for item in contradictions(brief, facts)]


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
    repeated = contradictions(out, facts)
    out["de_escalation_signals"] = [i for i in out["de_escalation_signals"] if i not in repeated]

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
