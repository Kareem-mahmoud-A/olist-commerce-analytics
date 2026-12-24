with gaps as (
    select
        count(*) as revenue_orders,
        count(*) filter (where abs(value_vs_payment_gap) > 0.01) as orders_with_gap
    from {{ ref('fct_orders') }}
    where is_revenue_order
)
select revenue_orders, orders_with_gap,
       round(100.0 * orders_with_gap / nullif(revenue_orders, 0), 3) as pct_with_gap
from gaps
where 100.0 * orders_with_gap / nullif(revenue_orders, 0) > 0.5
