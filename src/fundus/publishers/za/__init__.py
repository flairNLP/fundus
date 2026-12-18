from fundus.publishers.base_objects import Publisher, PublisherGroup
from fundus.publishers.za.daily_maverick import DailyMaverickParser
from fundus.publishers.za.dizindaba import DizindabaParser
from fundus.publishers.za.eyethu_news import EyethuNewsParser
from fundus.publishers.za.ilanga import IlangaParser
from fundus.publishers.za.independent_online import IndependentOnlineParser
from fundus.publishers.za.the_citizen import TheCitizenParser
from fundus.publishers.za.times_live import TimesLiveParser
from fundus.scraping.filter import inverse, regex_filter
from fundus.scraping.url import NewsMap, RSSFeed, Sitemap


class ZA(metaclass=PublisherGroup):
    default_language = "en"

    DailyMaverick = Publisher(
        name="Daily Maverick",
        domain="https://www.dailymaverick.co.za/",
        parser=DailyMaverickParser,
        sources=[
            NewsMap("https://www.dailymaverick.co.za/news-sitemap.xml"),
            Sitemap(
                "https://www.dailymaverick.co.za/sitemap_index.xml",
                sitemap_filter=inverse(regex_filter("article-sitemap")),
            ),
        ],
    )

    EyethuNews = Publisher(
        name="Eyethu News",
        domain="https://www.eyethunews.co.za/",
        parser=EyethuNewsParser,
        sources=[
            Sitemap(
                "https://eyethunews.co.za/sitemap.xml",
                sitemap_filter=inverse(regex_filter("/post-sitemap")),
                languages={"zu"},
                reverse=True,
            ),
        ],
    )

    TimesLive = Publisher(
        name="Times Live",
        domain="https://www.timeslive.co.za/",
        parser=TimesLiveParser,
        sources=[
            RSSFeed("https://www.timeslive.co.za/arc/outboundfeeds/google-news-feed/"),
            NewsMap("https://www.timeslive.co.za/arc/outboundfeeds/sitemap-news-index/"),
            Sitemap("https://www.timeslive.co.za/arc/outboundfeeds/sitemap-index/"),
            Sitemap("https://www.timeslive.co.za/arc/outboundfeeds/sitemap-section-index/"),
        ],
    )

    Dizindaba = Publisher(
        name="Dizindaba",
        domain="https://www.dizindaba.co.za/",
        parser=DizindabaParser,
        sources=[
            Sitemap(
                "https://dizindaba.co.za/sitemap_index.xml",
                sitemap_filter=inverse(regex_filter("post-sitemap")),
                languages={"xh"},
                reverse=True,
            )
        ],
    )

    DurbanLocal = Publisher(
        name="Durban Local",
        domain="https://durbanlocal.co.za/",
        parser=IndependentOnlineParser,
        sources=[
            Sitemap(
                "https://durbanlocal.co.za/sitemap.xml",
                sitemap_filter=inverse(regex_filter(r"/sitemap/archive/")),
            ),
        ],
        url_filter=inverse(regex_filter(r"/\d{4}-\d{2}-\d{2}-|-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}/?$")),
    )

    Ilanga = Publisher(
        name="Ilanga",
        domain="https://www.ilanganews.co.za/",
        parser=IlangaParser,
        sources=[
            Sitemap(
                "https://ilanganews.co.za/wp-sitemap.xml",
                sitemap_filter=inverse(regex_filter("-posts-post-")),
                languages={"zu"},
            ),
        ],
    )

    Isolezwe = Publisher(
        name="Isolezwe",
        domain="https://isolezwe.co.za/",
        parser=IndependentOnlineParser,
        sources=[
            Sitemap(
                "https://isolezwe.co.za/sitemap/", sitemap_filter=inverse(regex_filter("/isolezwe/")), languages={"zu"}
            ),
        ],
        url_filter=inverse(
            regex_filter(r"/\d{4}-\d{2}-\d{2}-|-\d{6,}/?$|-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}/?$")
        ),
        deprecated_domains=["https://www.isolezwe.co.za/"],
    )

    IsolezweLesiXhosa = Publisher(
        name="Isolezwe LesiXhosa",
        domain="https://isolezwelesixhosa.co.za/",
        parser=IndependentOnlineParser,
        sources=[
            NewsMap("https://isolezwelesixhosa.co.za/sitemap-news.xml", languages={"xh"}),
            Sitemap(
                "https://isolezwelesixhosa.co.za/sitemap.xml",
                sitemap_filter=inverse(regex_filter(r"/sitemap/archive/")),
                languages={"xh"},
            ),
        ],
        url_filter=inverse(
            regex_filter(r"/\d{4}-\d{2}-\d{2}-|-\d{6,}/?$|-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}/?$")
        ),
        deprecated_domains=["https://www.isolezwelesixhosa.co.za/"],
    )

    TheCitizen = Publisher(
        name="The Citizen",
        domain="https://www.citizen.co.za/",
        parser=TheCitizenParser,
        sources=[
            Sitemap(
                "https://www.citizen.co.za/sitemap_index.xml",
                reverse=True,
                sitemap_filter=inverse(regex_filter("/post-sitemap")),
            ),
        ],
    )
