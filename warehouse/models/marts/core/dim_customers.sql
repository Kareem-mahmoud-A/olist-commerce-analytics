with history as (
    select * from {{ ref('int_customer_orders') }}
),

profile as (
    select
        o.customer_unique_id,
        max(o.customer_state) as customer_state,
        max(o.customer_city)  as customer_city,
        max(o.customer_zip_code_prefix) as zip_code_prefix
    from {{ ref('int_orders_enriched') }} o
    where o.is_revenue_order
    group by o.customer_unique_id
)

select
    h.customer_unique_id,
    p.customer_state,
    p.customer_city,
    p.zip_code_prefix,
    h.first_order_ts,
    h.last_order_ts,
    h.first_order_month,
    h.last_order_month,
    h.order_count,
    h.lifetime_value,
    (h.order_count > 1) as is_repeat_customer
from history h
left join profile p on p.customer_unique_id = h.customer_unique_id
