import re
from typing import TypedDict, Optional
import httpx
from app import models

class ProductData(TypedDict):
    price: Optional[float]
    currency: Optional[str]
    in_stock: Optional[bool]
    rating: Optional[float]
    reviews_count: Optional[int]
    raw_payload: Optional[str]


TITLE_REGEX = re.compile(r"<title>(.*?)</title>", re.IGNORECASE | re.DOTALL)

async def fetch_product_data(product: models.Product) -> ProductData:

    url = product.url

    try:
        timeout = httpx.Timeout(10.0, connect=5.0)
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            resp = await client.get(url)

        html = resp.text
        content_length = len(html)
        status_code = resp.status_code

        m = TITLE_REGEX.search(html)
        page_title = m.group(1).strip() if m else None

        price: Optional[float] = None
        currency: Optional[str] = None
        in_stock: Optional[bool] = None
        rating: Optional[float] = None
        reviews_count: Optional[int] = None

        raw_payload = (
            f"status_code={status_code}; "
            f"content_length={content_length}; "
            f"title={page_title!r}"
        )

        return ProductData(
            price=price,
            currency=currency,
            in_stock=in_stock,
            rating=rating,
            reviews_count=reviews_count,
            raw_payload=raw_payload,
        )

    except Exception as e:
        return ProductData(
            price=None,
            currency=None,
            in_stock=None,
            rating=None,
            reviews_count=None,
            raw_payload=f"error={str(e)}",
        )
