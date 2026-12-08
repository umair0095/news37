import calendar
import gzip
import html
import re
from dataclasses import dataclass
from datetime import datetime, timezone as dt_timezone
from typing import Any
from urllib.request import Request, urlopen

import feedparser
from django.utils import timezone
from django.utils.html import strip_tags

from .feeds import CATEGORIES, Feed
from .models import Article, Category

USER_AGENT = "News37/1.0"
TIMEOUT_SECONDS = 15
HEADLINE_LIMIT = 300
SUMMARY_LIMIT = 1000
URL_LIMIT = 500
GZIP_MAGIC = b"\x1f\x8b"


@dataclass(frozen=True)
class ArticleData:
    headline: str
    source: str
    summary: str
    url: str
    image_url: str
    published_at: datetime
    category: str


def ensure_categories() -> dict[str, Category]:
    categories: dict[str, Category] = {}
    for position, info in enumerate(CATEGORIES):
        category, _ = Category.objects.update_or_create(
            slug=info.slug,
            defaults={"name": info.name, "position": position},
        )
        categories[info.slug] = category
    return categories


def download(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"})
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        content: bytes = response.read()
    if content.startswith(GZIP_MAGIC):
        return gzip.decompress(content)
    return content


def clean_text(value: str) -> str:
    text = html.unescape(strip_tags(value.replace("<", " <")))
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"\s*Continue reading\.*$", "", text)


def is_web_url(value: str) -> bool:
    return value.startswith(("http://", "https://")) and len(value) <= URL_LIMIT


def media_width(media: dict[str, Any]) -> int:
    try:
        return int(media.get("width") or 0)
    except (TypeError, ValueError):
        return 0


def pick_image(entry: dict[str, Any]) -> str:
    candidates: list[tuple[int, str]] = []
    for media in [*entry.get("media_content", []), *entry.get("media_thumbnail", [])]:
        mime = media.get("type", "")
        if media.get("medium") not in (None, "image") or (mime and not mime.startswith("image/")):
            continue
        url = media.get("url", "").strip()
        if is_web_url(url):
            candidates.append((media_width(media), url))
    for enclosure in entry.get("enclosures", []):
        url = enclosure.get("href", "").strip()
        if enclosure.get("type", "").startswith("image/") and is_web_url(url):
            candidates.append((0, url))
    if not candidates:
        return ""
    return max(candidates, key=lambda candidate: candidate[0])[1]


def published_time(entry: dict[str, Any]) -> datetime:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    now = timezone.now()
    if parsed is None:
        return now
    moment = datetime.fromtimestamp(calendar.timegm(parsed), tz=dt_timezone.utc)
    return min(moment, now)


def parse_feed(content: bytes, feed: Feed) -> list[ArticleData]:
    parsed = feedparser.parse(content)
    if parsed.bozo and not parsed.entries:
        raise ValueError("Could not read the feed.")
    items: list[ArticleData] = []
    for entry in parsed.entries:
        url = entry.get("link", "").strip()
        headline = clean_text(entry.get("title", ""))
        if not headline or not is_web_url(url):
            continue
        items.append(
            ArticleData(
                headline=headline[:HEADLINE_LIMIT],
                source=feed.source,
                summary=clean_text(entry.get("summary", ""))[:SUMMARY_LIMIT],
                url=url,
                image_url=pick_image(entry),
                published_at=published_time(entry),
                category=feed.category,
            )
        )
    return items


def save_articles(items: list[ArticleData], categories: dict[str, Category]) -> int:
    created_count = 0
    for item in items:
        article, created = Article.objects.get_or_create(
            url=item.url,
            defaults={
                "headline": item.headline,
                "source": item.source,
                "summary": item.summary,
                "image_url": item.image_url,
                "published_at": item.published_at,
                "category": categories[item.category],
            },
        )
        if created:
            created_count += 1
            continue
        article.headline = item.headline
        article.summary = item.summary
        article.image_url = item.image_url or article.image_url
        article.save(update_fields=["headline", "summary", "image_url", "fetched_at"])
    return created_count
