with source as (
    select * from {{ ref('dim_employee') }}
)
select * from source
