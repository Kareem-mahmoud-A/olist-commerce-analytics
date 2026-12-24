-- Customer-grain history on customer_unique_id, which is the person; the
-- customer_id column in the source is per order.
with orders as (
    select * from {{ ref('int_orders_enriched') }}
    where is_revenue_order
),

per_order as (
    select
        customer_unique_id,
        order_id,
        purchase_ts,
        purchase_month,
        order_value,
        row_number() over (
            partition by customer_unique_id order by purchase_ts
        ) as order_sequence
    from orders
)

select
    customer_unique_id,
    count(*)                                   as order_count,
    sum(order_value)                           as lifetime_value,
    min(purchase_ts)                           as first_order_ts,
    max(purchase_ts)                           as last_order_ts,
    min(purchase_month)                        as first_order_month,
    max(purchase_month)                        as last_order_month,
    max(order_sequence)                        as max_sequence
from per_order
group by customer_unique_id
