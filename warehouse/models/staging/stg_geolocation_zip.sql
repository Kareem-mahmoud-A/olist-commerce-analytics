-- 1,000,163 raw rows describe only 19,015 zip prefixes. Keep one row per prefix
-- (mean coordinates, modal city and state) so the warehouse stays small enough
-- for a 1 GB hosted database while losing nothing the analysis needs.
with source as (
    select
        lpad(trim(geolocation_zip_code_prefix), 5, '0') as zip_code_prefix,
        nullif(geolocation_lat, '')::numeric(10, 7)     as lat,
        nullif(geolocation_lng, '')::numeric(10, 7)     as lng,
        lower(trim(geolocation_city))                   as city,
        upper(trim(geolocation_state))                  as state
    from {{ source('raw', 'geolocation') }}
),

valid as (
    select * from source
    where lat is not null and lng is not null
      and lat between -90 and 90 and lng between -180 and 180
)

select
    zip_code_prefix,
    avg(lat) as lat,
    avg(lng) as lng,
    mode() within group (order by state) as state,
    mode() within group (order by city)  as city,
    count(*)                             as raw_rows
from valid
group by zip_code_prefix
