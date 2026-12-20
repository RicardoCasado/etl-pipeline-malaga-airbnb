select
    cast(nullif(trim(listing_id), '') as bigint) as listing_id,
    cast(nullif(trim(date), '') as date) as calendar_date,
    cast(nullif(trim(available), '') as boolean) as is_available,
    cast(nullif(trim(minimum_nights), '') as integer) as minimum_nights,
    cast(nullif(trim(maximum_nights), '') as integer) as maximum_nights
from {{ source('raw', 'calendar') }}