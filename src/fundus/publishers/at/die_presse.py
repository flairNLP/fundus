import datetime
from typing import List, Optional

from lxml.etree import XPath

from fundus.parser import ArticleBody, BaseParser, Image, ParserProxy, attribute
from fundus.parser.utility import (
    extract_article_body_with_selector,
    generic_author_parsing,
    generic_date_parsing,
    generic_topic_parsing,
    image_extraction,
)


class DiePresseParser(ParserProxy):
    class V1(BaseParser):
        VALID_UNTIL = datetime.date(2026, 9, 16)
        _paragraph_selector = XPath(
            r"//div[@id='article-body']/p[text() and not(@class or re:test(string(.), '^\s*\(.+\)\s*$'))]",
            namespaces={"re": "http://exslt.org/regular-expressions"},
        )
        _summary_selector = XPath("//p[@class='lead']")
        _subheadline_selector = XPath("//div[@id='article-body']//h2[not(@class)]")

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                summary_selector=self._summary_selector,
                subheadline_selector=self._subheadline_selector,
                paragraph_selector=self._paragraph_selector,
            )

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(self.precomputed.ld.bf_search("author"))

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.bf_search("datePublished"))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.bf_search("headline")

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.meta.get("keywords"))

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                caption_selector=XPath("./ancestor::figure//figcaption//span[not(@class)]"),
                author_selector=XPath("./ancestor::figure//figcaption//span[@class]"),
            )

    class V2(BaseParser):
        _text_containers = (
            "(//div[@id='article-body'] | //div[@id='article-body']/div[contains(@class, 'premium-content')])"
        )
        _fact_box = (
            "//div[@id='article-body']//div[contains(@class, 'fm-box')]"
            "[not(h2[contains(@class, 'fm-box__title') and normalize-space()='Hinweis'])]"
        )

        _paragraph_selector = XPath(
            rf"{_text_containers}/p[normalize-space() and not(@class or re:test(string(.), '^\s*\(.+\)\s*$'))]"
            f" | {_text_containers}/*[self::ul or self::ol]/li"
            f" | {_fact_box}/p[normalize-space()]"
            f" | {_fact_box}/*[self::ul or self::ol]/li",
            namespaces={"re": "http://exslt.org/regular-expressions"},
        )
        _summary_selector = XPath("//p[@class='lead']")
        _subheadline_selector = XPath(
            f"//div[@id='article-body']//h2[not(@class)] | {_fact_box}/h2[contains(@class, 'fm-box__title')]"
        )

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                summary_selector=self._summary_selector,
                subheadline_selector=self._subheadline_selector,
                paragraph_selector=self._paragraph_selector,
            )

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(self.precomputed.ld.bf_search("author"))

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.bf_search("datePublished"))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.bf_search("headline")

        @attribute
        def free_access(self) -> bool:
            return self.precomputed.ld.bf_search("isAccessibleForFree") is not False

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                caption_selector=XPath("./ancestor::figure//figcaption//span[not(@class)]"),
                author_selector=XPath("./ancestor::figure//figcaption//span[@class]"),
            )
