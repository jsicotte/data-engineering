-- Products as they exist in the operational system.
select
    p.id              as product_id,
    p.sku             as product_sku,
    p.name            as product_name,
    p.category        as category_name,
    p.list_price      as list_price
from {{ source('oltp', 'products') }} p
