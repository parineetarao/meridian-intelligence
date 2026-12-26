import json
import time

from services import gdelt_client as g


def _article(title, tone=-2, url="https://example.com/news/story"):
    return {"title": title, "url": f"{url}-{abs(hash(title))}", "computed_tone": tone,
            "seendate": "20261201T000000Z"}


def test_only_articles_naming_both_are_shown():
    arts = [_article("India and China troops clash"), _article("Chinese envoy visits India", 1.5),
            _article("India rupee under threat"), _article("Apple documents leaked", -6)]
    top = g.get_top_articles(arts, "INDIA", "CHINA")
    titles = {a["title"] for a in top["most_negative"] + top["most_positive"]}
    assert top["relevance"] == "full"
    assert titles == {"India and China troops clash", "Chinese envoy visits India"}


def test_partial_fallback_never_includes_unrelated():
    arts = [_article("India faces border threat"), _article("India wins cricket", 0),
            _article("Apple documents leaked", -6)]
    top = g.get_top_articles(arts, "INDIA", "CHINA")
    assert top["relevance"] == "partial"
    assert [a["title"] for a in top["most_negative"]] == ["India faces border threat"]


def test_aliases_and_url_slug_count():
    arts = [_article("Washington and Tehran talks", 1.5, "https://x.com/a/us-iran-talks-resume"),
            _article("America warns Iran")]
    assert g.get_top_articles(arts, "USA", "IRAN")["relevance"] == "full"
    assert g.get_top_articles([_article("Weather update", -1, "https://indiachina.com/x")],
                              "INDIA", "CHINA")["relevance"] == "none"


def test_query_and_cache_ignore_order(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "CACHE_DIR", tmp_path)
    assert g.build_query("USA", "IRAN") == g.build_query("Iran", "America") == 'Iran "United States" sourcelang:english'
    assert g._cache_path("India", "China", 60) == g._cache_path("CHINA", "india", 60)


def test_cache_ttl_uses_embedded_time_and_cleans_up(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "CACHE_DIR", tmp_path)
    old = g._cache_path("France", "Germany", 60)
    old.write_text(json.dumps({"fetched_at": time.time() - 90000, "articles": [{}]}))
    legacy = tmp_path / "legacy.json"
    legacy.write_text("[]")
    assert g._read_cache("France", "Germany", 60) is None
    g._write_cache("India", "China", 60, [{"title": "t"}])
    assert not old.exists() and not legacy.exists()
    assert g._read_cache("China", "India", 60) == [{"title": "t"}]


def test_cache_write_errors_are_logged(tmp_path, monkeypatch, capsys):
    blocker = tmp_path / "file"
    blocker.write_text("")
    monkeypatch.setattr(g, "CACHE_DIR", blocker)
    g._write_cache("India", "China", 60, [])
    assert "Cache write failed" in capsys.readouterr().out
