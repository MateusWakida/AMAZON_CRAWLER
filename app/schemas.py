from datetime import datetime
from pydantic import BaseModel, HttpUrl
from typing import Optional


class SiteCreate(BaseModel):
    name: str
    base_url: HttpUrl


class SiteOut(BaseModel):
    id: int
    name: str
    base_url: HttpUrl
    created_at: datetime

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    site_id: int
    asin: str
    url: HttpUrl
    name: Optional[str] = None


class ProductOut(BaseModel):
    id: int
    site_id: int
    asin: str
    url: HttpUrl
    name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class JobCreate(BaseModel):
    product_id: int


class JobOut(BaseModel):
    id: int
    product_id: int
    status: str
    total_tasks: int
    finished_tasks: int
    created_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TaskOut(BaseModel):
    id: int
    job_id: int
    task_type: str
    status: str
    attempts: int
    max_attempts: int
    last_error: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SnapshotOut(BaseModel):
    id: int
    product_id: int
    job_id: int
    price: float | None
    currency: str | None
    in_stock: bool | None
    rating: float | None
    reviews_count: int | None
    collected_at: datetime

    class Config:
        from_attributes = True