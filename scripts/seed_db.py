#!/usr/bin/env python3
"""
Initialize database schema and seed with sample data.

Usage:
    python scripts/seed_db.py
    python scripts/seed_db.py --reset  # Drop and recreate tables
"""

import os
import sys
from pathlib import Path

# Add project root and api to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "apps" / "api"))

import argparse
import pandas as pd
from sqlalchemy import text


def init_database(reset: bool = False):
    """Initialize database tables."""
    from app.models.database import engine, Base
    from app.models.product import Product, Event

    if reset:
        print("Dropping existing tables...")
        Base.metadata.drop_all(bind=engine)

    print("Creating tables...")
    Base.metadata.create_all(bind=engine)

    # Create HNSW index for vector search
    with engine.connect() as conn:
        # Check if index exists
        result = conn.execute(
            text(
                "SELECT indexname FROM pg_indexes WHERE indexname = 'products_embedding_hnsw_idx'"
            )
        )
        if not result.fetchone():
            print("Creating HNSW index for vector search...")
            conn.execute(
                text(
                    """
                    CREATE INDEX products_embedding_hnsw_idx
                    ON products
                    USING hnsw (embedding vector_cosine_ops)
                    WITH (m = 16, ef_construction = 64)
                    """
                )
            )
            conn.commit()
            print("HNSW index created.")
        else:
            print("HNSW index already exists.")

    print("Database initialized!")


def seed_products():
    """Seed products table from sample CSV."""
    from app.models.database import SessionLocal
    from app.models.product import Product

    sample_csv = PROJECT_ROOT / "data" / "sample" / "products.csv"

    if not sample_csv.exists():
        print(f"Error: {sample_csv} not found.")
        print("Run: python scripts/download_data.py first")
        return

    print(f"Loading products from {sample_csv}...")
    df = pd.read_csv(sample_csv)

    db = SessionLocal()
    try:
        # Check if products already exist
        existing_count = db.query(Product).count()
        if existing_count > 0:
            print(f"Products table already has {existing_count} records.")
            print("Use --reset to clear and re-seed.")
            return

        print(f"Seeding {len(df)} products...")
        products = []
        for _, row in df.iterrows():
            product = Product(
                product_id=str(row["id"]),
                name=row.get("productDisplayName", f"Product {row['id']}"),
                category=row.get("masterCategory"),
                subcategory=row.get("subCategory"),
                color=row.get("baseColour"),
                brand=row.get("brandName") if pd.notna(row.get("brandName")) else None,
                price=None,  # Dataset doesn't have prices
                description=row.get("productDisplayName"),
                image_path=f"{row['id']}.jpg",
                embedding=None,  # Will be filled by build_embeddings.py
            )
            products.append(product)

        db.bulk_save_objects(products)
        db.commit()
        print(f"Seeded {len(products)} products!")

        # Print stats
        print("\n=== Database Statistics ===")
        print(f"Total products: {db.query(Product).count()}")

    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description="Initialize database and seed data")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop and recreate all tables",
    )
    parser.add_argument(
        "--skip-seed",
        action="store_true",
        help="Only create tables, don't seed data",
    )
    args = parser.parse_args()

    # Load environment variables
    from dotenv import load_dotenv

    env_file = PROJECT_ROOT / "apps" / "api" / ".env"
    if env_file.exists():
        load_dotenv(env_file)

    init_database(reset=args.reset)

    if not args.skip_seed:
        seed_products()

    print("\n✅ Database setup complete!")


if __name__ == "__main__":
    main()
