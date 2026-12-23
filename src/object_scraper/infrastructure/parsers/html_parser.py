"""Pure BeautifulSoup4 HTML product, metadata, JSON-LD, and image extractor (zero network)."""

from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup, Tag

from object_scraper.domain.models import ProductDraft, ProductImageData

_ATTR_KEY_ALIASES: dict[str, tuple[str, ...]] = {
    "category": ("category", "product type", "danh mục", "loại sản phẩm", "type"),
    "material": ("material", "materials", "fabric", "composition", "vật liệu", "chất liệu"),
    "dimensions": (
        "dimensions",
        "dimension",
        "size",
        "measurements",
        "kích thước",
        "quy cách",
    ),
    "weight": ("weight", "net weight", "gross weight", "mass", "trọng lượng", "khối lượng"),
    "color": ("color", "colour", "finish", "màu sắc", "màu"),
}

_TRACKING_IMG_HINTS = ("pixel", "tracker", "analytics", "beacon", "spacer", "1x1", "blank.gif")


def _clean_text(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = re.sub(r"\s+", " ", value).strip()
    return cleaned or None


def _pick_parser() -> str:
    try:
        import lxml  # noqa: F401

        return "lxml"
    except ImportError:
        return "html.parser"


def _flatten_json_ld(node: Any) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if isinstance(node, list):
        for elem in node:
            items.extend(_flatten_json_ld(elem))
    elif isinstance(node, dict):
        if "@graph" in node and isinstance(node["@graph"], list):
            items.extend(_flatten_json_ld(node["@graph"]))
        else:
            items.append(node)
    return items


def _extract_json_ld(soup: BeautifulSoup) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for script in soup.find_all("script", attrs={"type": re.compile(r"ld\+json", re.I)}):
        raw = script.string or script.get_text() or ""
        raw = raw.strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            continue
        results.extend(_flatten_json_ld(parsed))
    return results


def _find_product_json_ld(objects: list[dict[str, Any]]) -> dict[str, Any] | None:
    for obj in objects:
        t = obj.get("@type")
        if isinstance(t, str) and "product" in t.lower():
            return obj
        if isinstance(t, list) and any("product" in str(x).lower() for x in t):
            return obj
    return None


def _str_from_jsonld(val: Any) -> str | None:
    if isinstance(val, str):
        return _clean_text(val)
    if isinstance(val, int | float):
        return str(val)
    if isinstance(val, dict):
        if "value" in val:
            unit = val.get("unitText") or val.get("unitCode") or ""
            return _clean_text(f"{val['value']} {unit}")
        if "name" in val:
            return _clean_text(str(val["name"]))
    return None


def _best_srcset_url(srcset: str) -> str | None:
    candidates: list[tuple[float, str]] = []
    for part in srcset.split(","):
        tokens = part.strip().split()
        if not tokens:
            continue
        url = tokens[0]
        score = 1.0
        if len(tokens) > 1:
            descriptor = tokens[1].lower()
            if descriptor.endswith(("w", "x")):
                try:
                    score = float(descriptor[:-1])
                except ValueError:
                    score = 1.0
        candidates.append((score, url))
    if not candidates:
        return None
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    return candidates[0][1]


def _resolve_valid_image_url(raw_url: str | None, base_url: str) -> str | None:
    if not raw_url:
        return None
    trimmed = raw_url.strip()
    if not trimmed or trimmed.lower().startswith(("data:", "javascript:", "blob:")):
        return None
    resolved = urljoin(base_url, trimmed)
    parts = urlsplit(resolved)
    if parts.scheme.lower() not in {"http", "https"} or not parts.netloc:
        return None
    lowered = resolved.lower()
    if any(hint in lowered for hint in _TRACKING_IMG_HINTS):
        return None
    return resolved


def _match_canonical_field(label: str) -> str | None:
    lowered = label.strip().lower().rstrip(":")
    for canonical, aliases in _ATTR_KEY_ALIASES.items():
        if lowered in aliases or any(alias == lowered for alias in aliases):
            return canonical
    for canonical, aliases in _ATTR_KEY_ALIASES.items():
        if any(alias in lowered for alias in aliases):
            return canonical
    return None


def _extract_spec_pairs(soup: BeautifulSoup) -> list[tuple[str, str, str]]:
    pairs: list[tuple[str, str, str]] = []
    for tr in soup.find_all("tr"):
        cells = tr.find_all(["th", "td"], recursive=False)
        if len(cells) >= 2:
            k = _clean_text(cells[0].get_text(" ", strip=True))
            v = _clean_text(cells[1].get_text(" ", strip=True))
            if k and v and len(k) <= 80:
                pairs.append((k, v, "html_table"))
    for dl in soup.find_all("dl"):
        dts = dl.find_all("dt")
        dds = dl.find_all("dd")
        for dt, dd in zip(dts, dds, strict=False):
            k = _clean_text(dt.get_text(" ", strip=True))
            v = _clean_text(dd.get_text(" ", strip=True))
            if k and v and len(k) <= 80:
                pairs.append((k, v, "html_dl"))
    for li in soup.find_all("li"):
        text = _clean_text(li.get_text(" ", strip=True))
        if text and ":" in text:
            k, v = text.split(":", 1)
            k_clean = _clean_text(k)
            v_clean = _clean_text(v)
            if k_clean and v_clean and len(k_clean) <= 50 and _match_canonical_field(k_clean):
                pairs.append((k_clean, v_clean, "html_list"))
    return pairs


def _extract_images(
    soup: BeautifulSoup,
    base_url: str,
    og_metadata: dict[str, str],
    product_ld: dict[str, Any] | None,
) -> list[ProductImageData]:
    images: list[ProductImageData] = []
    seen: set[str] = set()

    def _add(
        raw_url: str | None, *, alt: str | None = None, source: str, primary: bool = False
    ) -> None:
        resolved = _resolve_valid_image_url(raw_url, base_url)
        if not resolved or resolved in seen:
            return
        seen.add(resolved)
        images.append(
            ProductImageData(
                image_url=resolved,
                alt_text=_clean_text(alt),
                is_primary=primary or len(images) == 0,
                position=len(images),
                source=source,
            )
        )

    # 1. JSON-LD images
    if product_ld and "image" in product_ld:
        ld_img = product_ld["image"]
        if isinstance(ld_img, str):
            _add(ld_img, source="json_ld", primary=True)
        elif isinstance(ld_img, dict):
            _add(ld_img.get("url") or ld_img.get("contentUrl"), source="json_ld", primary=True)
        elif isinstance(ld_img, list):
            for entry in ld_img:
                if isinstance(entry, str):
                    _add(entry, source="json_ld")
                elif isinstance(entry, dict):
                    _add(entry.get("url") or entry.get("contentUrl"), source="json_ld")

    # 2. OpenGraph image
    for og_key in ("og:image", "og:image:secure_url"):
        if og_key in og_metadata:
            _add(og_metadata[og_key], source="opengraph")

    # 3. <picture><source srcset=...> and <img> tags
    for source_tag in soup.find_all("source"):
        srcset = source_tag.get("srcset")
        if isinstance(srcset, str):
            _add(_best_srcset_url(srcset), source="html_picture")

    for img in soup.find_all("img"):
        if not isinstance(img, Tag):
            continue
        width = str(img.get("width") or "").strip()
        height = str(img.get("height") or "").strip()
        if width == "1" and height == "1":
            continue
        alt = img.get("alt")
        alt_str = alt if isinstance(alt, str) else None
        raw_src = (
            img.get("data-src")
            or img.get("data-lazy-src")
            or img.get("data-original")
            or img.get("src")
        )
        srcset = img.get("srcset")
        if isinstance(srcset, str) and srcset.strip():
            best = _best_srcset_url(srcset)
            if best:
                _add(best, alt=alt_str, source="html_srcset")
                continue
        if isinstance(raw_src, str):
            _add(raw_src, alt=alt_str, source="html_img")

    return images


class HtmlProductParser:
    """Pure HTML product extractor combining JSON-LD, OpenGraph, and semantic HTML."""

    def parse(
        self,
        html: str,
        initial_url: str,
        final_url: str,
        http_status: int | None = None,
    ) -> ProductDraft:
        base_url = final_url or initial_url
        if not html or not html.strip():
            return ProductDraft(
                initial_url=initial_url,
                final_url=base_url,
                http_status=http_status,
                raw_html=html or "",
            )

        soup = BeautifulSoup(html, _pick_parser())
        attribute_sources: dict[str, str] = {}
        raw_attributes: dict[str, Any] = {}

        # Title & Meta Description
        page_title = _clean_text(soup.title.get_text(" ", strip=True)) if soup.title else None
        if page_title:
            attribute_sources["page_title"] = "html_title"

        meta_desc_tag = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
        meta_description = (
            _clean_text(str(meta_desc_tag.get("content") or ""))
            if isinstance(meta_desc_tag, Tag)
            else None
        )
        if meta_description:
            attribute_sources["meta_description"] = "html_meta"

        # OpenGraph / product meta tags
        og_metadata: dict[str, str] = {}
        for meta in soup.find_all("meta"):
            if not isinstance(meta, Tag):
                continue
            prop = meta.get("property") or meta.get("name")
            content = meta.get("content")
            if isinstance(prop, str) and isinstance(content, str):
                prop_l = prop.strip().lower()
                if prop_l.startswith(("og:", "product:")):
                    cleaned = _clean_text(content)
                    if cleaned:
                        og_metadata[prop_l] = cleaned

        # JSON-LD structured data
        json_ld = _extract_json_ld(soup)
        product_ld = _find_product_json_ld(json_ld)

        product_name: str | None = None
        description: str | None = None
        category: str | None = None
        material: str | None = None
        dimensions: str | None = None
        weight: str | None = None
        color: str | None = None
        features: list[str] = []

        if product_ld:
            if product_ld.get("name"):
                product_name = _str_from_jsonld(product_ld["name"])
                if product_name:
                    attribute_sources["product_name"] = "json_ld"
            if product_ld.get("description"):
                description = _str_from_jsonld(product_ld["description"])
                if description:
                    attribute_sources["description"] = "json_ld"
            if product_ld.get("category"):
                category = _str_from_jsonld(product_ld["category"])
                if category:
                    attribute_sources["category"] = "json_ld"
            if product_ld.get("material"):
                material = _str_from_jsonld(product_ld["material"])
                if material:
                    attribute_sources["material"] = "json_ld"
            if product_ld.get("weight"):
                weight = _str_from_jsonld(product_ld["weight"])
                if weight:
                    attribute_sources["weight"] = "json_ld"
            if product_ld.get("color"):
                color = _str_from_jsonld(product_ld["color"])
                if color:
                    attribute_sources["color"] = "json_ld"
            # Dimensions from width/height/depth if provided
            dim_parts = []
            for key in ("depth", "width", "height"):
                val = _str_from_jsonld(product_ld.get(key))
                if val:
                    dim_parts.append(f"{key}: {val}")
            if dim_parts:
                dimensions = " × ".join(dim_parts)
                attribute_sources["dimensions"] = "json_ld"
            # additionalProperty array
            add_props = product_ld.get("additionalProperty")
            if isinstance(add_props, list):
                for entry in add_props:
                    if isinstance(entry, dict) and entry.get("name") and entry.get("value"):
                        k = str(entry["name"]).strip()
                        v = _str_from_jsonld(entry["value"])
                        if v:
                            raw_attributes[k] = v
                            canonical = _match_canonical_field(k)
                            if canonical == "material" and not material:
                                material = v
                                attribute_sources["material"] = "json_ld_additional"
                            elif canonical == "dimensions" and not dimensions:
                                dimensions = v
                                attribute_sources["dimensions"] = "json_ld_additional"
                            elif canonical == "weight" and not weight:
                                weight = v
                                attribute_sources["weight"] = "json_ld_additional"
                            elif canonical == "color" and not color:
                                color = v
                                attribute_sources["color"] = "json_ld_additional"
                            elif canonical == "category" and not category:
                                category = v
                                attribute_sources["category"] = "json_ld_additional"

        # OpenGraph fallback
        if not product_name and og_metadata.get("og:title"):
            product_name = og_metadata["og:title"]
            attribute_sources["product_name"] = "opengraph"
        if not description and og_metadata.get("og:description"):
            description = og_metadata["og:description"]
            attribute_sources["description"] = "opengraph"

        # Semantic heading fallback
        if not product_name:
            h1 = soup.find("h1")
            if isinstance(h1, Tag):
                h1_text = _clean_text(h1.get_text(" ", strip=True))
                if h1_text:
                    product_name = h1_text
                    attribute_sources["product_name"] = "html_heading"

        # Spec tables, definition lists & labeled list items
        for k, v, src in _extract_spec_pairs(soup):
            raw_attributes.setdefault(k, v)
            canonical = _match_canonical_field(k)
            if canonical == "category" and not category:
                category = v
                attribute_sources["category"] = src
            elif canonical == "material" and not material:
                material = v
                attribute_sources["material"] = src
            elif canonical == "dimensions" and not dimensions:
                dimensions = v
                attribute_sources["dimensions"] = src
            elif canonical == "weight" and not weight:
                weight = v
                attribute_sources["weight"] = src
            elif canonical == "color" and not color:
                color = v
                attribute_sources["color"] = src

        # Explicit feature lists inside feature sections (class/id contains "feature")
        for container in soup.find_all(
            ["ul", "ol"],
            attrs={"class": re.compile(r"feature|highlight|spec-list", re.I)},
        ):
            for li in container.find_all("li"):
                txt = _clean_text(li.get_text(" ", strip=True))
                if txt and len(txt) <= 300:
                    features.append(txt)
        for elem in soup.find_all(True, attrs={"data-feature": True}):
            txt = _clean_text(elem.get_text(" ", strip=True))
            if txt:
                features.append(txt)
        if features:
            attribute_sources["product_features"] = "html_list"

        # Images (collected before stripping tags)
        images = _extract_images(soup, base_url, og_metadata, product_ld)

        # Clean visible main text
        for noisy in soup.find_all(["script", "style", "noscript", "svg", "template"]):
            noisy.decompose()
        main_node = soup.find("main") or soup.find("article") or soup.body or soup
        main_text = _clean_text(main_node.get_text(" ", strip=True))
        if main_text:
            main_text = main_text[:20000]

        return ProductDraft(
            initial_url=initial_url,
            final_url=base_url,
            page_title=page_title,
            meta_description=meta_description,
            main_text=main_text,
            product_name=product_name,
            description=description,
            category=category,
            material=material,
            dimensions=dimensions,
            weight=weight,
            color=color,
            product_features=features,
            raw_attributes=raw_attributes,
            attribute_sources=attribute_sources,
            json_ld=json_ld,
            og_metadata=og_metadata,
            images=images,
            http_status=http_status,
            raw_html=html,
        )
