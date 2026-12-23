"""Product Catalog CRUD/search/filter/sort/pagination endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from object_scraper.api.dependencies import get_container
from object_scraper.api.schemas import ProductImageResponse, ProductListResponse, ProductResponse
from object_scraper.application.services import AppContainer
from object_scraper.domain.entities import ProductEntity

router = APIRouter(prefix="/products", tags=["Products"])


def _to_product_schema(p: ProductEntity) -> ProductResponse:
    return ProductResponse(
        id=p.id,
        product_key=p.product_key,
        source_url=p.source_url,
        final_url=p.final_url,
        product_name=p.product_name,
        description=p.description,
        category=p.category,
        material=p.material,
        dimensions=p.dimensions,
        weight=p.weight,
        color=p.color,
        product_features=p.product_features,
        raw_attributes=p.raw_attributes,
        attribute_sources=p.attribute_sources,
        primary_image_url=p.primary_image_url,
        scraping_status=p.scraping_status,
        content_hash=p.content_hash,
        created_at=p.created_at,
        updated_at=p.updated_at,
        images=[
            ProductImageResponse(
                image_url=str(img.get("image_url") or ""),
                alt_text=img.get("alt_text"),
                is_primary=bool(img.get("is_primary")),
                position=int(img.get("position") or 0),
                source=str(img.get("source") or "html"),
            )
            for img in p.images
        ],
    )


@router.get("", response_model=ProductListResponse)
def list_products(
    search: str = Query(default=""),
    category: str | None = Query(default=None),
    scraping_status: str | None = Query(default=None, alias="status"),
    sort_by: str = Query(default="updated_at"),
    sort_desc: bool = Query(default=True),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> ProductListResponse:
    items, total = container.catalog_service.search_products(
        search=search,
        category=category,
        status=scraping_status,
        sort_by=sort_by,
        sort_desc=sort_desc,
        page=page,
        page_size=page_size,
    )
    return ProductListResponse(
        items=[_to_product_schema(p) for p in items],
        total=total,
        page=page,
        page_size=page_size,
        categories=container.catalog_service.list_categories(),
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> ProductResponse:
    product = container.catalog_service.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"Product #{product_id} not found.")
    return _to_product_schema(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> Response:
    deleted = container.catalog_service.delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Product #{product_id} not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
