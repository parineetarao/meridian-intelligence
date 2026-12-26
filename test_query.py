import httpx
import time

params_base = {
    "mode":       "artlist",
    "maxrecords": 250,
    "timespan":   "60d",
    "format":     "json",
    "sort":       "datedesc",
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def fetch_with_retry(query, label):
    url = "https://api.gdeltproject.org/api/v2/doc/doc"
    print(f"\n[{label}] Fetching for query: {query!r} ...")
    params = {**params_base, "query": query}
    for attempt in range(4):
        try:
            with httpx.Client(timeout=30.0, headers=headers) as client:
                resp = client.get(url, params=params)
                if resp.status_code == 429:
                    wait = (attempt + 1) * 15
                    print(f"[{label}] Rate limited (status 429), waiting {wait}s...")
                    time.sleep(wait)
                    continue
                resp.raise_for_status()
                print(f"[{label}] Status: {resp.status_code}")
                raw_text = resp.text.strip()
                if not raw_text:
                    print(f"[{label}] Empty response")
                    return []
                try:
                    data = resp.json()
                    articles = data.get("articles", [])
                    print(f"[{label}] Success! Articles returned: {len(articles)}")
                    return articles
                except Exception as e:
                    print(f"[{label}] JSON Decode Error: {e}")
                    print(f"[{label}] Raw response preview: {raw_text[:300]}")
                    return []
        except Exception as e:
            print(f"[{label}] Attempt {attempt + 1} failed: {e}")
            time.sleep(5)
    return []

articles_unquoted = fetch_with_retry("United States Iran", "UNQUOTED")
articles_quoted = fetch_with_retry('"United States" "Iran"', "QUOTED")
