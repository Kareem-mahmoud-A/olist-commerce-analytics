-- RFM segmentation at the person level (customer_unique_id).
--
-- Two deliberate choices, both driven by what the data actually looks like:
--
-- 1. Frequency is banded, not quintiled. 96.96% of customers bought exactly
--    once, so ntile() over frequency would scatter 92k single-purchase people
--    across five "frequency scores" at random. Bands keep the score honest:
--    1 order = 1, 2 = 2, 3 = 3, 4 = 4, 5 or more = 5.
-- 2. Segments use recency and frequency only. Monetary is scored and kept for
--    ranking, but it does not define a segment, because in a marketplace with
--    almost no repeat buying, spend mostly reflects one large basket.
--
-- Recency is measured against the last purchase date in the data (2018-10-17),
-- not against today, because this is a historical extract.
with orders as (
    select * from {{ ref('fct_orders') }}
    where is_revenue_order
),

reference as (
    select max(purchase_date) as reference_date from orders
),

customer_metrics as (
    select
        customer_unique_id,
        max(purchase_date) as last_purchase_date,
        min(purchase_date) as first_purchase_date,
        count(*)           as frequency,
        sum(order_value)   as monetary
    from orders
    group by customer_unique_id
),

scored as (
    select
        m.*,
        (r.reference_date - m.last_purchase_date) as recency_days
    from customer_metrics m
    cross join reference r
),

scores as (
    select
        *,
        -- score 5 is the most recent: ntile over descending recency
        ntile(5) over (order by recency_days desc) as r_score,
        case
            when frequency >= 5 then 5
            when frequency = 4 then 4
            when frequency = 3 then 3
            when frequency = 2 then 2
            else 1
        end as f_score,
        ntile(5) over (order by monetary asc) as m_score
    from scored
)

select
    customer_unique_id,
    first_purchase_date,
    last_purchase_date,
    recency_days,
    frequency,
    round(monetary, 2) as monetary,
    r_score,
    f_score,
    m_score,
    r_score + f_score + m_score as rfm_total,
    case
        when r_score >= 4 and f_score >= 4 then 'Champions'
        when r_score >= 3 and f_score >= 3 then 'Loyal'
        when r_score >= 4 and f_score = 2 then 'Potential loyalist'
        when r_score >= 4 and f_score = 1 then 'New'
        when r_score <= 2 and f_score >= 2 then 'At risk'
        when r_score <= 2 and f_score = 1 then 'Hibernating'
        else 'Needs attention'
    end as segment
from scores
