-- The raw review table is not one row per review and not one row per order:
-- 99,224 rows, 98,410 distinct review_id and 98,673 distinct order_id.
-- Keep the latest review per review_id, then the latest review per order, so
-- the model is exactly one row per order. Both steps are tested downstream.
with source as (
    select * from {{ source('raw', 'order_reviews') }}
),

cleaned as (
    select
        review_id,
        order_id,
        review_score::int                              as review_score,
        nullif(trim(review_comment_title), '')         as review_comment_title,
        nullif(trim(review_comment_message), '')       as review_comment_message,
        nullif(review_creation_date, '')::timestamp    as review_created_ts,
        nullif(review_answer_timestamp, '')::timestamp as review_answered_ts
    from source
),

deduped_review as (
    select
        *,
        row_number() over (
            partition by review_id order by review_answered_ts desc nulls last
        ) as rn
    from cleaned
),

deduped_order as (
    select
        *,
        row_number() over (
            partition by order_id order by review_answered_ts desc nulls last
        ) as rn_order
    from deduped_review
    where rn = 1
)

select
    review_id,
    order_id,
    review_score,
    review_comment_title,
    review_comment_message,
    review_created_ts,
    review_answered_ts
from deduped_order
where rn_order = 1
