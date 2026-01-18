from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional

from app.models.database import get_db
from app.services.search import SearchService
from app.schemas.product import SearchTextRequest, SearchResponse

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("/text", response_model=SearchResponse)
async def search_by_text(
    request: SearchTextRequest,
    db: Session = Depends(get_db),
):
    """Search products by text query using CLIP embeddings"""
    search_service = SearchService(db)
    return search_service.search_by_text(
        query=request.query,
        limit=request.limit,
        category=request.category,
        color=request.color,
        brand=request.brand,
        session_id=request.session_id,
    )


@router.post("/image", response_model=SearchResponse)
async def search_by_image(
    image: UploadFile = File(...),
    limit: int = Form(default=10),
    category: Optional[str] = Form(default=None),
    color: Optional[str] = Form(default=None),
    brand: Optional[str] = Form(default=None),
    session_id: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
):
    """Search products by uploaded image using CLIP embeddings"""
    image_bytes = await image.read()

    search_service = SearchService(db)
    return search_service.search_by_image(
        image_bytes=image_bytes,
        limit=limit,
        category=category,
        color=color,
        brand=brand,
        session_id=session_id,
    )
