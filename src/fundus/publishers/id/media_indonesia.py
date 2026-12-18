import datetime
import re
from typing import List, Optional

from lxml.cssselect import CSSSelector
from lxml.etree import XPath

from fundus.parser import BaseParser, Image, ParserProxy
from fundus.parser.base_parser import attribute
from fundus.parser.data import ArticleBody
from fundus.parser.utility import (
    apply_substitution_pattern_over_list,
    extract_article_body_with_selector,
    generic_author_parsing,
    generic_date_parsing,
    generic_nodes_to_text,
    generic_topic_parsing,
    image_extraction,
)


class MediaIndonesiaParser(ParserProxy):
    class V1(BaseParser):
        VALID_UNTIL = datetime.date(2026, 9, 17)
        _paragraph_selector = XPath("//div[@class='article']/p[(text() or span) and not(@class)]")
        _subheadline_selector = XPath(
            "//div[@class='article']/*[(self::p and (not(text() or @class) and strong)) or self::h2]"
        )

        _author_selector = CSSSelector("div.info > div.author-2")

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.bf_search("headline")

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                subheadline_selector=self._subheadline_selector,
                paragraph_selector=self._paragraph_selector,
            )

        @attribute
        def authors(self) -> List[str]:
            return apply_substitution_pattern_over_list(
                generic_author_parsing(generic_nodes_to_text(self._author_selector(self.precomputed.doc))),
                pattern=re.compile(r"^Media Indonesia$"),
                replacement="",
            )

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.bf_search("datePublished"))

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.meta.get("keywords"))

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                upper_boundary_selector=XPath("//h1"),
                author_selector=re.compile(r"\((?P<credits>[^(]+)\)$"),
            )

    class V1_1(V1):
        # AI-generated articles end with a disclaimer: <p>PENAFIAN</p><p>Artikel ini diolah ...</p>
        _paragraph_selector = XPath(
            "//div[@class='article']/p[(text() or span) and not(@class)]"
            "[not(normalize-space()='PENAFIAN' or preceding-sibling::p[normalize-space()='PENAFIAN'])] | "
            "//div[@class='article']/*[self::ul or self::ol]/li"
        )
        _subheadline_selector = XPath(
            "//div[@class='article']/*[(self::p and (not(text() or @class) and strong)) or self::h2 or self::h3 or self::h4]"
        )

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                image_selector=XPath("//figure//img | //div[@class='article']/*[self::h5 or self::p]/img"),
                upper_boundary_selector=XPath("//h1"),
                caption_selector=XPath("./ancestor::figure//figcaption | ./parent::h5"),
                author_selector=[re.compile(r"\((?P<credits>[^(]+)\)$"), re.compile(r"^(?P<credits>[^-]+?)\s*--")],
            )
