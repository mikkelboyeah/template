with strategy as (
    select *
    from {{ ref('momentum_strategy') }}
),
portfolio as (
    select
        trading_day,
        coalesce(sum(portfolio_weight * coalesce(next_day_return, 0)), 0) as portfolio_return,
        sum(case when signal = 'BUY' then 1 else 0 end) as symbols_bought
    from strategy
    group by trading_day
),
nav as (
    select
        trading_day,
        portfolio_return,
        symbols_bought,
        sum(portfolio_return) over (
            order by trading_day
            rows between unbounded preceding and current row
        ) as cumulative_simple_return,
        exp(
            sum(
                case
                    when portfolio_return is null then 0
                    else ln(1 + portfolio_return)
                end
            ) over (
                order by trading_day
                rows between unbounded preceding and current row
            )
        ) as nav
    from portfolio
)
select
    trading_day,
    portfolio_return,
    symbols_bought,
    cumulative_simple_return,
    nav,
    nav - 1 as cumulative_total_return
from nav
