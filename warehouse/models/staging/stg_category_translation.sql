-- The source file is UTF-8 with a BOM, which lands on the first column value.
with source as (
    select * from {{ source('raw', 'category_translation') }}
)

select
    lower(trim(replace(product_category_name, chr(65279), ''))) as category_name,
    lower(trim(product_category_name_english))                  as category_name_english
from source
