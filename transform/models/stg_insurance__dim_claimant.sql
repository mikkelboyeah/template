with source as (
    select * from {{ ref('dim_claimant') }}
)
select * from source
