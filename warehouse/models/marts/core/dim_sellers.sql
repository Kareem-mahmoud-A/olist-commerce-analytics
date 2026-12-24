select
    seller_id,
    city as seller_city,
    state as seller_state,
    zip_code_prefix
from {{ ref('stg_sellers') }}
