"""
Every forecast the model makes (trigger, signal, flashpoint) must cite a
headline, a UN divergence or a context line that is about the same thing.
Anything that cannot is dropped.
"""

import re

from graph.flashpoints import headlines, shares_words
from models.schemas import UnVotingResult

SIGNAL_FIELDS = ("escalation_signals", "de_escalation_signals")
# Summary sentences that forecast. Triggers are added back from cited signals only.
_FORWARD = re.compile(r"\b(?:triggers?|could|may|might|upcoming|forthcoming|expected to|likely to|"
                      r"next (?:90|three)|90.?day)\b", re.I)


def evidence_lines(context: str, gdelt, un) -> dict[str, str]:
    """Citable lines by id: H = headline, D = UN divergence, C = context."""
    lines = {f"H{i}": title for i, (title, _) in enumerate(headlines(gdelt)[:8], 1)}
    if isinstance(un, UnVotingResult):
        lines.update({f"D{i}": text for i, text in enumerate(un.notable_divergences[:5], 1)})
    context = context.replace("KNOWN CONTEXT:", "").strip()
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", context) if s]
    lines.update({f"C{i}": s for i, s in enumerate(sentences, 1)})
    return lines


def _supported(item, text: str, lines: dict, country_a: str, country_b: str | None) -> bool:
    if not isinstance(item, dict):
        return False
    line = lines.get(str(item.get("cite") or "").strip(" []").upper())
    return bool(line) and shares_words(text, line, country_a, country_b)


def apply_citations(draft: dict, lines: dict, country_a: str, country_b: str | None) -> tuple[dict, list[str]]:
    """The draft with uncited forecasts removed, and what was removed."""
    out, dropped = dict(draft), []
    for field in SIGNAL_FIELDS:
        kept = []
        for item in draft.get(field) or []:
            text = str(item.get("text") or "") if isinstance(item, dict) else str(item)
            if _supported(item, text, lines, country_a, country_b):
                kept.append(text)
            else:
                dropped.append(f"{field}: {text}")
        out[field] = kept

    flashpoints = []
    for fp in draft.get("top_flashpoints") or []:
        if not isinstance(fp, dict):
            continue
        text = f"{fp.get('title') or ''} {fp.get('description') or ''}"
        if _supported(fp, text, lines, country_a, country_b):
            flashpoints.append(fp)
        else:
            dropped.append(f"flashpoint: {fp.get('title')}")
    out["top_flashpoints"] = flashpoints

    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", str(draft.get("executive_summary") or "").strip())
    dropped += [f"summary: {s}" for s in sentences if _FORWARD.search(s)]
    out["executive_summary"] = " ".join(s for s in sentences if s and not _FORWARD.search(s))
    return out, dropped
