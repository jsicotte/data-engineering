-- Product dimension.
select
    product_id      as product_key,
    product_sku,
    product_name,
    category_name,
    category_group,
    list_price
from {{ ref('stg_products') }}
