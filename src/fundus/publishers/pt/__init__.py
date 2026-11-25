from fundus.publishers.base_objects import Publisher, PublisherGroup
from fundus.scraping.url import RSSFeed

from .the_portugal_news import ThePortugalNewsParser


class PT(metaclass=PublisherGroup):
    default_language = "pt"

    ThePortugalNews = Publisher(
        name="The Portugal News",
        domain="https://www.theportugalnews.com/",
        parser=ThePortugalNewsParser,
        # The news sitemaps are no longer updated (latest entries from 2025-08), so we rely on the
        # per-language RSS feeds instead.
        sources=[
            RSSFeed("https://www.theportugalnews.com/rss", languages={"en"}),
            RSSFeed("https://www.theportugalnews.com/de/rss", languages={"de"}),
            RSSFeed("https://www.theportugalnews.com/nl/rss", languages={"nl"}),
            RSSFeed("https://www.theportugalnews.com/fr/rss", languages={"fr"}),
            RSSFeed("https://www.theportugalnews.com/es/rss", languages={"es"}),
            RSSFeed("https://www.theportugalnews.com/it/rss", languages={"it"}),
            RSSFeed("https://www.theportugalnews.com/se/rss", languages={"se"}),
            RSSFeed("https://www.theportugalnews.com/ru/rss", languages={"ru"}),
            RSSFeed("https://www.theportugalnews.com/zh/rss", languages={"zh"}),
            RSSFeed("https://www.theportugalnews.com/tr/rss", languages={"tr"}),
            RSSFeed("https://www.theportugalnews.com/pt/rss"),
            RSSFeed("https://www.theportugalnews.com/ar/rss", languages={"ar"}),
            RSSFeed("https://www.theportugalnews.com/he/rss", languages={"he"}),
            RSSFeed("https://www.theportugalnews.com/pl/rss", languages={"pl"}),
            RSSFeed("https://www.theportugalnews.com/fi/rss", languages={"fi"}),
            RSSFeed("https://www.theportugalnews.com/br/rss", languages={"br"}),
        ],
        impersonate="chrome",
    )
