# Technical decisions

Each entry says what was chosen, what was rejected, and why. The why is the part that matters.

## D1. Olist, not the UK Online Retail invoices

The portfolio already contains an analysis of UK online-retail invoices (revenue concentration by
customer). Reusing that file would have produced a renamed copy of existing work. Olist is
relational (9 tables), covers 99,441 orders over two years, and carries delivery, review and payment
facts that the invoice file does not have. It also supports cohort and RFM work honestly.

Cost of the choice: no product cost, so no margin analysis. See D8.

## D2. PostgreSQL, and a warehouse built by dbt rather than one big SQL script

The point of the project is a maintainable pipeline, not a notebook. dbt gives named layers
(raw, staging, intermediate, marts), a dependency graph, and tests that run on every build. A single
SQL script can produce the same tables but cannot tell you which ones broke.

Rejected: DuckDB plus Parquet. It is faster to start and needs no server, but the brief asks for
PostgreSQL and advanced SQL, and a hosted Postgres is free at this data size.

## D3. Raw layer keeps everything as TEXT

The ingestion step does not cast, trim or drop anything. Casting is where data quietly changes, so
it happens in staging models, where each cast is a test. The raw layer also records the file hash and
row count of every load in `raw.load_audit`, which is what makes "did this run?" answerable.

## D4. Reviews are de-duplicated twice

The raw review table has 99,224 rows but only 98,410 distinct review ids and 98,673 distinct orders.
Keeping both keys means keeping the latest answer per review id, then the latest review per order.
The result is exactly one review per order, and a test proves it.

## D5. Geolocation is aggregated to the zip prefix

1,000,163 rows describe 19,015 zip prefixes. Keeping all of them costs most of a 1 GB free database
and buys nothing: every analysis joins on the prefix. The aggregate keeps mean coordinates and the
modal city and state.

## D6. Revenue means "not canceled and not unavailable"

`is_revenue_order` is defined once, in `int_orders_enriched`, and every mart uses it. Canceled (625)
and unavailable (609) orders are kept in the fact table so they can be counted, but they never enter
a revenue figure. An order with no items is still an order.

## D7. Frequency is banded in RFM, not quintiled

96.96% of customers bought exactly once. `ntile()` over such a column splits 92,000 identical
customers across five scores arbitrarily, which produced a "Champions" group with an average of 1.06
orders on the first run. Frequency now uses explicit bands, recency uses quintiles over descending
recency (score 5 = most recent), and a test fails the build if a customer scored 5 has fewer than
five orders.

## D8. No margin, and the report says so

The dataset has no product cost. Gross margin is therefore not computed, not estimated and not
implied. The report states this at the top, and the dashboard caption repeats it. What is reported:
merchandise revenue, freight revenue, freight as a share of merchandise, order value, and the
delivery and review outcomes that management can act on.

## D9. Data quality problems are kept, bounded and tested

Ordered value differs from paid value on 0.32% of revenue orders; 1.37% of orders reach the carrier
before approval. None of that is corrected. Each is measured in `docs/data_quality.md` and bounded by
a dbt test, so a regression fails the build but the source noise stays visible.

## D10. The dashboard reads marts, including the fact tables

Filters are real because the fact marts carry the dimensions people filter on. Every chart is a
query against `marts.*`; nothing reads `raw.*` outside the ingestion step, and the API and dashboard
run on a read-only role that can only see `marts`.

## D11. Two local paths, and Docker is optional

`python scripts/db.py up` starts a real PostgreSQL 16 from the `pgserver` wheel, which works on
Linux, macOS and Windows without Docker or administrator rights. `docker compose up` is provided for
people who prefer containers, but no step of the project requires Docker.

## D12. The extract window is cut to complete months

2016 has 329 orders, and September and October 2018 are truncated. Every trend statement uses
January 2017 to August 2018, and `is_complete_month` marks the difference in the KPI mart, so the
choice is visible in the data rather than buried in a query.
