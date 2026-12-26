import hashlib
import httpx
import asyncio
import os
import sys
import json
import re
import time
from datetime import datetime
from pathlib import Path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.countries import mentions, normalize, query_name
from services.keywords import has_any, has_keyword

# ── Persistent file-based cache ────────────────────────────────────────────────
# One file per country pair, independent of the order the countries were given.
# The fetch time is stored inside the file, so copying or checking out a file
# cannot make stale data look fresh.

CACHE_TTL_SECONDS = 24 * 60 * 60  # 24 hours
CACHE_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / ".gdelt_cache"


def _cache_path(country_a: str, country_b: str | None, timespan_days: int) -> Path:
    ids = sorted(filter(None, (normalize(country_a), normalize(country_b))))
    raw = f"{'|'.join(ids)}|{timespan_days}d"
    return CACHE_DIR / (hashlib.md5(raw.encode()).hexdigest() + ".json")


def _load_entry(path: Path) -> dict | None:
    """The cache entry if it is readable and fresh, else None."""
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))
        if time.time() - entry["fetched_at"] <= CACHE_TTL_SECONDS:
            return entry
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"[GDELT] Ignoring unreadable cache file {path.name}: {e}")
    return None


def _read_cache(country_a: str, country_b: str | None, timespan_days: int) -> list[dict] | None:
    entry = _load_entry(_cache_path(country_a, country_b, timespan_days))
    return entry["articles"] if entry else None


def _remove_stale_files() -> None:
    for path in CACHE_DIR.glob("*.json"):
        if _load_entry(path) is None:
            try:
                path.unlink()
            except OSError as e:
                print(f"[GDELT] Could not remove stale cache file {path.name}: {e}")


def _write_cache(country_a: str, country_b: str | None, timespan_days: int,
                 articles: list[dict]) -> None:
    try:
        CACHE_DIR.mkdir(exist_ok=True)
        _remove_stale_files()
        _cache_path(country_a, country_b, timespan_days).write_text(
            json.dumps({"fetched_at": time.time(), "articles": articles}, ensure_ascii=False),
            encoding="utf-8",
        )
    except Exception as e:
        print(f"[GDELT] Cache write failed (continuing without cache): {e}")


def build_query(country_a: str, country_b: str | None = None) -> str:
    """Both orders give the same query. GDELT rejects a quoted short word
    ("Iran": "phrase is too short"), so only multi-word names are quoted."""
    names = sorted(query_name(c) for c in (country_a, country_b) if c)
    return " ".join(f'"{n}"' if " " in n else n for n in names)


GDELT_BASE_URL    = "https://api.gdeltproject.org/api/v2/doc/doc"
GDELT_GEO_URL     = "https://api.gdeltproject.org/api/v2/geo/geo"

# Words that indicate conflict/negative events
# Used to score article titles since GDELT artlist has no tone field
NEGATIVE_KEYWORDS = [
    "war", "attack", "missile", "airstrike", "bombing", "explosion",
    "killed", "dead", "casualties", "troops", "invasion", "offensive",
    "assault", "clash", "conflict", "crisis", "tension", "threat",
    "sanction", "embargo", "hostage", "siege", "shelling", "artillery",
    "drone", "strike", "military", "combat", "ceasefire violation",
    "evacuation", "refugee", "displaced", "destruction", "battle",
    "frontline", "occupation", "retaliation", "escalation", "nuclear",
    "weapons", "blockade", "coup", "protest", "riot", "condemned",
    "expelled", "detained", "arrested", "hostilities", "aggression"
]

POSITIVE_KEYWORDS = [
    "peace", "ceasefire", "agreement", "deal", "cooperation",
    "diplomacy", "negotiation", "talks", "summit", "treaty",
    "ally", "partnership", "support", "aid", "reconstruction",
    "recovery", "stability", "normalise", "restore", "reconcile"
]


# Tier 1 — severe conflict (-4 points each)
SEVERE = [
    "war", "airstrike", "bombing", "killed", "dead",
    "invasion", "offensive", "shelling", "missile strike",
    "casualties", "massacre", "siege", "combat",
]

# Tier 2 — conflict signals (-2 points each)
CONFLICT = [
    "attack", "clash", "conflict", "crisis", "troops",
    "military", "nuclear", "sanction", "threat*", "tension",
    "hostage", "detained", "expelled", "condemn*",
    "protest", "riot", "insurgent", "drone", "fighter jet",
    "naval", "blockade", "ceasefire violation", "escalat*",
]

