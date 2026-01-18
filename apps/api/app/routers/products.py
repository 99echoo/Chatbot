from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.models.database import get_db
from app.models.product import Product
from app.services.search import SearchService
from app.schemas.product import ProductResponse

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("/categories/list")
async def list_categories(db: Session = Depends(get_db)):
    """Get list of available categories"""
    categories = db.query(Product.category).distinct().all()
    return [c[0] for c in categories if c[0]]


@router.get("/colors/list")
async def list_colors(db: Session = Depends(get_db)):
    """Get list of available colors"""
    colors = db.query(Product.color).distinct().all()
    return [c[0] for c in colors if c[0]]


@router.get("/brands/list")
async def list_brands(db: Session = Depends(get_db)):
    """Get list of available brands"""
    brands = db.query(Product.brand).distinct().all()
    return [b[0] for b in brands if b[0]]


@router.get("/", response_model=list[ProductResponse])
async def list_products(
    category: Optional[str] = None,
    color: Optional[str] = None,
    brand: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """List products with optional filters"""
    query = db.query(Product)

    if category:
        query = query.filter(Product.category == category)
    if color:
        query = query.filter(Product.color == color)
    if brand:
        query = query.filter(Product.brand == brand)

    products = query.offset(offset).limit(limit).all()

    return [
        ProductResponse(
            id=p.id,
            product_id=p.product_id,
            name=p.name,
            category=p.category,
            subcategory=p.subcategory,
            color=p.color,
            brand=p.brand,
            price=float(p.price) if p.price else None,
            description=p.description,
            image_path=p.image_path,
            created_at=p.created_at,
        )
        for p in products
    ]


@router.get("/{product_id}/similar", response_model=list[ProductResponse])
async def get_similar_products(
    product_id: str,
    limit: int = 5,
    db: Session = Depends(get_db),
):
    """Get products similar to the specified product"""
    search_service = SearchService(db)
    similar = search_service.get_similar_products(product_id, limit)

    if not similar:
        raise HTTPException(
            status_code=404, detail="Product not found or no similar products"
        )

    return similar


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    db: Session = Depends(get_db),
):
    """Get product details by ID"""
    product = db.query(Product).filter(Product.product_id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return ProductResponse(
        id=product.id,
        product_id=product.product_id,
        name=product.name,
        category=product.category,
        subcategory=product.subcategory,
        color=product.color,
        brand=product.brand,
        price=float(product.price) if product.price else None,
        description=product.description,
        image_path=product.image_path,
        created_at=product.created_at,
    )
