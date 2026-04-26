import pandas as pd
import numpy as np

df = pd.read_csv("datasets/btc_with_fgi_4h.csv", parse_dates=["timestamp"])
df = df.sort_values("timestamp")
df['market_returns'] = df['close'].pct_change()
df['fgi_lag'] = df['Fear & Greed Index'].shift(1)

def run_backtest(buy_t, sell_t):
    current_pos = 0
    positions = []
    for fgi in df['fgi_lag']:
        if pd.isna(fgi):
            positions.append(0)
            continue
        if fgi <= buy_t:
            current_pos = 1
        elif fgi >= sell_t:
            current_pos = 0
        positions.append(current_pos)
    
    strat_returns = df['market_returns'] * pd.Series(positions).shift(1)
    total_return = (1 + strat_returns).prod() - 1
    return total_return

best_return = -1
best_params = (0, 0)

print("Optimizing thresholds...")
for buy in range(10, 41, 5):
    for sell in range(60, 91, 5):
        ret = run_backtest(buy, sell)
        if ret > best_return:
            best_return = ret
            best_params = (buy, sell)

print(f"Best Buy Threshold: {best_params[0]}")
print(f"Best Sell Threshold: {best_params[1]}")
print(f"Best Return: {best_return:.2%}")
