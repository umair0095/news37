from datetime import timedelta
from typing import Any

from django.core.management.base import BaseCommand
from django.utils import timezone

from news.ingest import ensure_categories
from news.models import Article

SEED_SOURCE = "News37 Test Desk"
SEED_TERM = "Larkspur"
SEED_URL_PREFIX = "https://example.com/news37-test/"
SEED_AGE = timedelta(days=30)

SEED_ARTICLES: tuple[tuple[str, str, str], ...] = (
    (
        "uk",
        "Larkspur Vale opens its first community repair cafe",
        "Residents can bring broken lamps, bikes and toasters to the village hall every Saturday, where volunteers fix them for free.",
    ),
    (
        "world",
        "Larkspur Vale twins with a fishing town on the Norwegian coast",
        "The partnership will start with a school exchange next spring and a shared winter lights festival.",
    ),
    (
        "politics",
        "Larkspur Vale council votes to extend late-night bus trial",
        "Councillors agreed to keep the extra evening services running for another six months after strong passenger numbers.",
    ),
    (
        "business",
        "Larkspur Vale bakery doubles its staff after regional award",
        "The family-run bakery has taken on six new bakers to keep up with demand for its award-winning sourdough.",
    ),
    (
        "technology",
        "Larkspur Vale library starts lending laptops to job seekers",
        "Twenty refurbished laptops are available to borrow for up to two weeks, with free help sessions on Tuesday mornings.",
    ),
    (
        "science",
        "Larkspur Vale pupils spot a rare comet from the school field",
        "A Year 9 astronomy club captured clear photos of the comet during a late observing session with a local society.",
    ),
    (
        "sport",
        "Larkspur Vale Rovers reach the county cup final",
        "A late header sealed a 2-1 semi-final win, sending the amateur side to their first final in forty years.",
    ),
    (
        "entertainment",
        "Larkspur Vale theatre stages its first winter pantomime",
        "Tickets for the three-night run sold out within a day, with an extra matinee added for local schools.",
    ),
    (
        "uk",
        "Larkspur Vale volunteers plant 500 trees along the river path",
        "The new woodland strip will link two nature reserves and give walkers shade along the popular riverside route.",
    ),
)


class Command(BaseCommand):
    help = "Create or reset the fixed test articles used by the end-to-end tests."

    def handle(self, *args: Any, **options: Any) -> None:
        categories = ensure_categories()
        newest = timezone.now() - SEED_AGE
        for index, (category, headline, summary) in enumerate(SEED_ARTICLES):
            Article.objects.update_or_create(
                url=f"{SEED_URL_PREFIX}{index + 1}",
                defaults={
                    "headline": headline,
                    "source": SEED_SOURCE,
                    "summary": summary,
                    "image_url": "",
                    "published_at": newest - timedelta(minutes=index),
                    "category": categories[category],
                },
            )
        self.stdout.write(self.style.SUCCESS(f"{len(SEED_ARTICLES)} test articles ready."))
