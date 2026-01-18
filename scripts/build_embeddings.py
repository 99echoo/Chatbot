#!/usr/bin/env python3
"""
Generate CLIP embeddings for product images.

Usage:
    python scripts/build_embeddings.py
    python scripts/build_embeddings.py --batch-size 50
"""

import os
import sys
from pathlib import Path

# Add project root and api to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "apps" / "api"))

import argparse
from tqdm import tqdm
import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
import numpy as np


def load_clip_model(model_name: str = "openai/clip-vit-base-patch32"):
    """Load CLIP model and processor."""
    print(f"Loading CLIP model: {model_name}")
    model = CLIPModel.from_pretrained(model_name)
    processor = CLIPProcessor.from_pretrained(model_name)

    # Use MPS (Apple Silicon) or CPU
    if torch.backends.mps.is_available():
        device = torch.device("mps")
        print("Using Apple Silicon MPS")
    elif torch.cuda.is_available():
        device = torch.device("cuda")
        print("Using CUDA GPU")
    else:
        device = torch.device("cpu")
        print("Using CPU")

    model.to(device)
    model.eval()

    return model, processor, device


def generate_image_embedding(
    model, processor, device, image_path: Path
) -> np.ndarray | None:
    """Generate embedding for a single image."""
    try:
        image = Image.open(image_path)
        if image.mode != "RGB":
            image = image.convert("RGB")

        inputs = processor(images=image, return_tensors="pt")
        inputs = {k: v.to(device) for k, v in inputs.items()}

        with torch.no_grad():
            image_features = model.get_image_features(**inputs)

        # Normalize embedding
        embedding = image_features.cpu().numpy()[0]
        embedding = embedding / np.linalg.norm(embedding)

        return embedding.tolist()
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return None


def build_embeddings(batch_size: int = 32):
    """Build embeddings for all products."""
    from sqlalchemy import text
    from app.models.database import SessionLocal, engine
    from app.models.product import Product

    # Load model
    model, processor, device = load_clip_model()

    # Get images directory
    images_dir = PROJECT_ROOT / "data" / "sample" / "images"
    if not images_dir.exists():
        print(f"Error: Images directory not found: {images_dir}")
        print("Run: python scripts/download_data.py first")
        return

    db = SessionLocal()
    try:
        # Get products without embeddings
        products = (
            db.query(Product)
            .filter(Product.embedding == None)
            .all()
        )

        if not products:
            print("All products already have embeddings!")
            return

        print(f"Generating embeddings for {len(products)} products...")

        # Process in batches
        success_count = 0
        error_count = 0

        for i, product in enumerate(tqdm(products)):
            image_path = images_dir / product.image_path

            if not image_path.exists():
                error_count += 1
                continue

            embedding = generate_image_embedding(model, processor, device, image_path)

            if embedding is not None:
                # Update using raw SQL for pgvector
                embedding_str = "[" + ",".join(map(str, embedding)) + "]"
                db.execute(
                    text(
                        "UPDATE products SET embedding = :embedding::vector WHERE id = :id"
                    ),
                    {"embedding": embedding_str, "id": product.id},
                )
                success_count += 1

                # Commit every batch_size products
                if (i + 1) % batch_size == 0:
                    db.commit()
                    print(f"Committed batch {(i + 1) // batch_size}")
            else:
                error_count += 1

        # Final commit
        db.commit()

        print(f"\n=== Embedding Generation Complete ===")
        print(f"Success: {success_count}")
        print(f"Errors: {error_count}")

        # Verify
        with_embeddings = (
            db.query(Product)
            .filter(Product.embedding != None)
            .count()
        )
        print(f"Products with embeddings: {with_embeddings}")

    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description="Generate CLIP embeddings for products")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size for committing (default: 32)",
    )
    args = parser.parse_args()

    # Load environment variables
    from dotenv import load_dotenv

    env_file = PROJECT_ROOT / "apps" / "api" / ".env"
    if env_file.exists():
        load_dotenv(env_file)

    build_embeddings(batch_size=args.batch_size)

    print("\n✅ Embedding generation complete!")


if __name__ == "__main__":
    main()
