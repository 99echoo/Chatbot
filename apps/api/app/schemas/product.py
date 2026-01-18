from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProductBase(BaseModel):
    product_id: str
    name: str
    category: Optional[str] = None
    subcategory: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    image_path: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    similarity_score: Optional[float] = None

    class Config:
        from_attributes = True


class SearchTextRequest(BaseModel):
    query: str
    limit: int = 10
    category: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    session_id: Optional[str] = None


class SearchImageRequest(BaseModel):
    limit: int = 10
    category: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    session_id: Optional[str] = None


class SearchResponse(BaseModel):
    products: list[ProductResponse]
    total: int
    query_embedding_time_ms: float
    search_time_ms: float
