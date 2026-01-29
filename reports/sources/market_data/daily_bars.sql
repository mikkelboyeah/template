select
    symbol,
    trading_day,
    close_price
from analytics.daily_bars
order by trading_day, symbol
