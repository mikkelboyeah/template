with source as (
    select * from {{ ref('dim_claim') }}
)
select * from source
