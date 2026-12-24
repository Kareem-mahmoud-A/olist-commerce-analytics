# Olist commerce analytics

**Live: https://kareem-mahmoud-a.github.io/olist-commerce-analytics/**

An analytics platform over two years of a Brazilian marketplace. A PostgreSQL warehouse built with
dbt, tested at every layer, served by a static React app that needs no server. Every figure on the
site comes from a dbt mart, is exported once by `analysis/export_json.py`, and can be rebuilt from the
raw CSVs with one command.

## The question

A marketplace that sells once to almost everyone has a different problem from a subscription business.
Where does revenue actually come from, is it spread across the country or concentrated in a few states,
does service quality show up in what customers say, and what does the customer base look like when
96.96% of people buy exactly once?

The work is answering those questions with numbers that trace back to a query, and refusing to answer
the ones the data cannot support.

## The data

[Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce):
99,441 orders placed between September 2016 and October 2018, with line items, payments, reviews,
customers, sellers, products and a geolocation table. Nine CSVs, downloaded with SHA-256 checksums
verified. Licence CC BY-NC-SA 4.0, so this is a non-commercial portfolio piece and the derived tables
carry the same licence. See [DATA_LICENCE.md](DATA_LICENCE.md).

The site reports the complete months only, January 2017 to August 2018. September to December 2016 is
a partial launch period and September to October 2018 is a partial tail.

## What it finds

| Measure | Value |
| --- | ---: |
| GMV (merchandise plus freight, revenue orders) | R$ 15,683,706.74 |
| Orders | 97,910 |
| Average order value | R$ 160.18 |
| Distinct customers | 94,707 |
| Repeat-purchase rate | 3.0% |
| Month-1 retention, pooled across cohorts | 0.45% |
| Average review score | 4.12 / 5 |
| Late deliveries | 6.8% of delivered orders |

Three findings worth the reader's time:

- **A late delivery costs 1.93 review points.** Orders that arrive late average 2.36, on-time orders
  4.29. Delivery is the product.
- **Revenue is concentrated.** Sao Paulo alone is 37.4% of GMV; SP and Rio de Janeiro together cross
  half of it (50.8%); the top three states reach 62.5%.
- **The marketplace sells once.** 3.0% of customers ever order again and month-1 retention is 0.45%,
  so acquisition, not retention, is the lever. That is why the customer page leads with segment size
  and not with a loyalty curve.

What this project deliberately does **not** report: gross margin, contribution or profit. The dataset
has no product cost, and inventing one would make every margin number fiction.

## How it is built

```
CSV (9 files, checksums verified)
  └─ ingest/download.py, ingest/load_raw.py
       └─ PostgreSQL  raw.*            all TEXT, load audit with sha256 and row counts
            └─ dbt staging.*           typed, trimmed, de-duplicated, tested
                 └─ dbt intermediate.* order- and item-grain joins
                      └─ dbt marts.*   star schema + analytics marts
                           ├─ analysis/export_json.py  one JSON per page
                           │    └─ web/  React + Vite, static, filters in the browser
                           ├─ FastAPI  /kpis, /revenue, /customers, /products, /delivery, /payments
                           └─ Streamlit 5 pages, the internal quick-look
```

28 dbt models, 82 data tests, 18 Python tests. The API and the dashboard read with a role that can
only see `marts`.

Two front ends share the same marts. `web/` is the reference interface: React and Vite, static build,
no server at runtime, five pages (overview, customers, delivery and payments, products, geography).
`dashboard/` is Streamlit and stays in the repo as the internal tool: same numbers, faster to change,
not the interface shown to visitors.

## What the data cannot answer

- **Category by state.** The marts hold category performance and state performance separately, so the
  site cannot answer "which categories sell in which states". The product-category filter therefore
  applies to the category panels only, and the geography page is not crossed with it. A category by
  state mart is the obvious next model, and it is not built rather than faked in the browser.
- **Margin, cost and profit.** There is no product cost anywhere in the dataset.
- **Product names.** The extract has category names but no product names, so products are identified by
  a short prefix of their hash, with the rank and category leading the table so a reader can still see
  what sells.
- **Acquisition and marketing spend.** No channel, campaign or cost data, so no CAC, ROAS or attribution.
- **Returns and cancellations as a customer experience.** Only order status is recorded, not the reason.
- **Who the customers are.** `customer_unique_id` identifies a person across orders, but there is no
  demographic or account data behind it.
- **Review sentiment.** Reviews are a 1 to 5 score with an optional comment; the score is only present
  for people who chose to review, which biases it toward strong reactions.

Every one of these is a real gap in the source, not a missing query. [docs/decisions.md](docs/decisions.md)
records the reasoning, including which panels were removed because the data could not carry them.

## Run it locally (no Docker required)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

make up          # starts PostgreSQL 16 from a Python wheel and writes .env
make ingest      # downloads the 9 CSVs (verifies SHA-256) and loads the raw schema
make dbt         # builds and tests every model
make test        # API and dashboard tests
make api         # http://localhost:8000/docs
make dash        # http://localhost:8501  (Streamlit, internal)
make web         # exports the data and builds the React app into web/dist
```

`make all` runs up, ingest, dbt, test and docs in one go. `pgserver` ships PostgreSQL binaries for
Linux, macOS and Windows, so this path needs no Docker, no administrator rights and no database
server installed. If you prefer containers, `docker compose up` starts the database, the API on :8000
and the dashboard on :8501.

## What is tested

- **dbt (82 tests)**: uniqueness and not-null on every key, relationships between facts and
  dimensions, accepted values for statuses and payment types, and singular tests for revenue
  reconciliation, negative amounts, date range, review de-duplication, RFM score correctness, recency
  direction and metric ranges.
- **pytest (18 tests)**: every API endpoint against the real warehouse (shape, filters, validation
  errors, ordering), and every dashboard page executed headlessly with Streamlit's AppTest, including
  a test that the filters change the numbers and one that an empty period shows a message instead of a
  traceback.
- **CI**: `.github/workflows/ci.yml` runs the whole pipeline against a PostgreSQL service on every push.

## Data quality

[docs/data_quality.md](docs/data_quality.md) is generated from the warehouse. Highlights: the raw
review table has 99,224 rows for 98,673 orders and is de-duplicated to one review per order; 775
orders have no line items; ordered and paid value differ by more than one cent on 0.32% of revenue
orders (R$ 3,609.98 in total on R$ 15.7m); 1.37% of orders reach the carrier before approval. None of
it is corrected. Each is measured and bounded by a test.

## Layout

```
ingest/        download and load the raw layer (no transformation)
warehouse/     dbt project: staging, intermediate, marts, tests
api/           FastAPI service, SQL, tests, read-only role script
dashboard/     Streamlit app: 5 pages, shared filters, error and empty states
web/           React front end, exported page data, design tokens
analysis/      scripts that regenerate the report numbers, data quality doc and figures
docs/          management report, data quality, data dictionary, decisions
deploy/        free-tier deployment notes (Neon, Render, Streamlit Cloud, Pages)
```

## Licence

Code in this repository: use it, read it, learn from it. The **data** is CC BY-NC-SA 4.0: attribution
required, non-commercial only, derived tables share the same licence. See [DATA_LICENCE.md](DATA_LICENCE.md).
