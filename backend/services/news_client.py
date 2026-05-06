import os
import sys
import asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from newsapi import NewsApiClient

NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")

# Initialise once at module level — lightweight, no model loading
_newsapi = NewsApiClient(api_key=NEWSAPI_KEY) if NEWSAPI_KEY else None


def _fetch_articles_sync(country_a: str, country_b: str | None) -> list[dict]:
    """
    Fetches recent news articles mentioning the country pair.
    NewsAPI free tier: last 30 days, 100 requests/day.
    Returns list of article dicts.
    """
    if _newsapi is None:
        raise RuntimeError("NEWSAPI_KEY not set in .env file.")

    # Build query
    if country_b:
        query = f"{country_a} {country_b}"
    else:
        query = country_a

    response = _newsapi.get_everything(
        q=query,
        language="en",          # English articles only for now
        sort_by="publishedAt",  # Most recent first
        page_size=100,          # Max per request on free tier
    )

    articles = response.get("articles", [])
    return articles


async def fetch_news_articles(country_a: str, country_b: str | None) -> list[dict]:
    """
    Async wrapper — runs the synchronous NewsAPI call in a thread.
    """
    return await asyncio.to_thread(_fetch_articles_sync, country_a, country_b)