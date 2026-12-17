import re
from datetime import date, datetime
from typing import List, Optional

from lxml.etree import XPath

from fundus.parser import ArticleBody, BaseParser, ParserProxy, attribute
from fundus.parser.data import Image
from fundus.parser.utility import (
    extract_article_body_with_selector,
    generic_author_parsing,
    generic_date_parsing,
    generic_nodes_to_text,
    generic_topic_parsing,
    image_extraction,
)


class KommersantParser(ParserProxy):
    class V1(BaseParser):
        VALID_UNTIL = date(2026, 10, 6)
        _summary_selector = XPath("//header/h2")
        _paragraph_selector = XPath(
            "//div[contains(@class, 'article_text_wrapper')]/p[not(contains(@class, 'document_authors') or (not(text()) and b))]"
        )

        _author_selector = XPath("//p[@class='doc__text document_authors']")

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                summary_selector=self._summary_selector,
            )

        @attribute
        def publishing_date(self) -> Optional[datetime]:
            return generic_date_parsing(self.precomputed.ld.bf_search("datePublished"))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.bf_search("headline")

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(generic_nodes_to_text(self._author_selector(self.precomputed.doc)))

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.meta.get("keywords"))

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                upper_boundary_selector=XPath("//header/h1"),
                image_selector=XPath("//figure//img[not(contains(@class, 'fallback'))]"),
                caption_selector=XPath("./ancestor::figure//figcaption/p"),
                author_selector=re.compile(r"(?i)Фото:(?P<credits>.+)"),
            )

    class V2(BaseParser):
        _summary_selector = XPath("//div[contains(@class, 'doc-preview')]//div[contains(@class, 'doc-subtitle')]")
        _paragraph_selector = XPath(
            "//div[contains(@class, 'article_text_wrapper')]//div[@class='doc-text-block__paragraph']"
            "[text()[normalize-space()] or not(a[b])]"
            " | //div[contains(@class, 'article_text_wrapper')]//li[contains(@class, 'doc-list-block__item')]"
            " | //div[contains(@class, 'article_text_wrapper')]//p[contains(@class, 'info-block__text')]"
        )
        _subheadline_selector = XPath(
            "//div[contains(@class, 'article_text_wrapper')]//*[self::h2 or self::h3 or self::h4]"
            "[not(ancestor::figure or ancestor::div[contains(@class, 'related-block')])]"
        )
        _topic_selector = XPath(
            "//div[contains(@class, 'doc-tag-group')]//a[contains(@class, 'tag-group-doc__button')]"
        )

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                summary_selector=self._summary_selector,
                subheadline_selector=self._subheadline_selector,
            )

        @attribute
        def publishing_date(self) -> Optional[datetime]:
            return generic_date_parsing(self.precomputed.ld.bf_search("datePublished"))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.bf_search("headline")

        @attribute
        def authors(self) -> List[str]:
            # unsigned news are attributed to the publication itself
            authors = generic_author_parsing(self.precomputed.ld.bf_search("author"))
            return [author for author in authors if author != "Коммерсантъ"]

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(generic_nodes_to_text(self._topic_selector(self.precomputed.doc)))

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                upper_boundary_selector=XPath("//h1[contains(@class, 'doc-title-block__title')]"),
                lower_boundary_selector=XPath("(//div[contains(@class, 'article_text_wrapper')]//*)[last()]"),
                image_selector=XPath(
                    "//div[contains(@class, 'article_text_wrapper')]"
                    "//figure[not(ancestor::div[contains(@class, 'related-block')])]//img"
                ),
                caption_selector=XPath("./ancestor::figure//p[contains(@class, 'photo-description__caption')]"),
                author_selector=XPath("./ancestor::figure//p[contains(@class, 'photo-description__credits')]"),
            )
