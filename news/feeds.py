from typing import NamedTuple


class CategoryInfo(NamedTuple):
    name: str
    slug: str


class Feed(NamedTuple):
    source: str
    url: str
    category: str


CATEGORIES: tuple[CategoryInfo, ...] = (
    CategoryInfo("UK", "uk"),
    CategoryInfo("World", "world"),
    CategoryInfo("Politics", "politics"),
    CategoryInfo("Business", "business"),
    CategoryInfo("Technology", "technology"),
    CategoryInfo("Science", "science"),
    CategoryInfo("Sport", "sport"),
    CategoryInfo("Entertainment", "entertainment"),
)

BBC = "BBC News"
GUARDIAN = "The Guardian"
SKY = "Sky News"
INDEPENDENT = "The Independent"

FEEDS: tuple[Feed, ...] = (
    Feed(BBC, "https://feeds.bbci.co.uk/news/uk/rss.xml", "uk"),
    Feed(BBC, "https://feeds.bbci.co.uk/news/world/rss.xml", "world"),
    Feed(BBC, "https://feeds.bbci.co.uk/news/politics/rss.xml", "politics"),
    Feed(BBC, "https://feeds.bbci.co.uk/news/business/rss.xml", "business"),
    Feed(BBC, "https://feeds.bbci.co.uk/news/technology/rss.xml", "technology"),
    Feed(BBC, "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", "science"),
    Feed(BBC, "https://feeds.bbci.co.uk/sport/rss.xml", "sport"),
    Feed(BBC, "https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml", "entertainment"),
    Feed(GUARDIAN, "https://www.theguardian.com/uk-news/rss", "uk"),
    Feed(GUARDIAN, "https://www.theguardian.com/world/rss", "world"),
    Feed(GUARDIAN, "https://www.theguardian.com/politics/rss", "politics"),
    Feed(GUARDIAN, "https://www.theguardian.com/uk/business/rss", "business"),
    Feed(GUARDIAN, "https://www.theguardian.com/uk/technology/rss", "technology"),
    Feed(GUARDIAN, "https://www.theguardian.com/science/rss", "science"),
    Feed(GUARDIAN, "https://www.theguardian.com/uk/sport/rss", "sport"),
    Feed(GUARDIAN, "https://www.theguardian.com/uk/culture/rss", "entertainment"),
    Feed(SKY, "https://feeds.skynews.com/feeds/rss/uk.xml", "uk"),
    Feed(SKY, "https://feeds.skynews.com/feeds/rss/world.xml", "world"),
    Feed(SKY, "https://feeds.skynews.com/feeds/rss/politics.xml", "politics"),
    Feed(SKY, "https://feeds.skynews.com/feeds/rss/business.xml", "business"),
    Feed(SKY, "https://feeds.skynews.com/feeds/rss/technology.xml", "technology"),
    Feed(SKY, "https://feeds.skynews.com/feeds/rss/entertainment.xml", "entertainment"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/news/uk/rss", "uk"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/news/world/rss", "world"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/news/uk/politics/rss", "politics"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/news/business/rss", "business"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/tech/rss", "technology"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/news/science/rss", "science"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/sport/rss", "sport"),
    Feed(INDEPENDENT, "https://www.independent.co.uk/arts-entertainment/rss", "entertainment"),
)
