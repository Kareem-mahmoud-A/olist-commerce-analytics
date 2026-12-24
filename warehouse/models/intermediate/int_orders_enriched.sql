-- Order-grain spine: one row per order_id, with item, payment, review and
-- delivery facts attached. Every downstream mart reads from here or from
-- fct_orders, so the definitions of revenue, lateness and delivery time are
-- written once.
with orders as (
    select * from {{ ref('stg_orders') }}
),

items as (
    select
        order_id,
        count(*)                    as item_count,
        count(distinct product_id)  as product_count,
        count(distinct seller_id)   as seller_count,
        sum(price)                  as item_value,
        sum(freight_value)          as freight_value
    from {{ ref('stg_order_items') }}
    group by order_id
),

payments as (
    select
        order_id,
        count(*)               as payment_count,
        sum(payment_value)     as payment_value,
        max(payment_installments) as max_installments
    from {{ ref('stg_order_payments') }}
    group by order_id
),

primary_payment as (
    select order_id, payment_type as primary_payment_type
    from (
        select
            order_id,
            payment_type,
            row_number() over (
                partition by order_id order by payment_value desc, payment_sequential
            ) as rn
        from {{ ref('stg_order_payments') }}
    ) ranked
    where rn = 1
),

reviews as (
    select
        order_id,
        review_score,
        (review_comment_message is not null) as has_review_comment
    from {{ ref('stg_order_reviews') }}
),

customers as (
    select * from {{ ref('stg_customers') }}
)

select
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    o.order_status,
    o.purchase_ts,
    o.approved_ts,
    o.delivered_carrier_ts,
    o.delivered_customer_ts,
    o.estimated_delivery_ts,
    o.purchase_ts::date                    as purchase_date,
    date_trunc('month', o.purchase_ts)::date as purchase_month,
    c.city                                 as customer_city,
    c.state                                as customer_state,
    c.zip_code_prefix                      as customer_zip_code_prefix,

    coalesce(i.item_count, 0)              as item_count,
    coalesce(i.product_count, 0)           as product_count,
    coalesce(i.seller_count, 0)            as seller_count,
    coalesce(i.item_value, 0)              as item_value,
    coalesce(i.freight_value, 0)           as freight_value,
    coalesce(i.item_value, 0) + coalesce(i.freight_value, 0) as order_value,

    coalesce(p.payment_count, 0)           as payment_count,
    coalesce(p.payment_value, 0)           as payment_value,
    p.max_installments,
    pp.primary_payment_type,

    r.review_score,
    coalesce(r.has_review_comment, false)  as has_review_comment,

    -- delivery clocks, in days
    case when o.delivered_customer_ts is not null
         then (o.delivered_customer_ts::date - o.purchase_ts::date) end        as delivery_days,
    case when o.estimated_delivery_ts is not null
         then (o.estimated_delivery_ts::date - o.purchase_ts::date) end        as estimated_days,
    case when o.delivered_customer_ts is not null and o.estimated_delivery_ts is not null
         then (o.delivered_customer_ts::date - o.estimated_delivery_ts::date) end as delay_days,
    case when o.approved_ts is not null
         then (o.approved_ts::date - o.purchase_ts::date) end                  as approval_days,
    case when o.delivered_carrier_ts is not null and o.approved_ts is not null
         then (o.delivered_carrier_ts::date - o.approved_ts::date) end         as handover_days,
    case when o.delivered_customer_ts is not null and o.delivered_carrier_ts is not null
         then (o.delivered_customer_ts::date - o.delivered_carrier_ts::date) end as last_mile_days,

    -- a delivery is late when it landed after the date promised at purchase
    case when o.delivered_customer_ts is not null and o.estimated_delivery_ts is not null
         then (o.delivered_customer_ts::date > o.estimated_delivery_ts::date) end as is_late,

    -- status flags used by every mart
    (o.order_status = 'delivered' and o.delivered_customer_ts is not null) as is_delivered,
    (o.order_status = 'canceled')    as is_canceled,
    (o.order_status = 'unavailable') as is_unavailable,
    -- canceled and unavailable orders never produced revenue
    (o.order_status not in ('canceled', 'unavailable')) as is_revenue_order,
    -- a complete month is one with the full calendar month inside the data
    (date_trunc('month', o.purchase_ts)::date between date '2017-01-01' and date '2018-08-01')
                                                                          as is_complete_month

from orders o
left join items i      on i.order_id = o.order_id
left join payments p   on p.order_id = o.order_id
left join primary_payment pp on pp.order_id = o.order_id
left join reviews r    on r.order_id = o.order_id
left join customers c  on c.customer_id = o.customer_id
