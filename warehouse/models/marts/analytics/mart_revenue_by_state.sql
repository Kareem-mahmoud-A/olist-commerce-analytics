-- Revenue by customer state, with an average coordinate so a map can be drawn
-- without shipping the million-row geolocation file to the browser.
with orders as (
    select * from {{ ref('fct_orders') }}
    where is_revenue_order
),

by_state as (
    select
        customer_state,
        count(*)                        as orders,
        count(distinct customer_unique_id) as customers,
        round(sum(order_value), 2)      as revenue,
        round(avg(order_value), 2)      as avg_order_value,
        round(100.0 * count(*) filter (where is_delivered and is_late)
              / nullif(count(*) filter (where is_delivered), 0), 2) as late_rate_pct
    from orders
    group by customer_state
),

geo as (
    select
        state as customer_state,
        round(sum(lat * raw_rows) / sum(raw_rows), 4) as lat,
        round(sum(lng * raw_rows) / sum(raw_rows), 4) as lng
    from {{ ref('stg_geolocation_zip') }}
    where state is not null
    group by state
)

select
    s.customer_state,
    s.orders,
    s.customers,
    s.revenue,
    s.avg_order_value,
    s.late_rate_pct,
    round(100.0 * s.revenue / sum(s.revenue) over (), 2) as revenue_share_pct,
    g.lat,
    g.lng
from by_state s
left join geo g on g.customer_state = s.customer_state
order by s.revenue desc
