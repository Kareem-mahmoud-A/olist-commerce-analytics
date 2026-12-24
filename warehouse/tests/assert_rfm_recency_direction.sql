-- Recency must point the right way: the segments built on "recent" must have a
-- smaller average recency than the segments built on "old". If this ever
-- inverts, every segment label on the dashboard is a lie.
with s as (
    select
        avg(case when segment in ('Champions', 'New', 'Potential loyalist') then recency_days end) as recent_avg,
        avg(case when segment in ('Hibernating', 'At risk') then recency_days end) as old_avg
    from {{ ref('mart_rfm') }}
)
select * from s
where recent_avg is null or old_avg is null or recent_avg >= old_avg
