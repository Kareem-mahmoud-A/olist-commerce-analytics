-- Delivery promise versus reality, by customer state. This is where the
-- "is the promise honest" question is answered with numbers.
with orders as (
    select * from {{ ref('fct_orders') }}
    where is_revenue_order
)

select
    customer_state,
    count(*)                                             as orders,
    count(*) filter (where is_delivered)                 as delivered_orders,
    round(avg(delivery_days) filter (where is_delivered)::numeric, 2)      as avg_delivery_days,
    round(avg(estimated_days) filter (where is_delivered)::numeric, 2)     as avg_promised_days,
    round(percentile_cont(0.9) within group (order by delivery_days)
          filter (where is_delivered)::numeric, 2)                       as p90_delivery_days,
    count(*) filter (where is_delivered and is_late)     as late_orders,
    round(100.0 * count(*) filter (where is_delivered and is_late)
          / nullif(count(*) filter (where is_delivered), 0), 2)          as late_rate_pct,
    round(avg(delay_days) filter (where is_delivered and delay_days > 0)::numeric, 2) as avg_days_late_when_late,
    round(avg(review_score) filter (where is_delivered)::numeric, 3)       as avg_review_score,
    round(avg(review_score) filter (where is_delivered and is_late)::numeric, 3) as avg_review_when_late,
    round(avg(review_score) filter (where is_delivered and not is_late)::numeric, 3) as avg_review_when_on_time
from orders
group by customer_state
order by orders desc
