import datetime
from typing import List, Optional

from lxml.cssselect import CSSSelector
from lxml.etree import XPath

from fundus.parser import ArticleBody, BaseParser, ParserProxy, attribute
from fundus.parser.utility import (
    extract_article_body_with_selector,
    generic_author_parsing,
    generic_date_parsing,
    generic_topic_parsing,
)


class CNBCParser(ParserProxy):
    class V1(BaseParser):
        VALID_UNTIL = datetime.date(2026, 9, 6)
        _subheadline_selector: CSSSelector = CSSSelector("div[data-module = 'ArticleBody'] > h2")
        _paragraph_selector: XPath = XPath("//div[@data-module='ArticleBody'] / div[@class='group'] / p[text()]")
        _key_points_selector: CSSSelector = CSSSelector("div.RenderKeyPoints-list li")

        @attribute
        def body(self) -> Optional[ArticleBody]:
            body: ArticleBody = extract_article_body_with_selector(
                self.precomputed.doc,
                subheadline_selector=self._subheadline_selector,
                paragraph_selector=self._paragraph_selector,
            )
            return body

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(self.precomputed.ld.xpath_search("NewsArticle/author"))

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.xpath_search("NewsArticle/datePublished", scalar=True))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.xpath_search("NewsArticle/headline", scalar=True)

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.meta.get("keywords"))

        @attribute(validate=False)
        def key_points(self) -> List[str]:
            return [key_point.text_content() for key_point in self._key_points_selector(self.precomputed.doc)]

        """
        CNBC uses unconventional image loading, which is not supported at the time
        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                upper_boundary_selector=XPath("//h1[@class='ArticleHeader-headline']"),
                image_selector=XPath("//div[@class='InlineImage-wrapper']//img"),
                caption_selector=XPath("./ancestor::div[@class='InlineImage-wrapper']//div[@class='InlineImage-imageEmbedCaption']"),
                author_selector=XPath(
                    "./ancestor::div[@class='InlineImage-wrapper']//div[@class='InlineImage-imageEmbedCredit']")
            )
        """

    class V2(BaseParser):
        _article_body = "//div[@data-module='ArticleBody']"
        # the text sits in groups, since 2026 inside a metered paywall preview container
        _groups = (
            f"({_article_body}/div[@class='group'] | "
            f"{_article_body}/div[@class='ArticleBody-meteredPaywallPreview']/div[@class='group'])"
        )
        # CNBC Select closes every article with the same "Why trust CNBC Select?" statement
        _not_trust_box = "[not(preceding-sibling::h2[1][starts-with(normalize-space(), 'Why trust CNBC Select')])]"

        _paragraph_selector = XPath(
            f"{_groups}{_not_trust_box}/p[text()]"
            f" | {_groups}{_not_trust_box}/*[self::ul or self::ol]/li"
            f" | {_article_body}//div[contains(@class, 'FaqCard-styles-select-answer')]//p"
        )
        _subheadline_selector = XPath(
            f"{_article_body}/h2[not(starts-with(normalize-space(), 'Why trust CNBC Select'))]"
            f" | {_article_body}/div[@class='ArticleBody-meteredPaywallPreview']/h2"
            f" | {_article_body}//div[@class='group']/h3[contains(@class, 'smallSubtitle')]"
            f" | {_article_body}//div[contains(@class, 'FaqCard-styles-select-question')]//h3"
        )
        _key_points_selector: CSSSelector = CSSSelector("div.RenderKeyPoints-list li")

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                subheadline_selector=self._subheadline_selector,
                paragraph_selector=self._paragraph_selector,
            )

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(self.precomputed.ld.xpath_search("NewsArticle/author"))

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.xpath_search("NewsArticle/datePublished", scalar=True))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.xpath_search("NewsArticle/headline", scalar=True)

        @attribute
        def topics(self) -> List[str]:
            return generic_topic_parsing(self.precomputed.meta.get("keywords"))

        @attribute(validate=False)
        def key_points(self) -> List[str]:
            return [key_point.text_content() for key_point in self._key_points_selector(self.precomputed.doc)]

        @attribute
        def free_access(self) -> bool:
            # CNBC Investing Club and Pro articles are marked as not accessible for free
            return self.precomputed.ld.bf_search("isAccessibleForFree") is not False
