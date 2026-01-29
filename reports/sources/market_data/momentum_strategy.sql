select
    symbol,
    trading_day,
    close_price,
    daily_return,
    ma_20,
    ma_60,
    momentum_20,
    signal,
    portfolio_weight
from analytics.momentum_strategy
order by trading_day, symbol
