import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load the dataset
df = pd.read_csv("datasets/btc_with_fgi_4h.csv", parse_dates=["timestamp"])
df = df.sort_values("timestamp")

# Strategy Parameters
BUY_THRESHOLD = 20  # Extreme Fear
SELL_THRESHOLD = 80 # Extreme Greed

def backtest_strategy(df, buy_threshold, sell_threshold):
    df = df.copy()
    df['signal'] = 0
    df['position'] = 0
    
    # 1 if FGI < BUY_THRESHOLD (Buy), -1 if FGI > SELL_THRESHOLD (Sell)
    # We use the FGI from the previous row to avoid look-ahead bias
    df['fgi_lag'] = df['Fear & Greed Index'].shift(1)
    
    current_pos = 0
    positions = []
    
    for index, row in df.iterrows():
        fgi = row['fgi_lag']
        if pd.isna(fgi):
            positions.append(0)
            continue
            
        if fgi <= buy_threshold:
            current_pos = 1 # Long
        elif fgi >= sell_threshold:
            current_pos = 0 # Exit
        
        positions.append(current_pos)
        
    df['position'] = positions
    
    # Calculate Returns
    df['market_returns'] = df['close'].pct_change()
    df['strategy_returns'] = df['market_returns'] * df['position'].shift(1)
    
    # Cumulative Returns
    df['cum_market_returns'] = (1 + df['market_returns']).cumprod()
    df['cum_strategy_returns'] = (1 + df['strategy_returns']).cumprod()
    
    return df

# Run Backtest
results = backtest_strategy(df, BUY_THRESHOLD, SELL_THRESHOLD)

# Metrics
total_market_return = results['cum_market_returns'].iloc[-1] - 1
total_strategy_return = results['cum_strategy_returns'].iloc[-1] - 1
n_days = (results['timestamp'].max() - results['timestamp'].min()).days
annualized_strategy_return = (1 + total_strategy_return)**(365/n_days) - 1

print(f"--- Backtest Results ({results['timestamp'].min().date()} to {results['timestamp'].max().date()}) ---")
print(f"Market Return: {total_market_return:.2%}")
print(f"Strategy Return: {total_strategy_return:.2%}")
print(f"Annualized Strategy Return: {annualized_strategy_return:.2%}")

# Plotting
plt.figure(figsize=(12, 6))
plt.plot(results['timestamp'], results['cum_market_returns'], label='Market (Buy & Hold)', alpha=0.7)
plt.plot(results['timestamp'], results['cum_strategy_returns'], label='FGI Strategy', linewidth=2)
plt.title(f'BTC FGI Strategy Backtest (Buy < {BUY_THRESHOLD}, Sell > {SELL_THRESHOLD})')
plt.xlabel('Date')
plt.ylabel('Cumulative Return')
plt.legend()
plt.grid(True)
plt.savefig('strategy_performance.png')
print("Performance plot saved as 'strategy_performance.png'")
