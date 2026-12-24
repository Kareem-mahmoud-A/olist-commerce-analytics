-- One row per calendar month: the numbers a manager reads first.
-- Revenue counts orders that were not canceled or unavailable, which is the
-- definition used everywhere in this project (is_revenue_order).
with months as (
    select distinct month_start from {{ ref('dim_dates') }}
),

orders as (
    select * from {{ ref('fct_orders') }}
),

monthly as (
    select
        purchase_month as month_start,
        count(*)                                                   as orders,
        count(*) filter (where is_revenue_order)                   as revenue_orders,
        count(*) filter (where is_delivered)                       as delivered_orders,
        count(*) filter (where is_canceled)                        as canceled_orders,
        count(*) filter (where is_unavailable)                     as unavailable_orders,
        coalesce(sum(item_value)    filter (where is_revenue_order), 0) as merchandise_revenue,
        coalesce(sum(freight_value) filter (where is_revenue_order), 0) as freight_revenue,
        coalesce(sum(order_value)   filter (where is_revenue_order), 0) as gmv,
        coalesce(sum(item_count)    filter (where is_revenue_order), 0) as items,
        count(distinct customer_unique_id) filter (where is_revenue_order) as active_customers,
        avg(review_score)  filter (where is_revenue_order)         as avg_review_score,
        count(*) filter (where is_delivered and is_late)           as late_orders,
        count(*) filter (where is_delivered)                       as delivered_with_date,
        avg(delivery_days) filter (where is_delivered)             as avg_delivery_days,
        percentile_cont(0.9) within group (order by delivery_days)
            filter (where is_delivered)                            as p90_delivery_days,
        bool_or(is_complete_month)                                 as is_complete_month
    from orders
    group by purchase_month
),

new_customers as (
    select first_order_month as month_start, count(*) as new_customers
    from {{ ref('dim_customers') }}
    group by first_order_month
)

select
    m.month_start,
    coalesce(o.orders, 0)                                               as orders,
    coalesce(o.revenue_orders, 0)                                       as revenue_orders,
    coalesce(o.delivered_orders, 0)                                     as delivered_orders,
    coalesce(o.canceled_orders, 0)                                      as canceled_orders,
    coalesce(o.unavailable_orders, 0)                                   as unavailable_orders,
    coalesce(o.merchandise_revenue, 0)                                  as merchandise_revenue,
    coalesce(o.freight_revenue, 0)                                      as freight_revenue,
    coalesce(o.gmv, 0)                                                  as gmv,
    coalesce(o.items, 0)                                                as items,
    coalesce(o.active_customers, 0)                                     as active_customers,
    coalesce(n.new_customers, 0)                                        as new_customers,
    round(o.gmv / nullif(o.revenue_orders, 0), 2)                       as avg_order_value,
    round(o.merchandise_revenue / nullif(o.revenue_orders, 0), 2)       as avg_merchandise_value,
    round(100.0 * o.freight_revenue / nullif(o.merchandise_revenue, 0), 2) as freight_pct_of_merchandise,
    round(o.avg_review_score::numeric, 3)                               as avg_review_score,
    coalesce(o.late_orders, 0)                                          as late_orders,
    round(100.0 * o.late_orders / nullif(o.delivered_with_date, 0), 2)  as late_rate_pct,
    round(o.avg_delivery_days::numeric, 2)                              as avg_delivery_days,
    round(o.p90_delivery_days::numeric, 2)                              as p90_delivery_days,
    coalesce(o.is_complete_month, false)                                as is_complete_month
from months m
left join monthly o on o.month_start = m.month_start
left join new_customers n on n.month_start = m.month_start
order by m.month_start
