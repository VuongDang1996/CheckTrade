import yfinance as yf
import pandas as pd
import os

print("Downloading Bitcoin data (BTC-USD)...")
# Fetch BTC-USD data for the last 60 days with 1-hour intervals
# This will provide around 1440 data points, which is plenty for the model's 520 point requirement
btc = yf.download(tickers='BTC-USD', period='60d', interval='1h')

# Clean up column names (yfinance returns multi-index columns in newer versions)
if isinstance(btc.columns, pd.MultiIndex):
    btc.columns = [col[0].lower() for col in btc.columns]
else:
    btc.columns = [col.lower() for col in btc.columns]

# Reset index to turn the Datetime index into a regular column
btc.reset_index(inplace=True)

# Rename the datetime column to 'timestamps' as required by Kronos
if 'Datetime' in btc.columns:
    btc.rename(columns={'Datetime': 'timestamps'}, inplace=True)
elif 'Date' in btc.columns:
    btc.rename(columns={'Date': 'timestamps'}, inplace=True)
elif 'datetime' in btc.columns:
    btc.rename(columns={'datetime': 'timestamps'}, inplace=True)

# Ensure all required columns exist
required_cols = ['timestamps', 'open', 'high', 'low', 'close', 'volume']
try:
    btc = btc[required_cols]
except KeyError as e:
    print(f"Error: Missing expected columns from Yahoo Finance. Columns found: {btc.columns}")
    exit(1)

# Drop any rows with missing values
btc.dropna(inplace=True)

# Save to the data directory where the Web UI expects it
output_dir = 'data'
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, 'bitcoin_data.csv')

btc.to_csv(output_path, index=False)
print(f"Successfully saved {len(btc)} rows of Bitcoin data to {output_path}!")
print("You can now refresh the Web UI and select 'bitcoin_data.csv' to predict.")
