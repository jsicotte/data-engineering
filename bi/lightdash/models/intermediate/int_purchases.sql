-- Purchase lines with the monetary measures made explicit.
select
    purchase_id,
    user_id,
    product_id,
    quantity,
    unit_price,
    discount_amount,
    (quantity * unit_price)                   as gross_amount,
    (quantity * unit_price) - discount_amount as net_amount,
    purchase_date,
    purchase_day
from {{ ref('stg_purchases') }}
