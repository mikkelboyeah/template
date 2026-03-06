with source as (
    select * from {{ ref('dim_claim_status') }}
)
select * from source
