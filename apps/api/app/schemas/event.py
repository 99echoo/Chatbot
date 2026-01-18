from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class EventCreate(BaseModel):
    session_id: str
    event_type: str  # click, wishlist, search, view
    product_id: Optional[str] = None
    meta: Optional[dict[str, Any]] = None


class EventResponse(BaseModel):
    id: int
    session_id: str
    event_type: str
    product_id: Optional[str]
    meta: Optional[dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True
