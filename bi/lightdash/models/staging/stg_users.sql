-- Users as they exist in the operational system.
select
    u.id            as user_id,
    u.name          as user_name,
    u.email         as user_email,
    u.country       as country_name,
    toDate(u.signup_date) as signup_date
from {{ source('oltp', 'users') }} u
