-- Transaction fact table. Grain: one row per purchase line.
select
    p.purchase_id,
    p.user_id       as user_key,
    p.product_id    as product_key,
    p.purchase_day  as date_key,
    p.purchase_date,
    p.quantity,
    p.unit_price,
    p.discount_amount,
    p.gross_amount,
    p.net_amount
from {{ ref('stg_purchases') }} p
