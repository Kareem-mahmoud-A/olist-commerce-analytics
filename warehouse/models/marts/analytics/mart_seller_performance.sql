with items as (
    select * from {{ ref('fct_order_items') }}
    where is_revenue_order
)

select
    seller_id,
    max(seller_state)                              as seller_state,
    count(distinct order_id)                       as orders,
    count(*)                                       as units,
    round(sum(price), 2)                           as revenue,
    round(sum(freight_value), 2)                   as freight,
    round(avg(review_score)::numeric, 3)           as avg_review_score,
    round(100.0 * count(*) filter (where is_late) / nullif(count(*) filter (where is_delivered), 0), 2)
                                                   as late_rate_pct,
    rank() over (order by sum(price) desc)         as revenue_rank
from items
group by seller_id
order by revenue desc
