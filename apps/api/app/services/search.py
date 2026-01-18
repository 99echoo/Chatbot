import time
import json
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
import numpy as np

from app.models.product import Product, Event
from app.services.embedding import get_embedding_service
from app.schemas.product import SearchResponse, ProductResponse


class SearchService:
    def __init__(self, db: Session):
        self.db = db
        self.embedding_service = get_embedding_service()

    def search_by_text(
        self,
        query: str,
        limit: int = 10,
        category: Optional[str] = None,
        color: Optional[str] = None,
        brand: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> SearchResponse:
        """Search products by text query"""
        # Generate embedding
        start_time = time.time()
        embedding = self.embedding_service.embed_text(query)
        embedding_time = (time.time() - start_time) * 1000

        return self._search_by_embedding(
            embedding=embedding,
            embedding_time=embedding_time,
            limit=limit,
            category=category,
            color=color,
            brand=brand,
            session_id=session_id,
        )

    def search_by_image(
        self,
        image_bytes: bytes,
        limit: int = 10,
        category: Optional[str] = None,
        color: Optional[str] = None,
        brand: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> SearchResponse:
        """Search products by image"""
        # Generate embedding
        start_time = time.time()
        embedding = self.embedding_service.embed_image(image_bytes)
        embedding_time = (time.time() - start_time) * 1000

        return self._search_by_embedding(
            embedding=embedding,
            embedding_time=embedding_time,
            limit=limit,
            category=category,
            color=color,
            brand=brand,
            session_id=session_id,
        )

    def _search_by_embedding(
        self,
        embedding: np.ndarray,
        embedding_time: float,
        limit: int = 10,
        category: Optional[str] = None,
        color: Optional[str] = None,
        brand: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> SearchResponse:
        """Search products by embedding vector"""
        start_time = time.time()

        # Build query with filters
        embedding_str = "[" + ",".join(map(str, embedding.tolist())) + "]"

        filters = []
        params = {"embedding": embedding_str, "limit": limit}

        if category:
            filters.append("category = :category")
            params["category"] = category
        if color:
            filters.append("color = :color")
            params["color"] = color
        if brand:
            filters.append("brand = :brand")
            params["brand"] = brand

        where_clause = " AND ".join(filters) if filters else "1=1"

        query = text(f"""
            SELECT
                id, product_id, name, category, subcategory, color, brand,
                price, description, image_path, created_at,
                1 - (embedding <=> :embedding::vector) as similarity_score
            FROM products
            WHERE {where_clause}
            ORDER BY embedding <=> :embedding::vector
            LIMIT :limit
        """)

        result = self.db.execute(query, params)
        rows = result.fetchall()

        products = []
        for row in rows:
            products.append(
                ProductResponse(
                    id=row.id,
                    product_id=row.product_id,
                    name=row.name,
                    category=row.category,
                    subcategory=row.subcategory,
                    color=row.color,
                    brand=row.brand,
                    price=float(row.price) if row.price else None,
                    description=row.description,
                    image_path=row.image_path,
                    created_at=row.created_at,
                    similarity_score=float(row.similarity_score),
                )
            )

        # Apply session-based personalization if available
        if session_id:
            products = self._apply_personalization(products, session_id)

        search_time = (time.time() - start_time) * 1000

        return SearchResponse(
            products=products,
            total=len(products),
            query_embedding_time_ms=embedding_time,
            search_time_ms=search_time,
        )

    def _apply_personalization(
        self, products: list[ProductResponse], session_id: str
    ) -> list[ProductResponse]:
        """Apply session-based personalization to search results"""
        # Get recent events for this session
        recent_events = (
            self.db.query(Event)
            .filter(Event.session_id == session_id)
            .order_by(Event.created_at.desc())
            .limit(20)
            .all()
        )

        if not recent_events:
            return products

        # Calculate preference scores from events
        category_scores = {}
        color_scores = {}
        brand_scores = {}

        for event in recent_events:
            if event.meta:
                try:
                    meta = json.loads(event.meta)
                except (json.JSONDecodeError, TypeError):
                    meta = {}

                # Weight by event type
                weight = {"click": 1, "view": 0.5, "wishlist": 2}.get(
                    event.event_type, 0.5
                )

                if "category" in meta:
                    category_scores[meta["category"]] = (
                        category_scores.get(meta["category"], 0) + weight
                    )
                if "color" in meta:
                    color_scores[meta["color"]] = (
                        color_scores.get(meta["color"], 0) + weight
                    )
                if "brand" in meta:
                    brand_scores[meta["brand"]] = (
                        brand_scores.get(meta["brand"], 0) + weight
                    )

        # Boost products matching preferences
        for product in products:
            boost = 0
            if product.category and product.category in category_scores:
                boost += category_scores[product.category] * 0.1
            if product.color and product.color in color_scores:
                boost += color_scores[product.color] * 0.05
            if product.brand and product.brand in brand_scores:
                boost += brand_scores[product.brand] * 0.05

            if product.similarity_score:
                product.similarity_score = min(1.0, product.similarity_score + boost)

        # Re-sort by boosted scores
        products.sort(key=lambda p: p.similarity_score or 0, reverse=True)

        return products

    def get_similar_products(
        self, product_id: str, limit: int = 5
    ) -> list[ProductResponse]:
        """Get products similar to a given product"""
        # Get the product's embedding
        product = (
            self.db.query(Product).filter(Product.product_id == product_id).first()
        )

        if not product or product.embedding is None:
            return []

        embedding_str = "[" + ",".join(map(str, product.embedding)) + "]"

        query = text("""
            SELECT
                id, product_id, name, category, subcategory, color, brand,
                price, description, image_path, created_at,
                1 - (embedding <=> :embedding::vector) as similarity_score
            FROM products
            WHERE product_id != :product_id
            ORDER BY embedding <=> :embedding::vector
            LIMIT :limit
        """)

        result = self.db.execute(
            query, {"embedding": embedding_str, "product_id": product_id, "limit": limit}
        )
        rows = result.fetchall()

        products = []
        for row in rows:
            products.append(
                ProductResponse(
                    id=row.id,
                    product_id=row.product_id,
                    name=row.name,
                    category=row.category,
                    subcategory=row.subcategory,
                    color=row.color,
                    brand=row.brand,
                    price=float(row.price) if row.price else None,
                    description=row.description,
                    image_path=row.image_path,
                    created_at=row.created_at,
                    similarity_score=float(row.similarity_score),
                )
            )

        return products
