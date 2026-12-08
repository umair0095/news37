from datetime import datetime, timedelta, timezone as dt_timezone
from io import StringIO
from typing import Any
from unittest.mock import patch
from urllib.error import URLError

from django.core.management import call_command
from django.core.management.base import CommandError
from django.http import HttpResponse
from django.test import Client, SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User

from .feeds import CATEGORIES, Feed
from .ingest import ensure_categories, parse_feed
from .management.commands.seed_test_articles import SEED_ARTICLES, SEED_TERM
from .models import Article, Category, Comment, Favourite

SAMPLE_FEED = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">
  <channel>
    <title>Sample feed</title>
    <item>
      <title>Rail fares to rise in spring</title>
      <link>https://example.com/rail-fares</link>
      <description>&lt;p&gt;Fares will go up by &lt;b&gt;3%&lt;/b&gt; &amp;amp; more.&lt;/p&gt;</description>
      <pubDate>Thu, 19 Nov 2026 15:45:00 GMT</pubDate>
      <media:thumbnail width="240" url="https://example.com/small.jpg"/>
      <media:content width="1024" medium="image" url="https://example.com/large.jpg"/>
    </item>
    <item>
      <title>Story without a link</title>
      <description>This one should be skipped.</description>
    </item>
    <item>
      <title>Second story</title>
      <link>https://example.com/second-story</link>
      <pubDate>Thu, 19 Nov 2026 10:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>"""

FEED_A = Feed("Sample News", "https://example.com/a.xml", "uk")
FEED_B = Feed("Sample News", "https://example.com/b.xml", "world")


class ParseFeedTests(SimpleTestCase):
    def test_reads_article_fields(self) -> None:
        items = parse_feed(SAMPLE_FEED, FEED_A)
        self.assertEqual(len(items), 2)
        first = items[0]
        self.assertEqual(first.headline, "Rail fares to rise in spring")
        self.assertEqual(first.url, "https://example.com/rail-fares")
        self.assertEqual(first.summary, "Fares will go up by 3% & more.")
        self.assertEqual(first.source, "Sample News")
        self.assertEqual(first.category, "uk")
        self.assertEqual(first.published_at, datetime(2026, 11, 19, 15, 45, tzinfo=dt_timezone.utc))

    def test_picks_the_widest_image(self) -> None:
        items = parse_feed(SAMPLE_FEED, FEED_A)
        self.assertEqual(items[0].image_url, "https://example.com/large.jpg")
        self.assertEqual(items[1].image_url, "")

    def test_unreadable_feed_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_feed(b"this is not a feed", FEED_A)


@patch("news.management.commands.fetch_news.FEEDS", (FEED_A, FEED_B))
class FetchNewsCommandTests(TestCase):
    def run_command(self) -> tuple[str, str]:
        out, err = StringIO(), StringIO()
        call_command("fetch_news", stdout=out, stderr=err)
        return out.getvalue(), err.getvalue()

    @patch("news.management.commands.fetch_news.download", return_value=SAMPLE_FEED)
    def test_saves_articles_and_categories(self, download: Any) -> None:
        self.run_command()
        self.assertEqual(Article.objects.count(), 2)
        self.assertEqual(Category.objects.count(), len(CATEGORIES))
        article = Article.objects.get(url="https://example.com/rail-fares")
        self.assertEqual(article.category.slug, "uk")

    @patch("news.management.commands.fetch_news.download", return_value=SAMPLE_FEED)
    def test_running_twice_does_not_duplicate(self, download: Any) -> None:
        self.run_command()
        self.run_command()
        self.assertEqual(Article.objects.count(), 2)

    @patch(
        "news.management.commands.fetch_news.download",
        side_effect=[URLError("feed is down"), SAMPLE_FEED],
    )
    def test_broken_feed_is_skipped(self, download: Any) -> None:
        out, err = self.run_command()
        self.assertEqual(Article.objects.count(), 2)
        self.assertIn("Skipped", err)
        self.assertIn("1 feeds failed", out)

    @patch("news.management.commands.fetch_news.download", side_effect=URLError("offline"))
    def test_all_feeds_failing_raises(self, download: Any) -> None:
        with self.assertRaises(CommandError):
            self.run_command()


class ArticleApiTests(TestCase):
    def setUp(self) -> None:
        self.categories = ensure_categories()
        self.now = timezone.now()
        for index in range(12):
            self.make_article(index, f"Story number {index}", "uk" if index % 2 else "sport")

    def make_article(self, index: int, headline: str, category: str, summary: str = "") -> Article:
        return Article.objects.create(
            headline=headline,
            source="Sample News",
            summary=summary,
            url=f"https://example.com/story-{index}-{headline.replace(' ', '-')}",
            published_at=self.now - timedelta(hours=index),
            category=self.categories[category],
        )

    def get_list(self, **params: Any) -> HttpResponse:
        return self.client.get(reverse("news:article-list"), params)

    def test_list_is_newest_first_with_nine_per_page(self) -> None:
        data = self.get_list().json()
        self.assertEqual(data["count"], 12)
        self.assertEqual(data["total_pages"], 2)
        self.assertEqual(len(data["results"]), 9)
        self.assertEqual(data["results"][0]["headline"], "Story number 0")

    def test_second_page(self) -> None:
        data = self.get_list(page=2).json()
        self.assertEqual(data["page"], 2)
        self.assertEqual(len(data["results"]), 3)

    def test_invalid_page_falls_back_to_first(self) -> None:
        self.assertEqual(self.get_list(page="abc").json()["page"], 1)

    def test_article_fields(self) -> None:
        article = self.get_list().json()["results"][0]
        self.assertEqual(
            set(article),
            {"id", "headline", "source", "summary", "url", "image_url", "published_at", "category", "links"},
        )
        self.assertIsNone(article["image_url"])
        self.assertEqual(article["category"]["name"], "Sport")
        self.assertEqual(article["category"]["slug"], "sport")
        self.assertEqual(
            article["category"]["links"]["articles"], f"{reverse('news:article-list')}?category=sport"
        )

    def test_search_matches_headline_and_summary(self) -> None:
        self.make_article(20, "Peatland restoration begins", "uk")
        self.make_article(21, "Moorland project", "uk", summary="New peatland funding announced.")
        data = self.get_list(q="peatland").json()
        self.assertEqual(data["count"], 2)

    def test_search_requires_every_term(self) -> None:
        self.make_article(20, "Peatland restoration begins", "uk")
        self.make_article(21, "Peatland survey delayed", "uk")
        data = self.get_list(q="peatland survey").json()
        self.assertEqual([a["headline"] for a in data["results"]], ["Peatland survey delayed"])

    def test_category_filter(self) -> None:
        data = self.get_list(category="uk").json()
        self.assertEqual(data["count"], 6)
        self.assertTrue(all(a["category"]["slug"] == "uk" for a in data["results"]))

    def test_unknown_category_returns_no_results(self) -> None:
        data = self.get_list(category="unknown").json()
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["results"], [])

    def test_detail(self) -> None:
        article = Article.objects.first()
        assert article is not None
        response = self.client.get(reverse("news:article-detail", args=[article.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["article"]["id"], article.pk)

    def test_article_links(self) -> None:
        article = Article.objects.first()
        assert article is not None
        links = self.client.get(reverse("news:article-detail", args=[article.pk])).json()["article"]["links"]
        self.assertEqual(links["self"], reverse("news:article-detail", args=[article.pk]))
        self.assertEqual(links["comments"], reverse("news:comment-list", args=[article.pk]))

    def test_list_links_to_next_and_previous_pages(self) -> None:
        first = self.get_list(category="uk").json()["links"]
        self.assertIsNone(first["previous"])
        self.assertIsNone(first["next"])
        links = self.get_list(page=2).json()["links"]
        self.assertEqual(links["previous"], f"{reverse('news:article-list')}?page=1")
        self.assertIsNone(links["next"])
        self.assertEqual(self.get_list().json()["links"]["next"], f"{reverse('news:article-list')}?page=2")

    def test_detail_not_found(self) -> None:
        response = self.client.get(reverse("news:article-detail", args=[999999]))
        self.assertEqual(response.status_code, 404)
        self.assertIn("__all__", response.json()["errors"])

    def test_categories_in_display_order(self) -> None:
        data = self.client.get(reverse("news:category-list")).json()
        self.assertEqual([c["slug"] for c in data["categories"]], [c.slug for c in CATEGORIES])

    def test_post_is_not_allowed(self) -> None:
        response = self.client.post(reverse("news:article-list"), {}, content_type="application/json")
        self.assertEqual(response.status_code, 405)


class SeedTestArticlesCommandTests(TestCase):
    def seed(self) -> None:
        call_command("seed_test_articles", stdout=StringIO())

    def test_creates_searchable_articles_without_duplicates(self) -> None:
        self.seed()
        self.seed()
        self.assertEqual(Article.objects.count(), len(SEED_ARTICLES))
        data = self.client.get(reverse("news:article-list"), {"q": SEED_TERM}).json()
        self.assertEqual(data["count"], len(SEED_ARTICLES))

    def test_real_news_is_listed_before_test_articles(self) -> None:
        self.seed()
        Article.objects.create(
            headline="Fresh real story",
            source="Sample News",
            url="https://example.com/fresh-real-story",
            published_at=timezone.now() - timedelta(days=1),
            category=Category.objects.get(slug="uk"),
        )
        first = self.client.get(reverse("news:article-list")).json()["results"][0]
        self.assertEqual(first["headline"], "Fresh real story")


class FavouriteApiTests(TestCase):
    def setUp(self) -> None:
        categories = ensure_categories()
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password="Str0ng-Test-Pass!"
        )
        self.other = User.objects.create_user(
            username="bob", email="bob@example.com", password="Str0ng-Test-Pass!"
        )
        self.articles = [
            Article.objects.create(
                headline=f"Saved story {index}",
                source="Sample News",
                url=f"https://example.com/saved-{index}",
                published_at=timezone.now() - timedelta(hours=index),
                category=categories["uk"],
            )
            for index in range(3)
        ]
        self.client.force_login(self.user)

    def detail_url(self, article: Article) -> str:
        return reverse("news:favourite-detail", args=[article.pk])

    def saved_headlines(self) -> list[str]:
        response = self.client.get(reverse("news:favourite-list"))
        return [article["headline"] for article in response.json()["favourites"]]

    def test_add_favourite(self) -> None:
        response = self.client.put(self.detail_url(self.articles[0]))
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["article"]["id"], self.articles[0].pk)
        self.assertTrue(Favourite.objects.filter(user=self.user, article=self.articles[0]).exists())

    def test_adding_twice_keeps_one_favourite(self) -> None:
        self.client.put(self.detail_url(self.articles[0]))
        response = self.client.put(self.detail_url(self.articles[0]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Favourite.objects.filter(user=self.user).count(), 1)

    def test_list_is_most_recently_saved_first(self) -> None:
        self.client.put(self.detail_url(self.articles[2]))
        self.client.put(self.detail_url(self.articles[0]))
        self.assertEqual(self.saved_headlines(), ["Saved story 0", "Saved story 2"])

    def test_list_only_shows_own_favourites(self) -> None:
        Favourite.objects.create(user=self.other, article=self.articles[1])
        self.client.put(self.detail_url(self.articles[0]))
        self.assertEqual(self.saved_headlines(), ["Saved story 0"])

    def test_remove_favourite(self) -> None:
        self.client.put(self.detail_url(self.articles[0]))
        response = self.client.delete(self.detail_url(self.articles[0]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.saved_headlines(), [])

    def test_removing_does_not_affect_other_users(self) -> None:
        Favourite.objects.create(user=self.other, article=self.articles[0])
        self.client.delete(self.detail_url(self.articles[0]))
        self.assertTrue(Favourite.objects.filter(user=self.other, article=self.articles[0]).exists())

    def test_unknown_article_returns_404(self) -> None:
        response = self.client.put(reverse("news:favourite-detail", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_login_required(self) -> None:
        self.client.logout()
        self.assertEqual(self.client.get(reverse("news:favourite-list")).status_code, 401)
        self.assertEqual(self.client.put(self.detail_url(self.articles[0])).status_code, 401)
        self.assertFalse(Favourite.objects.exists())

    def test_csrf_token_required(self) -> None:
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.put(self.detail_url(self.articles[0])).status_code, 403)
        self.assertFalse(Favourite.objects.exists())

    def test_post_is_not_allowed(self) -> None:
        self.assertEqual(self.client.post(self.detail_url(self.articles[0])).status_code, 405)


class CommentApiTests(TestCase):
    def setUp(self) -> None:
        self.article = Article.objects.create(
            headline="Commented story",
            source="Sample News",
            url="https://example.com/commented",
            published_at=timezone.now(),
            category=ensure_categories()["uk"],
        )
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password="Str0ng-Test-Pass!"
        )
        self.other = User.objects.create_user(
            username="bob", email="bob@example.com", password="Str0ng-Test-Pass!"
        )
        self.client.force_login(self.user)
        self.list_url = reverse("news:comment-list", args=[self.article.pk])

    def post_comment(self, body: str, parent: Comment | None = None) -> HttpResponse:
        data: dict[str, Any] = {"body": body}
        if parent is not None:
            data["parent_id"] = parent.pk
        return self.client.post(self.list_url, data, content_type="application/json")

    def make_comment(self, author: User, body: str, parent: Comment | None = None) -> Comment:
        return Comment.objects.create(article=self.article, author=author, body=body, parent=parent)

    def delete_url(self, comment: Comment) -> str:
        return reverse("news:comment-detail", args=[comment.pk])

    def test_post_comment(self) -> None:
        response = self.post_comment("  Great story  ")
        self.assertEqual(response.status_code, 201)
        comment = response.json()["comment"]
        self.assertEqual(comment["body"], "Great story")
        self.assertEqual(comment["author"]["username"], "alice")
        self.assertEqual(comment["replies"], [])

    def test_empty_comment_is_rejected(self) -> None:
        response = self.post_comment("   ")
        self.assertEqual(response.status_code, 400)
        self.assertIn("body", response.json()["errors"])
        self.assertFalse(Comment.objects.exists())

    def test_long_comment_is_rejected(self) -> None:
        response = self.post_comment("a" * (Comment.MAX_LENGTH + 1))
        self.assertEqual(response.status_code, 400)

    def test_list_shows_threads_newest_first_with_replies_oldest_first(self) -> None:
        first = self.make_comment(self.user, "First")
        self.make_comment(self.other, "Second")
        self.make_comment(self.other, "Reply one", parent=first)
        self.make_comment(self.user, "Reply two", parent=first)
        self.client.logout()
        data = self.client.get(self.list_url).json()
        self.assertEqual(data["count"], 4)
        self.assertEqual([thread["body"] for thread in data["comments"]], ["Second", "First"])
        replies = data["comments"][1]["replies"]
        self.assertEqual([reply["body"] for reply in replies], ["Reply one", "Reply two"])

    def test_reply_to_comment(self) -> None:
        parent = self.make_comment(self.other, "Question")
        response = self.post_comment("Answer", parent=parent)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["comment"]["parent_id"], parent.pk)

    def test_reply_to_reply_joins_the_same_thread(self) -> None:
        parent = self.make_comment(self.other, "Question")
        reply = self.make_comment(self.user, "Answer", parent=parent)
        response = self.post_comment("Follow up", parent=reply)
        self.assertEqual(response.json()["comment"]["parent_id"], parent.pk)

    def test_reply_to_comment_on_another_article_is_rejected(self) -> None:
        other_article = Article.objects.create(
            headline="Other story",
            source="Sample News",
            url="https://example.com/other",
            published_at=timezone.now(),
            category=self.article.category,
        )
        parent = Comment.objects.create(article=other_article, author=self.other, body="Elsewhere")
        response = self.post_comment("Reply", parent=parent)
        self.assertEqual(response.status_code, 400)
        self.assertIn("parent_id", response.json()["errors"])

    def test_login_required_to_post(self) -> None:
        self.client.logout()
        self.assertEqual(self.post_comment("Hello").status_code, 401)
        self.assertFalse(Comment.objects.exists())

    def test_csrf_token_required(self) -> None:
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        response = client.post(self.list_url, {"body": "Hello"}, content_type="application/json")
        self.assertEqual(response.status_code, 403)

    def test_unknown_article_returns_404(self) -> None:
        response = self.client.get(reverse("news:comment-list", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_get_single_comment_with_links(self) -> None:
        parent = self.make_comment(self.other, "Question")
        reply = self.make_comment(self.user, "Answer", parent=parent)
        data = self.client.get(self.delete_url(parent)).json()["comment"]
        self.assertEqual(data["replies"][0]["id"], reply.pk)
        self.assertEqual(data["links"]["article"], reverse("news:article-detail", args=[self.article.pk]))
        reply_links = self.client.get(self.delete_url(reply)).json()["comment"]["links"]
        self.assertEqual(reply_links["parent"], self.delete_url(parent))

    def test_delete_own_comment(self) -> None:
        comment = self.make_comment(self.user, "Oops")
        response = self.client.delete(self.delete_url(comment))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Comment.objects.exists())

    def test_cannot_delete_someone_elses_comment(self) -> None:
        comment = self.make_comment(self.other, "Not yours")
        response = self.client.delete(self.delete_url(comment))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())

    def test_deleting_comment_with_replies_keeps_the_replies(self) -> None:
        parent = self.make_comment(self.user, "Original")
        self.make_comment(self.other, "Reply", parent=parent)
        self.client.delete(self.delete_url(parent))
        thread = self.client.get(self.list_url).json()["comments"][0]
        self.assertTrue(thread["is_deleted"])
        self.assertEqual(thread["body"], "")
        self.assertIsNone(thread["author"])
        self.assertEqual(thread["replies"][0]["body"], "Reply")

    def test_deleting_last_reply_removes_deleted_parent(self) -> None:
        parent = self.make_comment(self.other, "Original")
        reply = self.make_comment(self.user, "Reply", parent=parent)
        parent.is_deleted = True
        parent.save()
        self.client.delete(self.delete_url(reply))
        self.assertFalse(Comment.objects.exists())

    def test_cannot_reply_to_deleted_comment(self) -> None:
        parent = self.make_comment(self.other, "Original")
        self.make_comment(self.other, "Reply", parent=parent)
        parent.is_deleted = True
        parent.save()
        self.assertEqual(self.post_comment("Late reply", parent=parent).status_code, 400)
