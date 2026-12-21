-- Products enriched with the category grouping lookup.
select
    p.product_id,
    p.product_sku,
    p.product_name,
    p.category_name,
    pc.category_group,
    p.list_price
from {{ ref('stg_products') }} p
left join {{ ref('product_categories') }} pc
    on p.category_name = pc.category_name
