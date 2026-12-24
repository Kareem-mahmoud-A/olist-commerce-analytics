-- Month by product category. Same purpose as mart_state_monthly for the
-- category filter.
with items as (
    select * from {{ ref('fct_order_items') }}
    where is_revenue_order
)

select
    purchase_month as month_start,
    category_name as category,
    count(distinct order_id)  as orders,
    count(*)                  as units,
    round(sum(price), 2)      as revenue,
    round(sum(freight_value), 2) as freight,
    round(avg(price), 2)      as avg_item_price,
    round(avg(review_score)::numeric, 3) as avg_review_score,
    round(100.0 * count(*) filter (where is_late)
          / nullif(count(*) filter (where is_delivered), 0), 2) as late_rate_pct
from items
group by purchase_month, category_name
order by purchase_month, revenue desc
