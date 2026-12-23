"""Unit tests for pure BS4 HTML parser and product normalization (zero network)."""

from __future__ import annotations

from pathlib import Path

import pytest

from object_scraper.domain.enums import ScrapingQualityStatus
from object_scraper.domain.normalization import normalize_product_draft
from object_scraper.infrastructure.parsers.html_parser import HtmlProductParser

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


@pytest.mark.unit
def test_parse_jsonld_vietnamese_product() -> None:
    html = (FIXTURES / "product_jsonld.html").read_text(encoding="utf-8")
    parser = HtmlProductParser()
    draft = parser.parse(html, "https://shop.test/old", "https://shop.test/product/x1", 200)
    norm = normalize_product_draft(draft)

    assert draft.page_title == "Ghế Công Thái Học X1 | Test Store"
    assert norm.product_name == "Ghế Công Thái Học X1"
    assert norm.category == "Nội thất văn phòng"
    assert norm.material == "Lưới đàn hồi & Hợp kim nhôm"
    assert norm.color == "Đen nhám"
    assert norm.weight == "14.5 kg"
    assert norm.dimensions == "width: 65 cm × height: 120 cm"
    assert norm.product_features == ["Tựa đầu điều chỉnh 3D", "Tay vịn gập gọn"]
    assert norm.attribute_sources["material"] == "json_ld"
    assert norm.scraping_status == ScrapingQualityStatus.COMPLETE
    assert norm.source_url == "https://shop.test/old"
    assert norm.final_url == "https://shop.test/product/x1"
    assert "https://shop.test/images/chair-main.jpg" in [i.image_url for i in norm.images]


@pytest.mark.unit
def test_missing_attributes_never_fabricated() -> None:
    html = (FIXTURES / "product_table_missing.html").read_text(encoding="utf-8")
    draft = HtmlProductParser().parse(
        html, "https://shop.test/table", "https://shop.test/table", 200
    )
    norm = normalize_product_draft(draft)

    assert norm.product_name == "Minimalist Oak Coffee Table"
    assert norm.material == "Solid Oak Wood"
    assert norm.dimensions == "120 x 60 x 45 cm"
    # Absent fields MUST stay None / empty
    assert norm.weight is None
    assert norm.color is None
    assert norm.category is None
    assert norm.product_features == []
    assert norm.images == []


@pytest.mark.unit
def test_lazy_images_srcset_and_dedup() -> None:
    html = (FIXTURES / "product_lazy_images.html").read_text(encoding="utf-8")
    draft = HtmlProductParser().parse(html, "https://shop.test/lamp", "https://shop.test/lamp", 200)
    urls = [i.image_url for i in draft.images]

    assert "https://shop.test/media/lamp-front.jpg" in urls
    assert "https://shop.test/media/lamp-hd.jpg" in urls
    assert len(urls) == len(set(urls))
    assert not any("pixel" in u or u.startswith("data:") for u in urls)


@pytest.mark.unit
def test_malformed_and_empty_html_handled_safely() -> None:
    parser = HtmlProductParser()
    malformed = (FIXTURES / "product_malformed_xss.html").read_text(encoding="utf-8")
    draft = parser.parse(malformed, "https://shop.test/bad", "https://shop.test/bad", 200)
    norm = normalize_product_draft(draft)
    assert norm.product_name is not None
    assert "alert(" not in (draft.main_text or "")

    empty = normalize_product_draft(
        parser.parse("", "https://shop.test/e", "https://shop.test/e", 200)
    )
    assert empty.scraping_status == ScrapingQualityStatus.EMPTY
    assert empty.product_name is None


@pytest.mark.unit
def test_dedup_key_and_content_hash_stable_across_tracking_params() -> None:
    html = (FIXTURES / "product_jsonld.html").read_text(encoding="utf-8")
    parser = HtmlProductParser()
    p1 = normalize_product_draft(
        parser.parse(html, "https://shop.test/x1?utm_source=a", "https://shop.test/x1?utm_source=a")
    )
    p2 = normalize_product_draft(
        parser.parse(html, "https://shop.test/x1?fbclid=b", "https://shop.test/x1?fbclid=b")
    )
    assert p1.product_key == p2.product_key
    assert p1.content_hash == p2.content_hash
