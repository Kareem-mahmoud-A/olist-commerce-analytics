"""SQL used by the API. Every query reads a mart, never the raw tables, and is
parameterised. Keeping the SQL here means the API tests and the dashboard can
be checked against the same definitions."""
from __future__ import annotations

MONTHLY_KPIS = """
select month_start, orders, revenue_orders, delivered_orders, canceled_orders,
       merchandise_revenue, freight_revenue, gmv, items, active_customers,
       new_customers, avg_order_value, avg_review_score, late_rate_pct,
       avg_delivery_days, p90_delivery_days, is_complete_month
from marts.mart_kpi_monthly
where month_start between %(start)s and %(end)s
order by month_start
"""

MONTHLY_KPIS_BY_STATE = """
select month_start,
       sum(orders)                     as orders,
       sum(gmv)                        as gmv,
       sum(customers)                  as active_customers,
       round(sum(gmv) / nullif(sum(orders), 0), 2) as avg_order_value,
       round(avg(avg_review_score), 3)  as avg_review_score,
       round(avg(late_rate_pct), 2)     as late_rate_pct
from marts.mart_state_monthly
where month_start between %(start)s and %(end)s
  and customer_state = %(state)s
group by month_start
order by month_start
"""

SUMMARY = """
select coalesce(sum(orders), 0)              as orders,
       coalesce(sum(revenue_orders), 0)      as revenue_orders,
       coalesce(sum(gmv), 0)                 as gmv,
       coalesce(sum(merchandise_revenue), 0) as merchandise_revenue,
       coalesce(sum(freight_revenue), 0)     as freight_revenue,
       coalesce(sum(active_customers), 0)    as customer_months,
       round(sum(gmv) / nullif(sum(revenue_orders), 0), 2) as avg_order_value,
       round(avg(nullif(avg_review_score, 0)), 3) as avg_review_score,
       round(avg(late_rate_pct), 2)          as late_rate_pct
from marts.mart_kpi_monthly
where month_start between %(start)s and %(end)s
"""

SUMMARY_BY_STATE = """
select coalesce(sum(orders), 0)  as orders,
       coalesce(sum(gmv), 0)     as gmv,
       round(sum(gmv) / nullif(sum(orders), 0), 2) as avg_order_value,
       round(avg(avg_review_score), 3) as avg_review_score,
       round(avg(late_rate_pct), 2)    as late_rate_pct
from marts.mart_state_monthly
where month_start between %(start)s and %(end)s
  and customer_state = %(state)s
"""

REVENUE_BY_STATE = """
select customer_state, orders, customers, revenue, avg_order_value,
       late_rate_pct, revenue_share_pct, lat, lng
from marts.mart_revenue_by_state
order by revenue desc
"""

REVENUE_BY_CATEGORY = """
select category,
       sum(units)     as units,
       sum(orders)    as order_lines,
       round(sum(revenue), 2) as revenue,
       round(avg(avg_item_price), 2) as avg_item_price,
       round(avg(avg_review_score), 3) as avg_review_score,
       round(avg(late_rate_pct), 2) as late_rate_pct
from marts.mart_category_monthly
where month_start between %(start)s and %(end)s
  and (%(category)s is null or category = %(category)s)
group by category
order by revenue desc
"""

RFM_SEGMENTS = """
select segment,
       count(*)                          as customers,
       round(sum(monetary), 2)           as monetary,
       round(avg(monetary), 2)           as avg_monetary,
       round(avg(frequency), 2)          as avg_frequency,
       round(avg(recency_days), 1)       as avg_recency_days,
       round(100.0 * sum(monetary) / sum(sum(monetary)) over (), 2) as revenue_share_pct
from marts.mart_rfm
group by segment
order by monetary desc
"""

RFM_CUSTOMERS = """
select customer_unique_id, segment, recency_days, frequency, monetary,
       r_score, f_score, m_score, last_purchase_date
from marts.mart_rfm
where (%(segment)s is null or segment = %(segment)s)
order by monetary desc
limit %(limit)s
"""

COHORTS = """
select cohort_month, cohort_size, activity_month, month_index, customers, retention_pct
from marts.mart_cohort_retention
where cohort_month >= %(start)s
order by cohort_month, month_index
"""

TOP_PRODUCTS = """
select product_id, category_name, units, orders, revenue, avg_price, avg_review_score, late_rate_pct
from (
    select i.product_id,
           max(i.category_name)            as category_name,
           count(*)                        as units,
           count(distinct i.order_id)      as orders,
           round(sum(i.price), 2)          as revenue,
           round(avg(i.price), 2)          as avg_price,
           round(avg(i.review_score)::numeric, 3) as avg_review_score,
           round(100.0 * count(*) filter (where i.is_late)
                 / nullif(count(*) filter (where i.is_delivered), 0), 2) as late_rate_pct
    from marts.fct_order_items i
    where i.is_revenue_order
      and i.purchase_month between %(start)s and %(end)s
    group by i.product_id
) p
order by revenue desc
limit %(limit)s
"""

DELIVERY_PERFORMANCE = """
select customer_state, orders, delivered_orders, avg_delivery_days, avg_promised_days,
       p90_delivery_days, late_orders, late_rate_pct, avg_days_late_when_late,
       avg_review_score, avg_review_when_late, avg_review_when_on_time
from marts.mart_delivery_performance
order by orders desc
"""

PAYMENT_MIX = """
select payment_type,
       sum(orders)          as orders,
       round(sum(payment_value), 2) as payment_value,
       round(avg(avg_installments), 2) as avg_installments
from marts.mart_payment_mix
where month_start between %(start)s and %(end)s
group by payment_type
order by payment_value desc
"""

HEALTH = """
select (select count(*) from marts.fct_orders)      as orders,
       (select count(*) from marts.mart_rfm)        as rfm_customers,
       (select count(*) from marts.mart_kpi_monthly) as months,
       (select max(month_start) from marts.mart_kpi_monthly) as last_month
"""
