select
    trading_day,
    portfolio_return,
    symbols_bought,
    nav,
    cumulative_total_return
from analytics.momentum_portfolio
order by trading_day
