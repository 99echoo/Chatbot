#!/usr/bin/env python3
"""
Download and prepare the Fashion Product Images dataset from Kaggle.

Dataset: https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small

Before running this script:
1. Go to https://www.kaggle.com/settings
2. Click "Create New Token" under API section
3. Save kaggle.json to ~/.kaggle/
4. chmod 600 ~/.kaggle/kaggle.json

Usage:
    python scripts/download_data.py --sample 1000
"""

import os
import sys
import argparse
import shutil
import random
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def download_dataset():
    """Download the Fashion Product Images dataset from Kaggle."""
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        print("Error: kaggle package not installed.")
        print("Run: pip install kaggle")
        sys.exit(1)

    api = KaggleApi()
    api.authenticate()

    data_dir = PROJECT_ROOT / "data"
    data_dir.mkdir(exist_ok=True)

    print("Downloading Fashion Product Images dataset...")
    api.dataset_download_files(
        "paramaggarwal/fashion-product-images-small",
        path=str(data_dir),
        unzip=True,
    )
    print("Download complete!")

    return data_dir


def prepare_sample(data_dir: Path, sample_size: int = 1000):
    """Prepare a sample of the dataset for the demo."""
    import pandas as pd

    # Find the styles.csv file
    styles_path = None
    for csv_file in data_dir.rglob("styles.csv"):
        styles_path = csv_file
        break

    if not styles_path:
        print("Error: styles.csv not found in downloaded data")
        sys.exit(1)

    print(f"Found styles.csv at: {styles_path}")

    # Load metadata
    df = pd.read_csv(styles_path, on_bad_lines="skip")
    print(f"Total products in dataset: {len(df)}")

    # Find images directory
    images_dir = None
    for img_dir in data_dir.rglob("images"):
        if img_dir.is_dir():
            images_dir = img_dir
            break

    if not images_dir:
        print("Error: images directory not found")
        sys.exit(1)

    print(f"Found images directory at: {images_dir}")

    # Filter products with existing images
    def image_exists(row):
        img_path = images_dir / f"{row['id']}.jpg"
        return img_path.exists()

    df["image_exists"] = df.apply(image_exists, axis=1)
    df_with_images = df[df["image_exists"]].copy()
    print(f"Products with valid images: {len(df_with_images)}")

    # Sample if necessary
    if len(df_with_images) > sample_size:
        df_sample = df_with_images.sample(n=sample_size, random_state=42)
    else:
        df_sample = df_with_images

    print(f"Sample size: {len(df_sample)}")

    # Create sample directories
    sample_dir = data_dir / "sample"
    sample_images_dir = sample_dir / "images"
    sample_images_dir.mkdir(parents=True, exist_ok=True)

    # Copy sampled images
    print("Copying images...")
    for _, row in df_sample.iterrows():
        src = images_dir / f"{row['id']}.jpg"
        dst = sample_images_dir / f"{row['id']}.jpg"
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)

    # Save sample metadata
    sample_csv = sample_dir / "products.csv"
    df_sample = df_sample.drop(columns=["image_exists"])
    df_sample.to_csv(sample_csv, index=False)
    print(f"Sample metadata saved to: {sample_csv}")

    # Print statistics
    print("\n=== Dataset Statistics ===")
    print(f"Total samples: {len(df_sample)}")
    print(f"\nCategories: {df_sample['masterCategory'].nunique()}")
    print(df_sample["masterCategory"].value_counts().head(10))
    print(f"\nColors: {df_sample['baseColour'].nunique()}")
    print(df_sample["baseColour"].value_counts().head(10))

    return sample_dir


def main():
    parser = argparse.ArgumentParser(
        description="Download and prepare Fashion Product Images dataset"
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=1000,
        help="Number of samples to prepare (default: 1000)",
    )
    parser.add_argument(
        "--skip-download",
        action="store_true",
        help="Skip downloading (use if already downloaded)",
    )
    args = parser.parse_args()

    data_dir = PROJECT_ROOT / "data"

    if not args.skip_download:
        data_dir = download_dataset()

    prepare_sample(data_dir, args.sample)

    print("\n✅ Data preparation complete!")
    print(f"   Sample data: {data_dir / 'sample'}")
    print(f"   Products CSV: {data_dir / 'sample' / 'products.csv'}")
    print(f"   Images: {data_dir / 'sample' / 'images'}")


if __name__ == "__main__":
    main()
