from datetime import timedelta
from typing import Any

from django.db import IntegrityError, transaction
from django.http import HttpResponse
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User

from .ingest import ensure_categories
from .models import Article, Comment, Favourite

PASSWORD = "Str0ng-Test-Pass!"


def make_article(suffix: str = "x") -> Article:
    return Article.objects.create(
        headline=f"Edge story {suffix}",
        source="Sample News",
        url=f"https://example.com/edge-{suffix}",
        published_at=timezone.now() - timedelta(hours=1),
        category=ensure_categories()["uk"],
    )


class CommentInputTests(TestCase):
    def setUp(self) -> None:
        self.article = make_article()
        self.user = User.objects.create_user(username="alice", email="a@example.com", password=PASSWORD)
        self.other = User.objects.create_user(username="bob", email="b@example.com", password=PASSWORD)
        self.client.force_login(self.user)
        self.list_url = reverse("news:comment-list", args=[self.article.pk])

    def post(self, data: Any) -> HttpResponse:
        return self.client.post(self.list_url, data, content_type="application/json")

    def test_malformed_json_is_rejected(self) -> None:
        response = self.post("{not json")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Comment.objects.exists())

    def test_json_that_is_not_an_object_is_rejected(self) -> None:
        self.assertEqual(self.post("[1, 2, 3]").status_code, 400)
        self.assertEqual(self.post('"just text"').status_code, 400)

    def test_missing_body_is_rejected(self) -> None:
        response = self.post({})
        self.assertEqual(response.status_code, 400)
        self.assertIn("body", response.json()["errors"])

    def test_non_integer_parent_id_is_rejected(self) -> None:
        response = self.post({"body": "Hi", "parent_id": "abc"})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Comment.objects.exists())

    def test_reply_to_missing_comment_is_rejected(self) -> None:
        response = self.post({"body": "Hi", "parent_id": 999999})
        self.assertEqual(response.status_code, 400)
        self.assertIn("parent_id", response.json()["errors"])

    def test_comment_of_exactly_max_length_is_accepted(self) -> None:
        self.assertEqual(self.post({"body": "a" * Comment.MAX_LENGTH}).status_code, 201)

    def test_author_comes_from_the_session_not_the_payload(self) -> None:
        self.post({"body": "Mine", "author_id": self.other.pk, "author": "bob"})
        self.assertEqual(Comment.objects.get().author, self.user)

    def test_html_is_returned_as_plain_json_text(self) -> None:
        payload = '<script>alert(1)</script><b>bold</b>'
        response = self.post({"body": payload})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["comment"]["body"], payload)

    def test_wrong_methods_are_not_allowed(self) -> None:
        comment = Comment.objects.create(article=self.article, author=self.user, body="x")
        self.assertEqual(self.client.put(self.list_url).status_code, 405)
        self.assertEqual(self.client.post(reverse("news:comment-detail", args=[comment.pk])).status_code, 405)


class CommentDeleteAccessTests(TestCase):
    def setUp(self) -> None:
        self.article = make_article("del")
        self.user = User.objects.create_user(username="alice", email="a@example.com", password=PASSWORD)
        self.comment = Comment.objects.create(article=self.article, author=self.user, body="x")
        self.url = reverse("news:comment-detail", args=[self.comment.pk])

    def test_logged_out_cannot_delete(self) -> None:
        self.assertEqual(self.client.delete(self.url).status_code, 401)
        self.assertTrue(Comment.objects.filter(pk=self.comment.pk).exists())

    def test_deleting_unknown_comment_is_404(self) -> None:
        self.client.force_login(self.user)
        self.assertEqual(self.client.delete(reverse("news:comment-detail", args=[999999])).status_code, 404)

    def test_already_deleted_comment_is_404(self) -> None:
        Comment.objects.filter(pk=self.comment.pk).update(is_deleted=True)
        self.client.force_login(self.user)
        self.assertEqual(self.client.delete(self.url).status_code, 404)


class FavouriteEdgeCaseTests(TestCase):
    def setUp(self) -> None:
        self.article = make_article("fav")
        self.user = User.objects.create_user(username="alice", email="a@example.com", password=PASSWORD)
        self.url = reverse("news:favourite-detail", args=[self.article.pk])

    def test_logged_out_delete_is_401(self) -> None:
        Favourite.objects.create(user=self.user, article=self.article)
        self.assertEqual(self.client.delete(self.url).status_code, 401)
        self.assertEqual(Favourite.objects.count(), 1)

    def test_removing_something_not_saved_is_harmless(self) -> None:
        self.client.force_login(self.user)
        self.assertEqual(self.client.delete(self.url).status_code, 200)
        self.assertFalse(Favourite.objects.exists())

    def test_deleting_unknown_article_is_404(self) -> None:
        self.client.force_login(self.user)
        self.assertEqual(self.client.delete(reverse("news:favourite-detail", args=[999999])).status_code, 404)

    def test_wrong_methods_are_not_allowed(self) -> None:
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse("news:favourite-list")).status_code, 405)
        self.assertEqual(self.client.patch(self.url).status_code, 405)

    def test_one_favourite_per_user_per_article_in_the_database(self) -> None:
        Favourite.objects.create(user=self.user, article=self.article)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Favourite.objects.create(user=self.user, article=self.article)
