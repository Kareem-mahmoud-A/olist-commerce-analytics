"""Load the raw CSVs into the raw schema of PostgreSQL.

Design notes
- Nothing is transformed here. Columns stay TEXT, the file is copied as-is,
  and every load is recorded in raw.load_audit with its checksum and row count.
- The load is idempotent: each table is truncated and re-copied in one
  transaction, so running it twice leaves exactly the same rows.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
from pathlib import Path

import psycopg2

TABLES = [
    ("orders", "olist_orders_dataset.csv"),
    ("order_items", "olist_order_items_dataset.csv"),
    ("order_payments", "olist_order_payments_dataset.csv"),
    ("order_reviews", "olist_order_reviews_dataset.csv"),
    ("customers", "olist_customers_dataset.csv"),
    ("sellers", "olist_sellers_dataset.csv"),
    ("products", "olist_products_dataset.csv"),
    ("geolocation", "olist_geolocation_dataset.csv"),
    ("category_translation", "product_category_name_translation.csv"),
]

COLUMNS = {
    "orders": ["order_id", "customer_id", "order_status", "order_purchase_timestamp",
               "order_approved_at", "order_delivered_carrier_date",
               "order_delivered_customer_date", "order_estimated_delivery_date"],
    "order_items": ["order_id", "order_item_id", "product_id", "seller_id",
                    "shipping_limit_date", "price", "freight_value"],
    "order_payments": ["order_id", "payment_sequential", "payment_type",
                       "payment_installments", "payment_value"],
    "order_reviews": ["review_id", "order_id", "review_score", "review_comment_title",
                      "review_comment_message", "review_creation_date",
                      "review_answer_timestamp"],
    "customers": ["customer_id", "customer_unique_id", "customer_zip_code_prefix",
                  "customer_city", "customer_state"],
    "sellers": ["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"],
    "products": ["product_id", "product_category_name", "product_name_lenght",
                 "product_description_lenght", "product_photos_qty", "product_weight_g",
                 "product_length_cm", "product_height_cm", "product_width_cm"],
    "geolocation": ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng",
                    "geolocation_city", "geolocation_state"],
    "category_translation": ["product_category_name", "product_category_name_english"],
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def count_rows(path: Path) -> int:
    """Count data rows with a real CSV parser (review comments contain newlines)."""
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        next(reader)
        return sum(1 for _ in reader)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default="data/raw")
    ap.add_argument("--dsn", default=os.environ.get("DATABASE_URL"))
    args = ap.parse_args()
    if not args.dsn:
        raise SystemExit("set DATABASE_URL or pass --dsn")

    raw = Path(args.raw_dir)
    missing = [f for _, f in TABLES if not (raw / f).exists()]
    if missing:
        raise SystemExit(f"missing files in {raw}: {missing}. Run ingest/download.py first.")

    schema_sql = (Path(__file__).parent / "sql" / "schema_raw.sql").read_text()

    with psycopg2.connect(args.dsn) as conn:
        with conn.cursor() as cur:
            cur.execute(schema_sql)
        conn.commit()

        for table, filename in TABLES:
            path = raw / filename
            expected = count_rows(path)
            cols = ", ".join(COLUMNS[table])
            with conn.cursor() as cur:
                cur.execute(f"TRUNCATE raw.{table}")
                with path.open("r", encoding="utf-8-sig", newline="") as fh:
                    cur.copy_expert(
                        f"COPY raw.{table} ({cols}) FROM STDIN WITH (FORMAT csv, HEADER true, QUOTE '\"')",
                        fh,
                    )
                cur.execute(f"SELECT count(*) FROM raw.{table}")
                loaded = cur.fetchone()[0]
                status = "ok" if loaded == expected else "row_count_mismatch"
                cur.execute(
                    """INSERT INTO raw.load_audit
                       (table_name, source_file, sha256, expected_rows, loaded_rows, status)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (table, filename, sha256(path), expected, loaded, status),
                )
            conn.commit()
            print(f"{table:20s} expected={expected:>9,d} loaded={loaded:>9,d} {status}")

    print("\nraw load complete; see raw.load_audit for the record.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
