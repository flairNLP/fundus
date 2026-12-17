import datetime
import re
from typing import List, Optional

from lxml.cssselect import CSSSelector
from lxml.etree import XPath

from fundus.parser import ArticleBody, BaseParser, Image, ParserProxy, attribute
from fundus.parser.utility import (
    extract_article_body_with_selector,
    generic_author_parsing,
    generic_date_parsing,
    generic_topic_parsing,
    image_extraction,
)


class AnadoluAjansiParser(ParserProxy):
    class V1(BaseParser):
        VALID_UNTIL = datetime.date(2026, 4, 5)

        _summary_selector = CSSSelector("div.detay-bg > div > div > h4")
        _paragraph_selector = XPath(
            "//div[@class='detay-icerik']"
            "//h6[not(ancestor::div[@class='detay-paylas'])] | "
            "//div[@class='detay-icerik']//p"
        )
        _subheadline_selector = CSSSelector("div.detay-icerik > div:nth-child(2) > h3")
        _author_selector = CSSSelector("div.detay-bg > div > div > div > span:nth-child(1)")
        _date_selector = CSSSelector("div.detay-bg > div > div > div > span.tarih")

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                subheadline_selector=self._subheadline_selector,
                summary_selector=self._summary_selector,
            )

        @attribute
        def authors(self) -> List[str]:
            if authors_list := self._author_selector(self.precomputed.doc):
                if (content := authors_list[0].text) is None:
                    return []
                authors_str = content.replace("|", "")
                return generic_author_parsing(authors_str)
            return []

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            if date_nodes := self._date_selector(self.precomputed.doc):
                if (content := date_nodes[0].text) is None:
                    return None
                match = re.search(r"(\d{2}\.\d{2}\.\d{4})", content)
                if match is None:
                    return None
                return generic_date_parsing(match.group(1))
            return None

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.meta.get("og:title")

        @attribute
        def topics(self) -> List[str]:
            if keywords_ := (
                generic_topic_parsing(self.precomputed.meta.get("keywords"))
                or generic_topic_parsing(self.precomputed.ld.bf_search("keywords"))
            ):
                if "Anadolu Ajansı" in keywords_:
                    keywords_.remove("Anadolu Ajansı")
                return keywords_
            return []

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                image_selector=CSSSelector("div.row.detay.container > div.col-md-10 > img,div img[alt='']"),
                relative_urls=True,
            )

    class V2(BaseParser):
        VALID_UNTIL = datetime.date(2026, 7, 17)
        _paragraph_selector = XPath("//div[@dir]/p")
        _subheadline_selector = XPath("//div[@dir]/h2")
        _summary_selector = XPath("//span[contains(@class, 'text-descriptionColor')]")

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.xpath_search("//NewsArticle/headline", scalar=True)

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                summary_selector=self._summary_selector,
                subheadline_selector=self._subheadline_selector,
            )

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.xpath_search("//NewsArticle/datePublished", scalar=True))

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(self.precomputed.ld.xpath_search("//NewsArticle/author"))

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.ld.xpath_search("//NewsArticle/keywords"))

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                image_selector=XPath(
                    "//*[(self::div and @class='content-media-slider__media') or self::figure or self::p]/img"
                ),
                caption_selector=XPath("./ancestor::figure/figcaption"),
                author_selector=re.compile(r"(?i)Fotoğraf\s*:(?P<credits>.*)$"),
            )

    class V2_1(V2):
        # 'text-descriptionColor' is now also used by category labels of teasers below the article
        _summary_selector = XPath("//span[contains(@class, 'category-detail-description')]")

        # keywords are no longer provided by the site
        @attribute(deprecated=datetime.date(2026, 7, 18))
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.ld.xpath_search("//NewsArticle/keywords"))

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                lower_boundary_selector=XPath("(//div[@dir])[last()]/following::*[1]"),
                image_selector=XPath(
                    "//*[(self::div and @class='content-media-slider__media') or self::figure or self::p]/img"
                ),
                # the cover photo's credit ("Fotoğraf: ... / AA") sits next to the slider, not in a figcaption
                caption_selector=XPath(
                    "./ancestor::figure/figcaption"
                    " | ./ancestor::div[contains(@class, 'content-media-slider')]"
                    "//span[starts-with(normalize-space(), 'Fotoğraf')]"
                    # closing sections that are not part of the article: the "Why trust CNBC Select?" statement of CNBC Select and
                ),
                author_selector=re.compile(r"(?i)Fotoğraf\s*:(?P<credits>.*)$"),
            )
