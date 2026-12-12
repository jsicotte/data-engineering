-- Products enriched with the category grouping lookup.
select
    p.id              as product_id,
    p.sku             as product_sku,
    p.name            as product_name,
    p.category        as category_name,
    pc.category_group as category_group,
    p.list_price      as list_price
from {{ source('oltp', 'products') }} p
left join {{ ref('product_categories') }} pc
    on p.category = pc.category_name
