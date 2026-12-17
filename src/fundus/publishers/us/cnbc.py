import datetime
import json
import re
from typing import List, Optional

import lxml.html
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
        _closing_headline = (
            "starts-with(normalize-space(), 'Why trust CNBC Select')"
            " or starts-with(normalize-space(), 'QUESTIONS OR COMMENTS')"
        )
        _not_closing = f"[not(preceding-sibling::h2[1][{_closing_headline}])]"

        _bold_paragraph = (
            "p[strong and not(text() or .//a or starts-with(normalize-space(), 'This is breaking news')"
            " or starts-with(normalize-space(), 'Some links may require a subscription'))]"
        )

        _paragraph_selector = XPath(
            f"{_groups}{_not_closing}/p[text()]"
            f" | {_groups}{_not_closing}/{_bold_paragraph}"
            f" | {_groups}/div[contains(@class, 'ArticleBody-blockquote')][p/strong]/p"
            f" | {_groups}{_not_closing}/*[self::ul or self::ol]/li"
            f" | {_article_body}//div[contains(@class, 'FaqCard-styles-select-answer')]//p"
        )
        _subheadline_selector = XPath(
            f"{_article_body}/h2[not({_closing_headline})]"
            f" | {_article_body}/div[@class='ArticleBody-meteredPaywallPreview']/h2[not({_closing_headline})]"
            f" | {_article_body}//div[@class='group']/h3[contains(@class, 'smallSubtitle')]"
            f" | {_article_body}//div[contains(@class, 'FaqCard-styles-select-question')]//h3"
        )
        _key_points_selector: CSSSelector = CSSSelector("div.RenderKeyPoints-list li")
        _topic_bloat_pattern = re.compile(
            r"^(breaking news(:.*)?|business news|suppress zephr|select_monetized|investingclubsample|regwall-pro"
            r"|approved for apple)$",
            flags=re.IGNORECASE,
        )
        _image_data_pattern = re.compile(r'"tagName":"image","attributes":')

        def _base_setup(self, html: str) -> None:
            super()._base_setup(html)
            # inline images are lazy-loaded: the HTML only has a placeholder with the image id,
            # the URL is part of the page's embedded JSON state
            decoder = json.JSONDecoder()
            image_data = {}
            for match in self._image_data_pattern.finditer(html):
                try:
                    attributes, _ = decoder.raw_decode(html, match.end())
                except ValueError:
                    continue
                image_data[str(attributes.get("id"))] = attributes
            for embed in self.precomputed.doc.xpath("//div[starts-with(@id, 'ArticleBody-InlineImage-')]"):
                attributes = image_data.get(embed.get("id").rsplit("-", 1)[-1])
                placeholders = embed.xpath(".//div[contains(@class, 'InlineImage-imagePlaceholder')]")
                if not attributes or not attributes.get("url") or not placeholders:
                    continue
                image = lxml.html.Element("img", src=attributes["url"], alt=attributes.get("altText") or "")
                if attributes.get("width") and attributes.get("height"):
                    image.set("width", str(attributes["width"]))
                    image.set("height", str(attributes["height"]))
                placeholders[0].append(image)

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
            return generic_topic_parsing(self.precomputed.meta.get("keywords"), result_filter=self._topic_bloat_pattern)

        @attribute(validate=False)
        def key_points(self) -> List[str]:
            return [key_point.text_content() for key_point in self._key_points_selector(self.precomputed.doc)]

        @attribute
        def free_access(self) -> bool:
            # CNBC Investing Club and Pro articles are marked as not accessible for free
            return self.precomputed.ld.bf_search("isAccessibleForFree") is not False

        @attribute
        def images(self) -> List[Image]:
            # live blogs have no body paragraphs to place images against
            if not self._paragraph_selector(self.precomputed.doc):
                return []
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                upper_boundary_selector=XPath("//h1"),
                image_selector=XPath("//div[starts-with(@id, 'ArticleBody-InlineImage-')]//img"),
                caption_selector=XPath(
                    "./ancestor::div[@class='InlineImage-wrapper']//div[@class='InlineImage-imageEmbedCaption']"
                ),
                author_selector=XPath(
                    "./ancestor::div[@class='InlineImage-wrapper']//div[@class='InlineImage-imageEmbedCredit']"
                ),
            )
