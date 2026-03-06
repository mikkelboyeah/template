with staging as (
    select * from {{ ref('stg_insurance__claim_accumulating_snapshot') }}
),

lag_checks as (
    select
        claim_id,
        claim_open_date,
        claim_loss_date,
        claim_loss_to_open_lag,
        claim_open_date - claim_loss_date as expected_loss_to_open_lag,
        
        claim_estimate_date,
        claim_open_to_estimate_lag,
        case 
            when claim_estimate_date = '9999-12-31' then 0 
            else claim_estimate_date - claim_open_date 
        end as expected_open_to_estimate_lag,

        claim_1st_payment_date,
        claim_open_to_1st_payment_lag,
        case 
            when claim_1st_payment_date = '9999-12-31' then 0 
            else claim_1st_payment_date - claim_open_date 
        end as expected_open_to_1st_payment_lag,

        claim_subrogation_date,
        claim_open_to_subrogation_lag,
        case 
            when claim_subrogation_date = '9999-12-31' then 0 
            else claim_subrogation_date - claim_open_date 
        end as expected_open_to_subrogation_lag,

        claim_close_date,
        claim_open_to_closed_lag,
        case 
            when claim_close_date = '9999-12-31' then 0 
            else claim_close_date - claim_open_date 
        end as expected_open_to_closed_lag

    from staging
)

select *
from lag_checks
where 
    claim_loss_to_open_lag != expected_loss_to_open_lag
    or claim_open_to_estimate_lag != expected_open_to_estimate_lag
    or claim_open_to_1st_payment_lag != expected_open_to_1st_payment_lag
    or claim_open_to_subrogation_lag != expected_open_to_subrogation_lag
    or claim_open_to_closed_lag != expected_open_to_closed_lag
