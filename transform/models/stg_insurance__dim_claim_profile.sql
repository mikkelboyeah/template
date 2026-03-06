with source as (
    select * from {{ ref('dim_claim_profile') }}
)
select * from source
