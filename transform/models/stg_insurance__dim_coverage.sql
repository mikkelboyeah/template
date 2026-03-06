with source as (
    select * from {{ ref('dim_coverage') }}
)
select * from source
