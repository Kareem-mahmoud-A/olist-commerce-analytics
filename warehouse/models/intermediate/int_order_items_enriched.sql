-- Item-grain facts with product category, seller geography and the order's
-- delivery and review outcomes attached, for product and seller analysis.
with items as (
    select * from {{ ref('stg_order_items') }}
),

orders as (
    select
        order_id, purchase_ts, purchase_month, purchase_date, customer_state,
        order_status, review_score, delivery_days, delay_days, is_delivered,
        is_revenue_order, is_late
    from {{ ref('int_orders_enriched') }}
),

products as (
    select product_id, category_name_english, weight_g from {{ ref('stg_products') }}
),

sellers as (
    select seller_id, state as seller_state, city as seller_city from {{ ref('stg_sellers') }}
)

select
    i.order_id,
    i.order_item_id,
    i.product_id,
    i.seller_id,
    coalesce(p.category_name_english, 'unknown') as category_name,
    p.weight_g,
    s.seller_state,
    s.seller_city,
    o.customer_state,
    o.order_status,
    o.is_revenue_order,
    o.is_delivered,
    o.is_late,
    i.price,
    i.freight_value,
    o.purchase_ts,
    o.purchase_date,
    o.purchase_month,
    o.delivery_days,
    o.delay_days,
    o.review_score
from items i
inner join orders o   on o.order_id = i.order_id
left join products p  on p.product_id = i.product_id
left join sellers s   on s.seller_id = i.seller_id
