import datetime
import json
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

# Newsletter promos (paragraphs or headings) link to the newsletter sign-up. Newsletter columns (e.g. Inside Football,
# DriveSmart) end with a trailer: their last heading (an <hr>, a div > h2 or a bold paragraph), followed by paragraphs
# linking to the sign-up or the newsletter's landing page. Agency articles end with a line of underscores followed by
# credits.
_signup_link = "a[re:test(@href, '^/(subscribe/newsletter|newsletters)')]"
_newsletter_link = "a[re:test(@href, '^/(subscribe/newsletter|newsletters)|-newsletter-email-')]"
_heading = (
    "self::hr or self::div[h2[normalize-space()]] or self::p[strong and normalize-space() = normalize-space(strong)]"
)
_trailer_start = (
    r"self::p[re:test(., '^\s*_+\s*$')]"
    f" or (({_heading}) and following-sibling::p[.//{_newsletter_link}] and not(following-sibling::*[{_heading}]))"
)
_not_in_trailer = (
    "not(ancestor-or-self::*[parent::div[@id='main']]"
    f"[self::*[{_trailer_start}] or preceding-sibling::*[{_trailer_start}]])"
)
# IndyBest reviews end with a section about the reviewers, after a heading "Why you can trust ..."
_after_trust_heading = "preceding-sibling::h2[1][starts-with(normalize-space(), 'Why you can trust')]"
_regex_namespace = {"re": "http://exslt.org/regular-expressions"}


class TheIndependentParser(ParserProxy):
    class V1(BaseParser):
        # Standard articles are contained in div#main. Bulletin articles consist of a bullet list following the
        # headline, which is only wrapped in div#main since ~09/2025. IndyBest reviews are either standard articles
        # or split into div#product-top-content, one container per reviewed product and div#product-bottom-content.
        # the standfirst follows the headline either as a <p>, as an <h2> (agency articles) or wrapped in a <div>
        _summary_selector = XPath(
            "//header[@id='articleHeader']//h1/following-sibling::*[normalize-space()][1]"
            "[self::p or self::h2 or self::div]"
        )
        _subheadline_selector = XPath(
            f"""
            (
                //div[@id='main']/div[not(contains(@class, 'related'))]/*[(self::h2 or self::h3) and normalize-space()]
                | //div[@id='product-top-content']/h2
                | //div[@id='product-top-content']//article//header/h3
                | //*[starts-with(@id, 'productId_')]/header//h2
                | //div[@id='product-bottom-content']/div/h2[not(starts-with(normalize-space(), 'Why you can trust'))]
                | //div[@id='product-bottom-content']/div/h3[not({_after_trust_heading})]
            )[not(.//{_signup_link})][{_not_in_trailer}]
            """,
            namespaces=_regex_namespace,
        )
        _paragraph_selector = XPath(
            f"""
            (
                //div[@id='main']/p
                | //div[@id='main']/div/*[(self::ul or self::ol) and not(@class)]/li
                | //div[.//h1]/following-sibling::div/ul[not(@class)]/li
                | //div[@id='product-top-content']/p
                | //div[@id='product-top-content']/*[(self::ul or self::ol) and not(@class)]/li
                | //div[@id='product-top-content']//article//header/following-sibling::div//p
                | //*[starts-with(@id, 'productId_')]//div[contains(@id, '_content__')]//p
                | //div[@id='product-bottom-content']/div/p[not({_after_trust_heading})]
                | //div[@id='product-bottom-content']/div/*[(self::ul or self::ol) and not(@class)]/li
            )[not(re:test(., '^\\s*Read more:') or .//{_signup_link})][{_not_in_trailer}]
            """,
            namespaces=_regex_namespace,
        )

        # product headings of IndyBest reviews are prefixed with their rank, e.g. <h2><div>1</div>Product</h2>
        _heading_rank_filter = XPath("self::div[parent::h2]")

        _topic_bloat_pattern = re.compile(
            r"^(Internal\b.*|Bulletin|The Conversation|PA Ready|Independent Premium|indybest)$", re.IGNORECASE
        )

        @attribute
        def body(self) -> Optional[ArticleBody]:
            return extract_article_body_with_selector(
                self.precomputed.doc,
                summary_selector=self._summary_selector,
                subheadline_selector=self._subheadline_selector,
                paragraph_selector=self._paragraph_selector,
                tag_filter=self._heading_rank_filter,
            )

        @attribute
        def publishing_date(self) -> Optional[datetime.datetime]:
            return generic_date_parsing(self.precomputed.ld.bf_search("datePublished"))

        @attribute
        def authors(self) -> List[str]:
            return generic_author_parsing(self.precomputed.ld.bf_search("author"))

        @attribute
        def title(self) -> Optional[str]:
            return self.precomputed.ld.bf_search("headline")

        @attribute
        def topics(self) -> List[str]:
            keywords = self.precomputed.meta.get("keywords")
            if keywords and keywords.lstrip().startswith("["):
                # keywords are given either comma separated or as JSON encoded array, e.g. '["Florida","Miami"]'
                keywords = json.loads(keywords)
            return generic_topic_parsing(keywords, result_filter=self._topic_bloat_pattern)

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                # div.hero-video-player is an unrelated ex.co video ad, whose thumbnail would become the cover image
                image_selector=CSSSelector(
                    "figure > div:not(.hero-video-player) > img, div[data-gallery-length] > img, figure > img,"
                    # product photos of IndyBest reviews
                    "div.js-product-left-card-summary > div > img, div#product-top-content article > div > div > img"
                ),
                upper_boundary_selector=XPath("//article | //div[@id='main'] | //div[@id='articleContent']"),
                author_selector=re.compile(r"(?P<credits>(\([^)]*\)\s?)+$)"),
            )
