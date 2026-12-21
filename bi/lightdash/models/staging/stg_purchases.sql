-- One row per purchase line, renamed and typed.
select
    id                                  as purchase_id,
    user_id,
    product_id,
    quantity,
    unit_price,
    discount_amount,
    purchase_date,
    toDate(purchase_date)               as purchase_day
from {{ source('oltp', 'purchases') }}
