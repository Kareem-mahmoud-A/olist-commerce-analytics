with products as (
    select * from {{ ref('stg_products') }}
)

select
    product_id,
    category_name_english as category,
    name_length,
    description_length,
    photos_qty,
    weight_g,
    length_cm,
    height_cm,
    width_cm,
    -- volume in litres, null when any dimension is missing
    round((length_cm * height_cm * width_cm)::numeric / 1000.0, 2) as volume_litres,
    case
        when weight_g is null then 'unknown'
        when weight_g < 500 then 'under 500 g'
        when weight_g < 2000 then '500 g to 2 kg'
        when weight_g < 5000 then '2 to 5 kg'
        else '5 kg and over'
    end as weight_band
from products
