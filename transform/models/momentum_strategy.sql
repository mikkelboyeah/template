with ordered_prices as (
    select
        symbol,
        trading_day,
        close_price,
        lag(close_price) over (partition by symbol order by trading_day) as prev_close
    from {{ ref('daily_bars') }}
),
returns as (
    select
        symbol,
        trading_day,
        close_price,
        prev_close,
        case
            when prev_close is null or prev_close = 0 then null
            else close_price / prev_close - 1
        end as daily_return
    from ordered_prices
),
features as (
    select
        symbol,
        trading_day,
        close_price,
        daily_return,
        avg(close_price) over (
            partition by symbol
            order by trading_day
            rows between 19 preceding and current row
        ) as ma_20,
        avg(close_price) over (
            partition by symbol
            order by trading_day
            rows between 59 preceding and current row
        ) as ma_60,
        exp(
            sum(
                case
                    when daily_return is null then 0
                    else ln(1 + daily_return)
                end
            ) over (
                partition by symbol
                order by trading_day
                rows between 19 preceding and current row
            )
        ) - 1 as momentum_20
    from returns
),
signals as (
    select
        symbol,
        trading_day,
        close_price,
        daily_return,
        ma_20,
        ma_60,
        momentum_20,
        case
            when momentum_20 > 0 and close_price > ma_20 then 'BUY'
            else 'SELL'
        end as signal,
        lead(daily_return) over (partition by symbol order by trading_day) as next_day_return
    from features
),
weighted as (
    select
        *,
        sum(case when signal = 'BUY' then 1 else 0 end) over (partition by trading_day) as buys_per_day
    from signals
)
select
    symbol,
    trading_day,
    close_price,
    daily_return,
    ma_20,
    ma_60,
    momentum_20,
    signal,
    next_day_return,
    case
        when signal = 'BUY' and buys_per_day > 0 then 1.0 / buys_per_day
        else 0
    end as portfolio_weight
from weighted
where close_price is not null
