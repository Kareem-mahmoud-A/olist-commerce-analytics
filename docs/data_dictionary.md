# Data dictionary: marts

## Core

### `marts.fct_orders` (one row per order, 99,441 rows)

| Column | Meaning |
| --- | --- |
| order_id | Order identifier |
| customer_id | Per-order customer key from the source |
| customer_unique_id | The person; use this for customer counts |
| order_status | delivered, shipped, canceled, unavailable, invoiced, processing, created, approved |
| purchase_ts, purchase_date, purchase_month | When the order was placed |
| delivered_customer_ts, estimated_delivery_ts | Actual and promised delivery |
| customer_state, customer_city | Where the customer is |
| item_count, product_count, seller_count | Size and complexity of the order |
| item_value | Sum of item prices (merchandise) |
| freight_value | Sum of freight charged |
| order_value | item_value + freight_value |
| payment_value | Sum of payment rows |
| payment_count, max_installments, primary_payment_type | How it was paid |
| review_score, has_review_comment | Survey result, 1 to 5 |
| delivery_days, estimated_days, delay_days | Days to deliver, days promised, days late (negative = early) |
| approval_days, handover_days, last_mile_days | Stage timings |
| is_late | Delivered after the promised date |
| is_delivered, is_canceled, is_unavailable | Status flags |
| is_revenue_order | Not canceled and not unavailable: the revenue definition |
| is_complete_month | Month is fully inside the extract (2017-01 to 2018-08) |
| value_vs_payment_gap | order_value - payment_value, kept visible |

### `marts.fct_order_items` (one row per order line, 112,650 rows)
Order line with product, seller, category, customer state, price, freight, delivery and review.

### `marts.dim_customers`
One row per person: state, city, zip, first and last order, order count, lifetime value, is_repeat.

### `marts.dim_products`
Product with English category, dimensions, weight, volume and weight band.

### `marts.dim_sellers`
Seller with city and state.

### `marts.dim_dates`
Calendar spine, 2016-09-01 to 2018-12-31, with year, month, quarter, weekday and weekend flag.

## Analytics

| Model | Grain | Use |
| --- | --- | --- |
| `mart_kpi_monthly` | month | Orders, GMV, AOV, customers, new customers, review, late rate, delivery days |
| `mart_state_monthly` | month x customer state | Filtered views without touching facts |
| `mart_category_monthly` | month x category | Filtered views without touching facts |
| `mart_rfm` | customer | R, F, M scores and segment; recency measured from the last purchase in the data |
| `mart_cohort_retention` | cohort month x month index | Retention by acquisition cohort |
| `mart_product_performance` | category | Revenue, units, orders, price, review, late rate, rank |
| `mart_seller_performance` | seller | Revenue, units, review, late rate, rank |
| `mart_delivery_performance` | customer state | Promised vs actual days, late rate, review when late vs on time |
| `mart_payment_mix` | month x payment type | Value, orders, instalments |
| `mart_revenue_by_state` | state | Revenue, share, late rate, coordinates for a map |

## Definitions used everywhere

- **Revenue order**: `order_status not in ('canceled','unavailable')`.
- **GMV**: item value plus freight value on revenue orders.
- **Late**: delivered date after the estimated delivery date at purchase.
- **Active customer**: a person with at least one revenue order in the period.
- **Repeat customer**: a person with more than one revenue order in the extract.