# Tier 3 — diplomatic negative (-1 point each)
DIPLOMATIC_NEG = [
    "dispute", "criticism", "reject", "oppose", "disagree*",
    "cancel*", "suspend", "withdraw*", "retaliat*", "accus*",
]

# Cooperative signals (+1.5 points each)
COOPERATIVE = [
    "agreement", "deal", "partnership", "cooperation",
    "peace", "diplomacy", "summit", "treaty", "ally", "allies",
    "joint", "bilateral", "aid", "support", "ceasefire",
    "normalis*", "normaliz*", "restore", "reconcil*", "trade deal",
]


def score_title(title: str) -> float:
    if not title:
        return 0.0

    score = 0.0
    score -= sum(4.0 for kw in SEVERE if has_keyword(title, kw))
    score -= sum(2.0 for kw in CONFLICT if has_keyword(title, kw))
    score -= sum(1.0 for kw in DIPLOMATIC_NEG if has_keyword(title, kw))
    score += sum(1.5 for kw in COOPERATIVE if has_keyword(title, kw))

    return round(max(-10.0, min(10.0, score)), 2)


async def fetch_gdelt_articles(
    country_a: str,
    country_b: str | None = None,
    timespan_days: int = 60,
) -> list[dict]:
    cached = _read_cache(country_a, country_b, timespan_days)
    if cached is not None:
        print(f"[GDELT] Cache hit ({len(cached)} articles)")
        return cached

    # A pair is only ever queried as a pair: a single-country fallback would
    # return headlines unrelated to the relationship.
    query = build_query(country_a, country_b)
    params = {
        "query":      query,
        "mode":       "artlist",
        "maxrecords": 250,
        "timespan":   f"{timespan_days}d",
        "format":     "json",
        "sort":       "datedesc",
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    for attempt in range(3):
        try:
            async with httpx.AsyncClient(timeout=25.0, headers=headers) as client:
                response = await client.get(GDELT_BASE_URL, params=params)
                response.raise_for_status()
            try:
                articles = response.json().get("articles", [])
            except ValueError:
                print(f"[GDELT] Rejected query {query!r}: {response.text.strip()[:200]!r}")
                return []
            if articles:
                print(f"[GDELT] Fetched {len(articles)} articles for: {query!r}")
                fetched_at = datetime.utcnow().isoformat()
                for article in articles:
                    article["computed_tone"] = score_title(article.get("title") or "")
                    article["fetched_at"] = fetched_at
                _write_cache(country_a, country_b, timespan_days, articles)
            else:
                print(f"[GDELT] 0 articles for: {query!r}")
            return articles

        except httpx.HTTPStatusError as e:
            if e.response.status_code != 429:
                print(f"[GDELT] HTTP {e.response.status_code} for: {query!r}")
                break
            if attempt < 2:
                wait = (attempt + 1) * 20
                print(f"[GDELT] Rate limited (attempt {attempt+1}). Waiting {wait}s...")
                await asyncio.sleep(wait)
            else:
                print("[GDELT] Still rate limited, giving up")
        except Exception as e:
            print(f"[GDELT] Error fetching {query!r}: {type(e).__name__}: {e}")
            break

    return []


async def fetch_gdelt_tone_timeline(
    country_a: str,
    country_b: str | None = None,
    timespan_days: int = 60,
) -> list[dict]:
    if country_b:
        query = f'{country_a} {country_b}'
    else:
        query = f'{country_a}'

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    params = {
        "query":    query,
        "mode":     "timelinetone",
        "timespan": f"{timespan_days}d",
        "format":   "json",
    }

    for attempt in range(2):
        try:
            async with httpx.AsyncClient(
                timeout=20.0,
                headers=headers
            ) as client:
                response = await client.get(GDELT_BASE_URL, params=params)
                response.raise_for_status()

                raw = response.text.strip()
                if not raw:
                    return []

                data = response.json()
                timeline = data.get("timeline", [])
                if not timeline:
                    return []
                return timeline[0].get("data", [])

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                wait = (attempt + 1) * 15
                print(f"[GDELT] Timeline rate limited. Waiting {wait}s...")
                await asyncio.sleep(wait)
            else:
                return []
        except Exception as e:
            print(f"[GDELT] Timeline error: {e}")
            return []

    return []


def compute_event_intensity(articles: list[dict]) -> float | None:
    if not articles:
        return None  # unknown, not zero

    tones = [a.get("computed_tone", 0.0) for a in articles]

    # Filter out zero-scored articles for mean calculation
    # Zero means no keywords matched, not neutral conflict
    non_zero = [t for t in tones if t != 0.0]

    if not non_zero:
        # All articles scored zero — genuinely no conflict keywords
        # Base score on article count as proxy for coverage
        # High coverage of a pair with zero conflict keywords = low intensity
        return max(5.0, min(35.0, len(articles) / 10))

    avg_tone = sum(non_zero) / len(non_zero)
    neg_ratio = sum(1 for t in tones if t < 0) / len(tones)
    pos_ratio = sum(1 for t in tones if t > 0) / len(tones)

    # avg_tone ranges -10 to +10
    # Convert to 0-100 where:
    # -10 (max conflict) → 100
    # 0 (neutral) → 50
    # +10 (max cooperation) → 0
    base_intensity = ((-avg_tone) + 10) / 20 * 100

    # Adjust for ratio of negative vs positive articles
    # High negative ratio amplifies the score
    # High positive ratio reduces it
    ratio_adjustment = (neg_ratio - pos_ratio) * 15

    intensity = base_intensity + ratio_adjustment

    return round(max(0.0, min(100.0, intensity)), 2)


def compute_trend_direction(timeline: list[dict]) -> str:
    """
    Computes trend from GDELT timelinetone data.
    Timeline values are actual tone scores from GDELT's pipeline.
    """
    if len(timeline) < 4:
        return "stable"

    mid         = len(timeline) // 2
    first_half  = timeline[:mid]
    second_half = timeline[mid:]

    def avg_tone(series):
        tones = []
        for point in series:
            try:
                tones.append(float(point.get("value", 0)))
            except (ValueError, TypeError):
                continue
        return sum(tones) / len(tones) if tones else 0.0

    first_avg  = avg_tone(first_half)
    second_avg = avg_tone(second_half)
    delta      = second_avg - first_avg

    if delta < -1.5:
        return "escalating"
    elif delta > 1.5:
        return "de_escalating"
    else:
        return "stable"


def extract_top_events(articles: list[dict], n: int = 5) -> list[dict]:
    """
    Extracts N most significant articles by most negative computed_tone.
    Filters to English titles only to avoid garbled output.
    """
    if not articles:
        return []

    # Filter to articles with actual English titles
    english_articles = []
    for article in articles:
        title = article.get("title") or ""
        # Simple English detection: ASCII characters dominate
        ascii_ratio = sum(1 for c in title if ord(c) < 128) / max(len(title), 1)
        if ascii_ratio > 0.85 and len(title) > 10:
            english_articles.append(article)

    # Fall back to all articles if no English found
    candidates = english_articles if english_articles else articles

    # Sort by most negative tone
    scored = sorted(candidates, key=lambda a: a.get("computed_tone", 0.0))
    top    = scored[:n]

    results = []
    for article in top:
        # Parse date from GDELT format YYYYMMDDTHHMMSSZ
        raw_date = article.get("seendate", "")
        try:
            date_str = datetime.strptime(raw_date[:8], "%Y%m%d").strftime("%Y-%m-%d")
        except Exception:
            date_str = raw_date[:8] if raw_date else "Unknown"

        results.append({
            "date":              date_str,
            "actor_a":           article.get("sourcecountry", "Unknown"),
            "actor_b":           "Unknown",
            "event_description": (article.get("title") or "No title")[:200],
            "goldstein_scale":   article.get("computed_tone", 0.0),
            "news_source":       article.get("url", ""),
            "country":           article.get("sourcecountry", "Unknown"),
        })

    return results


def _url_slug(url: str) -> str:
    """The article's headline as written in its URL (never the domain)."""
    segments = url.split("?")[0].split("/")[3:]
    if not segments:
        return ""
    words = re.split(r"[^A-Za-z0-9]+", max(segments, key=len))
    return " ".join(w.upper() if w.lower() in ("us", "usa", "uk", "uae", "drc") else w for w in words)


def _names(article: dict, country: str) -> bool:
    return (mentions(article.get("title") or "", country)
            or mentions(_url_slug(article.get("url") or ""), country))


def select_relevant(articles: list[dict], country_a: str,
                    country_b: str | None) -> tuple[list[dict], str]:
    """
    Articles that are about the requested pair, and how strict the match is:
      "full"    title or URL names both countries
      "partial" fewer than 2 did, so articles naming one country together with
                a conflict or cooperation keyword are included
      "none"    nothing qualifies
    """
    countries = [c for c in (country_a, country_b) if c]
    usable, seen = [], set()
    for article in articles:
        title = (article.get("title") or "").strip()
        if title and article.get("url") and title.lower() not in seen:
            seen.add(title.lower())
            usable.append(article)

    full = [a for a in usable if all(_names(a, c) for c in countries)]
    if len(full) >= 2:
        return full, "full"

    keywords = SEVERE + CONFLICT + DIPLOMATIC_NEG + COOPERATIVE
    partial = [a for a in usable
               if a not in full
               and any(_names(a, c) for c in countries)
               and has_any(a["title"], keywords)]
    if partial:
        return full + partial, "partial"
    return full, "full" if full else "none"


def get_top_articles(articles: list[dict], country_a: str, country_b: str | None = None,
                     n: int = 5) -> dict:
    """The most negative and most positive headlines about this pair."""
    relevant, relevance = select_relevant(articles, country_a, country_b)
    scored = [
        {
            "title": a["title"][:120],
            "url": a["url"],
            "source": a.get("domain") or "".join(a["url"].split("/")[2:3]),
            "tone": a.get("computed_tone", 0),
            "date": a.get("seendate", "")[:8],
        }
        for a in relevant
    ]
    scored.sort(key=lambda x: x["tone"])

    return {
        "most_negative": [a for a in scored if a["tone"] < 0][:n],
        "most_positive": [a for a in scored[::-1] if a["tone"] > 0][:n],
        "relevance": relevance,
        "data_unavailable": not articles,
    }



def classify_articles_by_tone(
    articles: list[dict]
) -> dict:
    """
    Classify articles into conflict/neutral/cooperative
    based on computed_tone scores from score_title.
    Replaces CAMEO-based classification since GDELT 
    artlist API does not return CAMEO event codes.
    """
    if not articles:
        return {
            "conflict_ratio": 0.0,
            "cooperation_ratio": 0.0,
            "neutral_ratio": 0.0,
            "violence_ratio": 0.0,
            "signal": "NO_DATA",
            "total_events": 0,
            "conflict_count": 0,
            "cooperation_count": 0,
            "neutral_count": 0,
        }
    
    tones = [a.get("computed_tone", 0.0) for a in articles]
    total = len(tones)
    
    # Classify each article by tone score
    # score_title returns -10 to +10
    # < -2.0: conflict signal
    # -2.0 to -0.5: mild tension
    # -0.5 to +0.5: neutral coverage
    # > +0.5: cooperative signal
    conflict_count     = sum(1 for t in tones if t < -2.0)
    mild_tension_count = sum(1 for t in tones if -2.0 <= t < -0.5)
    neutral_count      = sum(1 for t in tones if -0.5 <= t <= 0.5)
    cooperative_count  = sum(1 for t in tones if t > 0.5)
    violence_count     = sum(1 for t in tones if t < -4.0)
    
    conflict_ratio     = round((conflict_count + mild_tension_count) / total, 3)
    cooperation_ratio  = round(cooperative_count / total, 3)
    neutral_ratio      = round(neutral_count / total, 3)
    violence_ratio     = round(violence_count / total, 3)
    
    avg_tone = sum(tones) / total if total else 0
    
    # Signal classification
    if violence_ratio > 0.12:
        signal = "ACTIVE_HOSTILITY"
    elif conflict_ratio > 0.55:
        signal = "ELEVATED_TENSION"
    elif conflict_ratio > 0.35:
        signal = "MODERATE_TENSION"
    elif cooperation_ratio > 0.45:
        signal = "COOPERATIVE"
    elif avg_tone > 0:
        signal = "BROADLY_STABLE"
    else:
        signal = "MIXED"
    

    
    return {
        "conflict_ratio": conflict_ratio,
        "cooperation_ratio": cooperation_ratio,
        "neutral_ratio": neutral_ratio,
        "violence_ratio": violence_ratio,
        "signal": signal,
        "total_events": total,
        "conflict_count": conflict_count,
        "cooperation_count": cooperative_count,
        "neutral_count": neutral_count,
        "avg_tone": round(avg_tone, 3),
    }

# Alias for compatibility
def compute_cameo_signal(cameo_distribution: dict) -> dict:
    # cameo_distribution is unused — GDELT artlist 
    # API does not return CAMEO codes.
    # Signal is computed from article tones instead.
    return {}

# Optionally, a classify_articles function for future extensibility
def classify_articles(articles: list[dict]) -> dict:
    """
    Wrapper for article classification. Currently uses tone only.
    """
    return classify_articles_by_tone(articles)