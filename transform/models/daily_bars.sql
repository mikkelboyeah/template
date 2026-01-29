with raw as (
    select
        symbol,
        date::timestamp as trading_day,
        open::double as open_price,
        high::double as session_high,
        low::double as session_low,
        close::double as close_price,
        volume::bigint as trade_volume
    from market_data.daily_bars
)

select
    symbol,
    trading_day,
    open_price,
    close_price,
    session_high,
    session_low,
    trade_volume,
    close_price - open_price as day_change,
    case when open_price = 0 then null else (close_price - open_price) / open_price end as day_change_pct
from raw
