-- Category level performance. Category is the English name from the source
-- translation table; products without a category are kept as 'unknown'
-- rather than dropped.
with items as (
    select * from {{ ref('fct_order_items') }}
    where is_revenue_order
),

agg as (
    select
        category_name as category,
        count(distinct product_id) as products,
        count(distinct order_id)   as orders,
        count(*)                   as units,
        sum(price)                 as revenue,
        sum(freight_value)         as freight,
        avg(price)                 as avg_item_price,
        avg(review_score)          as avg_review_score,
        count(*) filter (where is_late) as late_units,
        count(*) filter (where is_delivered) as delivered_units
    from items
    group by category_name
)

select
    category,
    products,
    orders,
    units,
    round(revenue, 2)                                   as revenue,
    round(freight, 2)                                   as freight,
    round(avg_item_price, 2)                            as avg_item_price,
    round(avg_review_score::numeric, 3)                 as avg_review_score,
    round(100.0 * late_units / nullif(delivered_units, 0), 2) as late_rate_pct,
    round(100.0 * revenue / sum(revenue) over (), 2)    as revenue_share_pct,
    rank() over (order by revenue desc)                 as revenue_rank
from agg
order by revenue desc
