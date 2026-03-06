with source as (
    select * from {{ ref('dim_covered_item') }}
)
select * from source
