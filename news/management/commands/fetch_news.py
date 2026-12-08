from http.client import HTTPException
from typing import Any

from django.core.management.base import BaseCommand, CommandError

from news.feeds import FEEDS
from news.ingest import download, ensure_categories, parse_feed, save_articles


class Command(BaseCommand):
    help = "Fetch the latest articles from the UK news RSS feeds."

    def handle(self, *args: Any, **options: Any) -> None:
        categories = ensure_categories()
        total = created = failed = 0
        for feed in FEEDS:
            try:
                items = parse_feed(download(feed.url), feed)
            except (OSError, ValueError, HTTPException) as error:
                failed += 1
                self.stderr.write(f"Skipped {feed.source} ({feed.category}): {error}")
                continue
            total += len(items)
            created += save_articles(items, categories)
        summary = (
            f"Read {total} articles from {len(FEEDS) - failed} feeds: "
            f"{created} new, {failed} feeds failed."
        )
        if failed == len(FEEDS):
            raise CommandError(summary)
        self.stdout.write(self.style.SUCCESS(summary))
