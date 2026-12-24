-- Month by customer state. Exists so the dashboard and the API can filter by
-- state without ever touching the fact table.
with orders as (
    select * from {{ ref('fct_orders') }}
    where is_revenue_order
)

select
    purchase_month as month_start,
    customer_state,
    count(*)                            as orders,
    count(distinct customer_unique_id)  as customers,
    round(sum(order_value), 2)          as gmv,
    round(avg(order_value), 2)          as avg_order_value,
    round(avg(review_score)::numeric, 3) as avg_review_score,
    round(100.0 * count(*) filter (where is_delivered and is_late)
          / nullif(count(*) filter (where is_delivered), 0), 2) as late_rate_pct,
    round(100.0 * sum(freight_value) / nullif(sum(item_value), 0), 2) as freight_pct_of_merchandise
from orders
group by purchase_month, customer_state
order by purchase_month, gmv desc
