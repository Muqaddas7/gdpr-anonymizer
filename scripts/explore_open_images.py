"""Count Open Images boxes and licenses for the face and plate classes.

Downloads the small official CSV files (validation and test splits) and
reports, per split: boxes and images per class, how many boxes carry the
occluded, truncated, group and depiction flags, and the license breakdown
of the images that contain these classes.
"""

from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

BASE = "https://storage.googleapis.com/openimages"
CLASSES = {"/m/0dzct": "Human face", "/m/01jfm_": "Vehicle registration plate"}
FLAGS = ["IsOccluded", "IsTruncated", "IsGroupOf", "IsDepiction"]
SPLITS = {
    "validation": {
        "bbox": f"{BASE}/v5/validation-annotations-bbox.csv",
        "images": f"{BASE}/2018_04/validation/validation-images-with-rotation.csv",
    },
    "test": {
        "bbox": f"{BASE}/v5/test-annotations-bbox.csv",
        "images": f"{BASE}/2018_04/test/test-images-with-rotation.csv",
    },
}
CACHE = Path("data/raw/open_images_meta")


def fetch(url: str) -> Path:
    """Download a file once and reuse the local copy afterwards."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / url.rsplit("/", 1)[-1]
    if not path.exists():
        print(f"Downloading {url}")
        urlretrieve(url, path)
    return path


def summarize(split: str, urls: dict) -> None:
    boxes = pd.read_csv(fetch(urls["bbox"]))
    boxes = boxes[boxes["LabelName"].isin(CLASSES)].copy()
    boxes["class"] = boxes["LabelName"].map(CLASSES)

    print(f"\n=== {split} ===")
    summary = boxes.groupby("class").agg(
        boxes=("ImageID", "size"), images=("ImageID", "nunique")
    )
    for flag in FLAGS:
        summary[flag] = boxes.groupby("class")[flag].apply(lambda s: (s == 1).sum())
    print(summary.to_string())

    info = pd.read_csv(fetch(urls["images"]))
    print("\nImage info columns:", list(info.columns))
    selected = info[info["ImageID"].isin(boxes["ImageID"].unique())]
    print(f"\nLicense breakdown for {len(selected)} images with these classes:")
    print(selected["License"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    for split_name, split_urls in SPLITS.items():
        summarize(split_name, split_urls)