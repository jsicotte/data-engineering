-- One row per purchase line, with monetary measures made explicit.
select
    id                                              as purchase_id,
    user_id,
    product_id,
    quantity,
    unit_price,
    discount_amount,
    (quantity * unit_price)                         as gross_amount,
    (quantity * unit_price) - discount_amount       as net_amount,
    purchase_date,
    purchase_date::date                             as purchase_day
from {{ source('oltp', 'purchases') }}
