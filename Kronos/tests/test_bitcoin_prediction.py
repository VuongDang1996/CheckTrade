import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from model import Kronos, KronosTokenizer, KronosPredictor

def plot_prediction(historical_df, pred_df):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # Plot historical data
    ax1.plot(historical_df.index, historical_df['close'], label='Historical Data (Last 400 hrs)', color='blue', linewidth=1.5)
    # Plot prediction
    ax1.plot(pred_df.index, pred_df['close'], label='Future Prediction (Next 120 hrs)', color='red', linewidth=1.5)
    
    ax1.set_ylabel('BTC Close Price', fontsize=14)
    ax1.set_title('Kronos Bitcoin (BTC-USD) Future Prediction (From Today)', fontsize=16)
    ax1.legend(loc='upper left', fontsize=12)
    ax1.grid(True)

    ax2.plot(historical_df.index, historical_df['volume'], label='Historical Volume', color='blue', linewidth=1.5)
    ax2.plot(pred_df.index, pred_df['volume'], label='Predicted Volume', color='red', linewidth=1.5)
    
    ax2.set_ylabel('Volume', fontsize=14)
    ax2.legend(loc='upper left', fontsize=12)
    ax2.grid(True)

    # Format the x-axis to clearly show the dates and times
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
    fig.autofmt_xdate()

    plt.tight_layout()
    plt.savefig('bitcoin_prediction_plot.png')
    print("Plot saved to bitcoin_prediction_plot.png")

# 1. Load Model and Tokenizer
print("Loading model and tokenizer...")
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")

# 2. Instantiate Predictor
predictor = KronosPredictor(model, tokenizer, max_context=512)

# 3. Prepare Data
print("Loading Bitcoin data...")
df = pd.read_csv("data/bitcoin_data.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

lookback = 400
pred_len = 120

if len(df) < lookback:
    raise ValueError(f"Need at least {lookback} rows of data.")

# Take the LAST 400 rows of data so the prediction starts from TODAY
historical_data = df.iloc[-lookback:].copy()
x_df = historical_data[['open', 'high', 'low', 'close', 'volume']].reset_index(drop=True)
x_timestamp = historical_data['timestamps'].reset_index(drop=True)

# Generate future timestamps for the prediction length
last_timestamp = x_timestamp.iloc[-1]
time_diff = x_timestamp.iloc[-1] - x_timestamp.iloc[-2]
y_timestamp = pd.Series(pd.date_range(start=last_timestamp + time_diff, periods=pred_len, freq=time_diff))

# 4. Make Prediction
print("Making future prediction for Bitcoin...")
pred_df = predictor.predict(
    df=x_df,
    x_timestamp=x_timestamp,
    y_timestamp=y_timestamp,
    pred_len=pred_len,
    T=1.0,
    top_p=0.9,
    sample_count=1,
    verbose=True
)

# Prepare DataFrames with timestamps as index for plotting
historical_data.set_index('timestamps', inplace=True)
pred_df.index = y_timestamp

# 5. Visualize Results
print("Forecasted Bitcoin Data Head:")
print(pred_df.head())

# Visualize the historical data vs the completely new future prediction
plot_prediction(historical_data, pred_df)
print("Bitcoin Future Prediction test completed successfully!")
