select
    cast(id as bigint) as listing_id,
    nullif(trim(name), '') as listing_name,
    nullif(trim(neighbourhood_cleansed), '') as neighbourhood
from {{ source('raw', 'listings') }}
