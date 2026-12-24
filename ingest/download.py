"""Download the Olist raw CSVs and verify their checksums.

Source: Kaggle "Brazilian E-Commerce Public Dataset by Olist" (olistbr),
licence CC BY-NC-SA 4.0. Files are fetched from a public mirror so that no
Kaggle account is needed. See DATA_LICENCE.md.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

MIRROR = "https://huggingface.co/datasets/bulutttt/olist-raw-data/resolve/main"

# filename -> sha256 of the verified copy
FILES = {
    "olist_orders_dataset.csv": "8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf",
    "olist_order_items_dataset.csv": "0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279",
    "olist_order_payments_dataset.csv": "4f713964f2815dbbaa40b9488268c55aac3627bfce5aa96cf58d1f3616de3cc0",
    "olist_order_reviews_dataset.csv": "012b61c7593e34f51fa614efdf802b9c7056ce6aae5307ddb93236e7cfc797d7",
    "olist_customers_dataset.csv": "983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2",
    "olist_sellers_dataset.csv": "1f643d2b950373b85735e7794b20986f528d7a000432e7c6f9bcbb44d0846a0e",
    "olist_products_dataset.csv": "3e6569628a17fbc75fd206ee357b59e20364b9afa90f5b6cd5b4d624c58aa9cc",
    "olist_geolocation_dataset.csv": "b514f6fc991b9566aeba02aa5d67e2c3630f034b60a0e05aa0d082a3b66d88d6",
    "product_category_name_translation.csv": "a81f0d1f27b27e7293f761bc79e3ce8f348ee39c4b3ed3e49bde38f478586278",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/raw")
    ap.add_argument("--force", action="store_true", help="re-download even if the file exists")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    failures = []

    for name, expected in FILES.items():
        dest = out / name
        if dest.exists() and not args.force and sha256(dest) == expected:
            print(f"ok        {name} (already present, checksum verified)")
            continue
        url = f"{MIRROR}/{name}"
        print(f"download  {name}")
        tmp = dest.with_suffix(dest.suffix + ".part")
        urllib.request.urlretrieve(url, tmp)
        actual = sha256(tmp)
        if actual != expected:
            failures.append(f"{name}: checksum {actual} != expected {expected}")
            tmp.unlink(missing_ok=True)
            continue
        tmp.replace(dest)
        print(f"ok        {name} ({dest.stat().st_size / 1e6:.1f} MB, checksum verified)")

    if failures:
        print("\nFAILED:", *failures, sep="\n  ", file=sys.stderr)
        return 1
    print("\nAll 9 files present and verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
