"""Whole-word keyword matching shared by every scorer."""

import re
from functools import lru_cache


@lru_cache(maxsize=None)
def _pattern(keyword: str) -> re.Pattern:
    # "escalat*" is a stem; anything else allows only ordinary inflections
    if keyword.endswith("*"):
        body = re.escape(keyword[:-1].strip()) + r"\w*"
    else:
        body = re.escape(keyword.strip()) + r"(?:s|es|d|ed|ing)?"
    return re.compile(rf"\b{body}\b", re.IGNORECASE)


def has_keyword(text: str, keyword: str) -> bool:
    return bool(_pattern(keyword).search(text))


def has_any(text: str, keywords) -> bool:
    return any(has_keyword(text, k) for k in keywords)
