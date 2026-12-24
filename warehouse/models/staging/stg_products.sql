with products as (
    select * from {{ source('raw', 'products') }}
),

translation as (
    select * from {{ ref('stg_category_translation') }}
),

renamed as (
    select
        p.product_id,
        nullif(lower(trim(p.product_category_name)), '')      as category_name,
        coalesce(t.category_name_english, 'unknown')          as category_name_english,
        nullif(p.product_name_lenght, '')::int                as name_length,
        nullif(p.product_description_lenght, '')::int         as description_length,
        nullif(p.product_photos_qty, '')::int                 as photos_qty,
        nullif(p.product_weight_g, '')::int                   as weight_g,
        nullif(p.product_length_cm, '')::int                  as length_cm,
        nullif(p.product_height_cm, '')::int                  as height_cm,
        nullif(p.product_width_cm, '')::int                   as width_cm
    from products p
    left join translation t on t.category_name = nullif(lower(trim(p.product_category_name)), '')
)

select * from renamed
