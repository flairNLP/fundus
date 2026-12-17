import datetime
import json
from typing import Any, Dict, Iterator, List, Optional

from lxml.etree import XPath

from fundus.parser import ArticleBody, BaseParser, Image, ParserProxy, attribute
from fundus.parser.utility import (
    extract_article_body_with_selector,
    generic_author_parsing,
    generic_date_parsing,
    image_extraction,
)


class ZwanzigMinutenParser(ParserProxy):
    class V1(BaseParser):
        VALID_UNTIL = datetime.date(2025, 10, 5)

        _summary_selector = XPath(
            "//div[@class='Article_elementLead__N3pGr']/p | (//div[@type='typeInfoboxSummary'])[1]//li"
        )
        _subheadline_selector = XPath("//section[@class='Article_body__60Liu']//h2[contains(@class, 'crosshead')]")
        _paragraph_selector = XPath("//div[@class='Article_elementTextblockarray__WNyan']/p")

        _upper_boundary_selector = XPath("//article")
        _caption_selector = XPath("./ancestor::figure//figcaption/span[@class='sc-d47814d6-2 bDLFoO']/p")
        _author_selector = XPath("./ancestor::figure//figcaption/span[@class='sc-d47814d6-3 bmEwwn']")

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
            return self.precomputed.meta.get("og:title")

        @attribute
        def images(self) -> List[Image]:
            return image_extraction(
                doc=self.precomputed.doc,
                paragraph_selector=self._paragraph_selector,
                upper_boundary_selector=self._upper_boundary_selector,
                caption_selector=self._caption_selector,
                author_selector=self._author_selector,
            )

    class V1_1(V1):
        VALID_UNTIL = datetime.date(2026, 9, 16)
        _summary_selector = XPath("//div[@type='lead']/p | //div[@type='infobox'][1]//li")
        _paragraph_selector = XPath("//section//p[@type='textBlockArray']")
        _subheadline_selector = XPath("//section//h2[@data-testid='Crosshead']")

        _caption_selector = XPath("./ancestor::figure//figcaption/span[@class='sc-b3c65b9d-2 drRlrY']")
        _author_selector = XPath("./ancestor::figure//figcaption/span[@class='sc-b3c65b9d-3 eEeXhh']")

    class V1_2(V1_1):
        _paragraph_selector = XPath(
            "//section//p[@type='textBlockArray'] "
            "| //section//div[@type='list']//li "
            "| //section/section[.//h2[@data-testid='Crosshead']]/p[not(ancestor::article) and normalize-space()] "
            "| //section/section[.//h2[@data-testid='Crosshead']]/div[not(ancestor::article)]/ul/li"
        )
        _upper_boundary_selector = XPath("//article | //section/section[.//h2[@data-testid='Crosshead']]")
        # caption and credit used generated (styled-components) class names that change with every build
        _caption_selector = XPath("./ancestor::figure//figcaption/span[1]")
        _author_selector = XPath("./ancestor::figure//figcaption/span[2]")

        _next_data_selector = XPath("//script[@id='__NEXT_DATA__']/text()")
        _placeholder_image_selector = XPath("//figure//img[not(normalize-space(@srcset))]")

        @staticmethod
        def _iter_next_data_images(node: Any) -> Iterator[Dict[str, Any]]:
            if isinstance(node, dict):
                if node.get("type") == "image" and isinstance(node.get("image"), dict):
                    yield node
                for value in node.values():
                    yield from ZwanzigMinutenParser.V1_2._iter_next_data_images(value)
            elif isinstance(node, list):
                for value in node:
                    yield from ZwanzigMinutenParser.V1_2._iter_next_data_images(value)

        def _base_setup(self, html: str) -> None:
            super()._base_setup(html)
            # Images are lazy-loaded: the server-rendered <img> only carries a placeholder, the actual image URLs
            # are only part of the __NEXT_DATA__ JSON. Fill the placeholders' srcset from there, matched by caption.
            if not (next_data := self._next_data_selector(self.precomputed.doc)):
                return
            try:
                data = json.loads(next_data[0])
            except json.JSONDecodeError:
                return
            srcsets: Dict[str, str] = {}
            for node in self._iter_next_data_images(data):
                image = node["image"]
                caption = (image.get("caption") or node.get("caption") or {}).get("text")
                variants = [
                    f"{variant['src']} {variant['width']}w"
                    for variant in (image.get("variants") or {}).values()
                    if isinstance(variant, dict) and variant.get("src") and variant.get("width")
                ]
                if caption and variants:
                    srcsets.setdefault(caption.strip(), ", ".join(variants))
            for img in self._placeholder_image_selector(self.precomputed.doc):
                if (srcset := srcsets.get((img.get("alt") or "").strip())) is not None:
                    img.set("srcset", srcset)
