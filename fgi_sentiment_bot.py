import os
import subprocess
import pandas as pd
from datetime import datetime

# Configuration
BUY_THRESHOLD = 10
SELL_THRESHOLD = 80
DATA_FILE = "datasets/btc_with_fgi_4h.csv"
LOG_FILE = "fgi_sentiment_bot.log"

def log_message(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted_message = f"[{timestamp}] {message}"
    print(formatted_message)
    with open(LOG_FILE, "a") as f:
        f.write(formatted_message + "\n")

def update_data():
    log_message("Updating market data...")
    try:
        subprocess.run(["python", "collect_data-4h-daily.py"], check=True)
        log_message("Data update successful.")
    except Exception as e:
        log_message(f"Error updating data: {e}")
        return False
    return True

def get_latest_signal():
    if not os.path.exists(DATA_FILE):
        log_message("Data file not found!")
        return None
    
    df = pd.read_csv(DATA_FILE)
    # The script saves newest data first
    latest_row = df.iloc[0]
    
    fgi = latest_row['Fear & Greed Index']
    price = latest_row['close']
    timestamp = latest_row['timestamp']
    
    log_message(f"Latest Data: Time={timestamp}, Price=${price:.2f}, FGI={fgi}")
    
    if fgi <= BUY_THRESHOLD:
        return "BUY"
    elif fgi >= SELL_THRESHOLD:
        return "SELL"
    else:
        return "HOLD"

def execute_trade(signal):
    if signal == "BUY":
        log_message(">>> SIGNAL: BUY. Executing Long Position (Simulated)")
        # Add live exchange API calls here (e.g., CCXT)
    elif signal == "SELL":
        log_message(">>> SIGNAL: SELL. Closing Positions (Simulated)")
    else:
        log_message(">>> SIGNAL: HOLD. No action taken.")

def main():
    log_message("--- Starting BTC FGI Sentiment Bot ---")
    if update_data():
        signal = get_latest_signal()
        if signal:
            execute_trade(signal)
    log_message("--- Bot Cycle Completed ---")

if __name__ == "__main__":
    main()
