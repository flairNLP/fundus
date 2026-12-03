from fundus.publishers.base_objects import Publisher, PublisherGroup
from fundus.scraping.url import RSSFeed, Sitemap

from ...scraping.filter import inverse, regex_filter
from .the_portugal_news import ThePortugalNewsParser


class PT(metaclass=PublisherGroup):
    default_language = "pt"

    ThePortugalNews = Publisher(
        name="The Portugal News",
        domain="https://www.theportugalnews.com/",
        parser=ThePortugalNewsParser,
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
            # Note that the sitemaps are no longer updated, but can provide articles from 01.2025 - 08.2025
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-en.xml")),
                languages={"en"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-de.xml")),
                languages={"de"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-nl.xml")),
                languages={"nl"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-fr.xml")),
                languages={"fr"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-es.xml")),
                languages={"es"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-it.xml")),
                languages={"it"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-se.xml")),
                languages={"se"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-ru.xml")),
                languages={"ru"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-zh.xml")),
                languages={"zh"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-tr.xml")),
                languages={"tr"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-pt.xml")),
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-ar.xml")),
                languages={"ar"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-he.xml")),
                languages={"he"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-pl.xml")),
                languages={"pl"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-fi.xml")),
                languages={"fi"},
            ),
            Sitemap(
                "https://www.theportugalnews.com/sitemap-news.xml",
                sitemap_filter=inverse(regex_filter("news-br.xml")),
                languages={"br"},
            ),
        ],
        impersonate="chrome",
    )
