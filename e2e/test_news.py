"""E2E tests for browsing, searching and filtering news articles.

These rely only on the fixed articles from `manage.py seed_test_articles`
(all contain the word "Larkspur"), never on whatever real news is live.
"""
from .news_pages import NewsPage

SEED_TERM = "Larkspur"
SEED_COUNT = 9
SPORT_HEADLINE = "Larkspur Vale Rovers reach the county cup final"


def test_browse_articles_shows_cards(app):
    news = NewsPage(app)
    news.open_home()
    headlines = news.headlines()
    assert len(headlines) > 0
    assert all(headline for headline in headlines)


def test_search_finds_seeded_articles(app):
    news = NewsPage(app)
    news.open_home()
    news.search(SEED_TERM)
    news.wait_for_summary(f"{SEED_COUNT} articles found for “{SEED_TERM}”")
    headlines = news.headlines()
    assert len(headlines) == SEED_COUNT
    assert all(SEED_TERM in headline for headline in headlines)


def test_search_with_no_matches_shows_empty_state(app):
    news = NewsPage(app)
    news.open_home()
    news.search("zzqxjv-no-such-story")
    app.wait.until(lambda d: d.find_elements("id", "clear-filters"))
    assert news.headlines() == []


def test_category_filter_narrows_results(app):
    news = NewsPage(app)
    news.open_home()
    news.search(SEED_TERM)
    news.wait_for_summary(f"{SEED_COUNT} articles found")
    news.choose_category("sport")
    news.wait_for_summary(f"1 article found for “{SEED_TERM}”")
    assert news.headlines() == [SPORT_HEADLINE]
