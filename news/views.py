from typing import Any

from django.core.paginator import Paginator
from django.db.models import Q, QuerySet
from django.http import HttpRequest, JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods

from accounts.views import api_login_required, error_response, form_error_response, parse_json

from .forms import CommentForm
from .models import Article, Category, Comment, Favourite

PAGE_SIZE = 9
MAX_QUERY_LENGTH = 200
MAX_SEARCH_TERMS = 10


def category_to_dict(category: Category) -> dict[str, Any]:
    return {
        "name": category.name,
        "slug": category.slug,
        "links": {"articles": f"{reverse('news:article-list')}?category={category.slug}"},
    }


def article_to_dict(article: Article) -> dict[str, Any]:
    return {
        "id": article.id,
        "headline": article.headline,
        "source": article.source,
        "summary": article.summary,
        "url": article.url,
        "image_url": article.image_url or None,
        "published_at": article.published_at.isoformat(),
        "category": category_to_dict(article.category),
        "links": {
            "self": reverse("news:article-detail", args=[article.id]),
            "comments": reverse("news:comment-list", args=[article.id]),
        },
    }


def page_link(request: HttpRequest, number: int) -> str:
    params = request.GET.copy()
    params["page"] = str(number)
    return f"{reverse('news:article-list')}?{params.urlencode()}"


def search_articles(articles: QuerySet[Article], query: str) -> QuerySet[Article]:
    for term in query.split()[:MAX_SEARCH_TERMS]:
        articles = articles.filter(
            Q(headline__icontains=term) | Q(summary__icontains=term) | Q(source__icontains=term)
        )
    return articles


@require_GET
def article_list(request: HttpRequest) -> JsonResponse:
    articles = Article.objects.select_related("category")
    query = request.GET.get("q", "").strip()[:MAX_QUERY_LENGTH]
    category = request.GET.get("category", "").strip()
    if query:
        articles = search_articles(articles, query)
    if category:
        articles = articles.filter(category__slug=category)
    page = Paginator(articles, PAGE_SIZE).get_page(request.GET.get("page"))
    return JsonResponse(
        {
            "results": [article_to_dict(article) for article in page],
            "page": page.number,
            "total_pages": page.paginator.num_pages,
            "count": page.paginator.count,
            "links": {
                "self": page_link(request, page.number),
                "next": page_link(request, page.next_page_number()) if page.has_next() else None,
                "previous": page_link(request, page.previous_page_number())
                if page.has_previous()
                else None,
            },
        }
    )


def find_article(pk: int) -> Article | None:
    return Article.objects.select_related("category").filter(pk=pk).first()


@require_GET
def article_detail(request: HttpRequest, pk: int) -> JsonResponse:
    article = find_article(pk)
    if article is None:
        return error_response("Article not found.", 404)
    return JsonResponse({"article": article_to_dict(article)})


@require_GET
def category_list(request: HttpRequest) -> JsonResponse:
    return JsonResponse(
        {"categories": [category_to_dict(category) for category in Category.objects.all()]}
    )


@require_GET
@api_login_required
def favourite_list(request: HttpRequest) -> JsonResponse:
    favourites = Favourite.objects.filter(user=request.user).select_related("article__category")
    return JsonResponse(
        {
            "favourites": [article_to_dict(favourite.article) for favourite in favourites],
            "links": {"self": reverse("news:favourite-list")},
        }
    )


@require_http_methods(["PUT", "DELETE"])
@api_login_required
def favourite_detail(request: HttpRequest, pk: int) -> JsonResponse:
    article = find_article(pk)
    if article is None:
        return error_response("Article not found.", 404)
    if request.method == "DELETE":
        Favourite.objects.filter(user=request.user, article=article).delete()
        return JsonResponse({"detail": "Removed from favourites."})
    _, created = Favourite.objects.get_or_create(user=request.user, article=article)
    return JsonResponse({"article": article_to_dict(article)}, status=201 if created else 200)


