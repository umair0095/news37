from django.http import HttpResponse, HttpRequest, JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_GET
from django.shortcuts import render

from .models import PageView


def main_spa(request: HttpRequest, resource: str = '') -> HttpResponse:
    # Get the total number of page views and the timestamp of the last page view
    total_page_views = PageView.objects.count()
    last_page_view = PageView.objects.last()

    # Add a new page view record to the database
    PageView.objects.create()

    return render(request, 'api/spa/index.html', {
        'totalPageViews': total_page_views,
        'lastPageView': last_page_view,
    })


def api_not_found(request: HttpRequest, resource: str = '') -> JsonResponse:
    return JsonResponse({"errors": {"__all__": ["API endpoint not found."]}}, status=404)


@require_GET
def api_root(request: HttpRequest) -> JsonResponse:
    return JsonResponse(
        {
            "links": {
                "articles": reverse("news:article-list"),
                "categories": reverse("news:category-list"),
                "favourites": reverse("news:favourite-list"),
                "current_user": reverse("accounts:me"),
                "login": reverse("accounts:login"),
                "logout": reverse("accounts:logout"),
                "signup": reverse("accounts:signup"),
                "profile": reverse("accounts:profile"),
                "csrf": reverse("accounts:csrf"),
            }
        }
    )
