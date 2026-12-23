"""Pure product normalization, canonical key generation, and content hashing.

Never fabricates missing product attributes: absent values remain None or empty.
"""

from __future__ import annotations

import hashlib
import json
import re

from object_scraper.common.url_guard import canonicalize_url
from object_scraper.domain.enums import ScrapingQualityStatus
from object_scraper.domain.models import NormalizedProduct, ProductDraft

_WS_RE = re.compile(r"\s+")


def normalize_text(value: str | None) -> str | None:
    """Collapse internal whitespace and return None if empty."""
    if value is None:
        return None
    cleaned = _WS_RE.sub(" ", value).strip()
    return cleaned if cleaned else None


def normalize_features(values: list[str]) -> list[str]:
    """Trim, collapse whitespace, and deduplicate feature bullets preserving order."""
    seen: set[str] = set()
    result: list[str] = []
    for raw in values:
        item = normalize_text(raw)
        if not item:
            continue
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    return result


def compute_product_key(url: str) -> str:
    """Return a stable SHA-256 hex digest for the canonicalized product URL."""
    canonical = canonicalize_url(url)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:32]


def compute_content_hash(payload: dict[str, object]) -> str:
    """Compute deterministic SHA-256 over canonical product fields."""
    serialized = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def normalize_product_draft(draft: ProductDraft) -> NormalizedProduct:
    """Normalize a raw ProductDraft into a canonical NormalizedProduct.

    Uses the final URL (after redirect) as the canonical key source so retries
    and redirected links map to the same product row without unintended duplicates.
    """
    final_url = draft.final_url.strip() or draft.initial_url.strip()
    canonical_final = canonicalize_url(final_url)
    product_key = compute_product_key(canonical_final)

    product_name = normalize_text(draft.product_name) or normalize_text(draft.page_title)
    description = normalize_text(draft.description) or normalize_text(draft.meta_description)
    category = normalize_text(draft.category)
    material = normalize_text(draft.material)
    dimensions = normalize_text(draft.dimensions)
    weight = normalize_text(draft.weight)
    color = normalize_text(draft.color)
    features = normalize_features(draft.product_features)

    # Deduplicate images preserving first appearance and primary preference
    seen_img: set[str] = set()
    images = []
    for img in draft.images:
        img_url = img.image_url.strip()
        if not img_url or img_url in seen_img:
            continue
        seen_img.add(img_url)
        images.append(img)

    primary_image_url = next((i.image_url for i in images if i.is_primary), None)
    if primary_image_url is None and images:
        primary_image_url = images[0].image_url

    attribute_sources = dict(draft.attribute_sources)
    if not draft.product_name and product_name and "page_title" in attribute_sources:
        attribute_sources.setdefault("product_name", "page_title_fallback")
    if not draft.description and description and "meta_description" in attribute_sources:
        attribute_sources.setdefault("description", "meta_description_fallback")

    core_count = sum(
        1
        for field in (product_name, description, category, material, dimensions, weight, color)
        if field is not None
    )
    if not draft.raw_html.strip() and not product_name and not description:
        status = ScrapingQualityStatus.EMPTY
    elif product_name and (description or core_count >= 3 or features or images):
        status = (
            ScrapingQualityStatus.COMPLETE
            if (material or dimensions or weight or color or category)
            else ScrapingQualityStatus.PARTIAL
        )
    elif product_name or description or images:
        status = ScrapingQualityStatus.PARTIAL
    else:
        status = ScrapingQualityStatus.EMPTY

    hash_payload: dict[str, object] = {
        "final_url": canonical_final,
        "product_name": product_name,
        "description": description,
        "category": category,
        "material": material,
        "dimensions": dimensions,
        "weight": weight,
        "color": color,
        "product_features": features,
        "images": [i.image_url for i in images],
    }

    return NormalizedProduct(
        product_key=product_key,
        source_url=draft.initial_url.strip(),
        final_url=final_url,
        product_name=product_name,
        description=description,
        category=category,
        material=material,
        dimensions=dimensions,
        weight=weight,
        color=color,
        product_features=features,
        raw_attributes=dict(draft.raw_attributes),
        attribute_sources=attribute_sources,
        primary_image_url=primary_image_url,
        images=images,
        scraping_status=status,
        content_hash=compute_content_hash(hash_payload),
    )