def comment_to_dict(comment: Comment, replies: list[Comment] | None = None) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": comment.id,
        "parent_id": comment.parent_id,
        "body": "" if comment.is_deleted else comment.body,
        "author": None
        if comment.is_deleted
        else {"id": comment.author.id, "username": comment.author.username},
        "created_at": comment.created_at.isoformat(),
        "is_deleted": comment.is_deleted,
        "links": {
            "self": reverse("news:comment-detail", args=[comment.id]),
            "article": reverse("news:article-detail", args=[comment.article_id]),
            "parent": reverse("news:comment-detail", args=[comment.parent_id])
            if comment.parent_id
            else None,
        },
    }
    if comment.parent_id is None:
        data["replies"] = [comment_to_dict(reply) for reply in replies or []]
    return data


def comment_threads(article: Article) -> dict[str, Any]:
    comments = list(article.comments.select_related("author"))
    replies: dict[int, list[Comment]] = {}
    for comment in comments:
        if comment.parent_id is not None:
            replies.setdefault(comment.parent_id, []).append(comment)
    threads = [comment for comment in reversed(comments) if comment.parent_id is None]
    return {
        "comments": [comment_to_dict(thread, replies.get(thread.id)) for thread in threads],
        "count": sum(1 for comment in comments if not comment.is_deleted),
        "links": {
            "self": reverse("news:comment-list", args=[article.id]),
            "article": reverse("news:article-detail", args=[article.id]),
        },
    }


@api_login_required
def create_comment(request: HttpRequest, article: Article) -> JsonResponse:
    data = parse_json(request)
    if data is None:
        return error_response("Request body must be a JSON object.", 400)
    form = CommentForm(data)
    if not form.is_valid():
        return form_error_response(form)
    parent = None
    parent_id = form.cleaned_data["parent_id"]
    if parent_id is not None:
        parent = article.comments.select_related("parent").filter(pk=parent_id).first()
        if parent is None:
            return JsonResponse({"errors": {"parent_id": ["That comment no longer exists."]}}, status=400)
        parent = parent.parent or parent
        if parent.is_deleted:
            return JsonResponse({"errors": {"parent_id": ["You can't reply to a deleted comment."]}}, status=400)
    comment = Comment.objects.create(
        article=article, author=request.user, parent=parent, body=form.cleaned_data["body"]
    )
    return JsonResponse({"comment": comment_to_dict(comment)}, status=201)


@require_http_methods(["GET", "POST"])
def comment_list(request: HttpRequest, pk: int) -> JsonResponse:
    article = Article.objects.filter(pk=pk).first()
    if article is None:
        return error_response("Article not found.", 404)
    if request.method == "POST":
        return create_comment(request, article)
    return JsonResponse(comment_threads(article))


@require_http_methods(["GET", "DELETE"])
def comment_detail(request: HttpRequest, pk: int) -> JsonResponse:
    comment = Comment.objects.select_related("author", "parent").filter(pk=pk).first()
    if comment is None:
        return error_response("Comment not found.", 404)
    if request.method == "DELETE":
        return delete_comment(request, comment)
    replies = list(comment.replies.select_related("author")) if comment.parent_id is None else None
    return JsonResponse({"comment": comment_to_dict(comment, replies)})


@api_login_required
def delete_comment(request: HttpRequest, comment: Comment) -> JsonResponse:
    if comment.is_deleted:
        return error_response("Comment not found.", 404)
    if comment.author_id != request.user.id:
        return error_response("You can only delete your own comments.", 403)
    parent = comment.parent
    if parent is None and comment.replies.exists():
        comment.is_deleted = True
        comment.body = ""
        comment.save(update_fields=["is_deleted", "body"])
    else:
        comment.delete()
    if parent is not None and parent.is_deleted and not parent.replies.exists():
        parent.delete()
    return JsonResponse({"detail": "Comment deleted."})
