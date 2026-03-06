with source as (
    select * from {{ ref('dim_policyholder') }}
)
select * from source
