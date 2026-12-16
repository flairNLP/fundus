import datetime
import re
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


class MallorcaZeitungParser(ParserProxy):
    class V1(BaseParser):
        VALID_UNTIL = datetime.date(2026, 12, 1)
        _paragraph_selector = XPath("//div[@data-aida-text]//p[contains(@class,'ft-text')]")
        _subheadline_selector = XPath("//div[@data-aida-text]//h2[not(@itemprop)]")
        _summary_selector = XPath("//header//h2")

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                subheadline_selector=self._subheadline_selector,
                summary_selector=self._summary_selector,
            )

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.bf_search("datePublished"))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.meta.get("og:title")

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(self.precomputed.ld.bf_search("author"))

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.ld.bf_search("keywords"))

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                upper_boundary_selector=self._summary_selector,
                caption_selector=XPath("./ancestor::figure//figcaption"),
                author_selector=re.compile(r"[/|](?P<credits>.+)"),
            )

    class V1_1(V1):
        # Info boxes (ft-mol-boxInfo) hold contact details and links next to the article text
        _paragraph_selector = XPath(
            "//div[@data-aida-text]//p[contains(@class,'ft-text')]"
            "[not(ancestor::div[contains(@class,'ft-mol-boxInfo')])] | "
            "//div[@data-aida-text]//ul[contains(@class,'ft-list--primary')]/li"
        )
        _subheadline_selector = XPath(
            "//div[@data-aida-text]//*[self::h2 or self::h3][not(@itemprop)]"
            "[not(ancestor::div[contains(@class,'ft-mol-boxInfo') or contains(@class,'ft-mol-tagsNews')])]"
        )
        # The masthead now also uses h2 inside a <header>, restrict to the article's subtitle
        _summary_selector = XPath("//header//h2[contains(@class,'ft-mol-subtitle')]")

        _gallery = "ancestor::div[contains(@class,'ft-mol-multimedia--gallery')]"

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                image_selector=XPath(f"//figure//img | //img[{self._gallery}]"),
                upper_boundary_selector=self._summary_selector,
                caption_selector=XPath(f"./ancestor::figure//figcaption | ./{self._gallery}//h4"),
                author_selector=re.compile(r"[/|](?P<credits>.+)"),
            )
