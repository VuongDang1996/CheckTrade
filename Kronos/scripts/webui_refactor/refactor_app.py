import re
import os

with open('d:/Coding/Kronos/webui/app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add make_subplots import if missing
if 'from plotly.subplots import make_subplots' not in content:
    content = content.replace('import plotly.graph_objects as go', 'import plotly.graph_objects as go\nfrom plotly.subplots import make_subplots')

# Refactor create_prediction_chart
chart_logic_start = content.find('def create_prediction_chart(df, pred_df, lookback, pred_len, actual_df=None, historical_start_idx=0):')
chart_logic_end = content.find('def index():', chart_logic_start)

old_chart_func = content[chart_logic_start:chart_logic_end]

new_chart_func = """def create_prediction_chart(df, pred_df, lookback, pred_len, actual_df=None, historical_start_idx=0):
    \"\"\"Create prediction chart with MACD, RSI, and Bollinger Bands\"\"\"
    # Calculate Technical Indicators on the full dataset before slicing
    df_copy = df.copy()
    
    # SMAs and Bollinger Bands
    df_copy['sma20'] = df_copy['close'].rolling(window=20).mean()
    df_copy['sma50'] = df_copy['close'].rolling(window=50).mean()
    df_copy['std20'] = df_copy['close'].rolling(window=20).std()
    df_copy['bb_upper'] = df_copy['sma20'] + (df_copy['std20'] * 2)
    df_copy['bb_lower'] = df_copy['sma20'] - (df_copy['std20'] * 2)
    
    # RSI
    delta = df_copy['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df_copy['rsi'] = 100 - (100 / (1 + rs))
    
    # MACD
    df_copy['ema12'] = df_copy['close'].ewm(span=12, adjust=False).mean()
    df_copy['ema26'] = df_copy['close'].ewm(span=26, adjust=False).mean()
    df_copy['macd'] = df_copy['ema12'] - df_copy['ema26']
    df_copy['signal'] = df_copy['macd'].ewm(span=9, adjust=False).mean()
    df_copy['macd_hist'] = df_copy['macd'] - df_copy['signal']

    # Use specified historical data start position, not always from the beginning of df
    if historical_start_idx + lookback + pred_len <= len(df_copy):
        historical_df = df_copy.iloc[historical_start_idx:historical_start_idx+lookback]
        prediction_range = range(historical_start_idx+lookback, historical_start_idx+lookback+pred_len)
    else:
        available_lookback = min(lookback, len(df_copy) - historical_start_idx)
        available_pred_len = min(pred_len, max(0, len(df_copy) - historical_start_idx - available_lookback))
        historical_df = df_copy.iloc[historical_start_idx:historical_start_idx+available_lookback]
        prediction_range = range(historical_start_idx+available_lookback, historical_start_idx+available_lookback+available_pred_len)
    
    # Create chart with subplots (3 rows: Price, MACD, RSI)
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.03, row_heights=[0.6, 0.2, 0.2])
    
    x_hist = historical_df['timestamps'] if 'timestamps' in historical_df.columns else historical_df.index
    
    # Add historical data (candlestick chart)
    fig.add_trace(go.Candlestick(
        x=x_hist, open=historical_df['open'], high=historical_df['high'], low=historical_df['low'], close=historical_df['close'],
        name='Historical Data', increasing_line_color='#26A69A', decreasing_line_color='#EF5350'
    ), row=1, col=1)
    
    # Add SMA20 & SMA50
    fig.add_trace(go.Scatter(x=x_hist, y=historical_df['sma20'], mode='lines', name='SMA 20', line=dict(color='rgba(0, 100, 255, 0.7)', width=1.5)), row=1, col=1)
    fig.add_trace(go.Scatter(x=x_hist, y=historical_df['sma50'], mode='lines', name='SMA 50', line=dict(color='rgba(150, 0, 255, 0.7)', width=1.5)), row=1, col=1)
    
    # Add Bollinger Bands
    fig.add_trace(go.Scatter(x=x_hist, y=historical_df['bb_upper'], mode='lines', name='BB Upper', line=dict(color='rgba(16, 185, 129, 0.4)', width=1, dash='dash')), row=1, col=1)
    fig.add_trace(go.Scatter(x=x_hist, y=historical_df['bb_lower'], mode='lines', name='BB Lower', line=dict(color='rgba(16, 185, 129, 0.4)', width=1, dash='dash'), fill='tonexty', fillcolor='rgba(16, 185, 129, 0.05)'), row=1, col=1)
    
    # Add MACD
    macd_colors = ['#10B981' if val >= 0 else '#EF4444' for val in historical_df['macd_hist']]
    fig.add_trace(go.Bar(x=x_hist, y=historical_df['macd_hist'], name='MACD Hist', marker_color=macd_colors), row=2, col=1)
    fig.add_trace(go.Scatter(x=x_hist, y=historical_df['macd'], mode='lines', name='MACD', line=dict(color='#3B82F6', width=1.5)), row=2, col=1)
    fig.add_trace(go.Scatter(x=x_hist, y=historical_df['signal'], mode='lines', name='Signal', line=dict(color='#F59E0B', width=1.5)), row=2, col=1)
    
    # Add RSI
    fig.add_trace(go.Scatter(x=x_hist, y=historical_df['rsi'], mode='lines', name='RSI', line=dict(color='#8B5CF6', width=1.5)), row=3, col=1)
    # Add RSI Overbought/Oversold lines
    fig.add_hline(y=70, line_dash="dash", line_color="rgba(239, 68, 68, 0.5)", row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="rgba(16, 185, 129, 0.5)", row=3, col=1)
    
    # Prediction processing
    if pred_df is not None and len(pred_df) > 0:
        if 'timestamps' in df.columns and len(historical_df) > 0:
            last_timestamp = historical_df['timestamps'].iloc[-1]
            time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0] if len(df) > 1 else pd.Timedelta(hours=1)
            pred_timestamps = pd.date_range(start=last_timestamp + time_diff, periods=len(pred_df), freq=time_diff)
        else:
            pred_timestamps = range(len(historical_df), len(historical_df) + len(pred_df))
        
        fig.add_trace(go.Candlestick(
            x=pred_timestamps, open=pred_df['open'], high=pred_df['high'], low=pred_df['low'], close=pred_df['close'],
            name='Prediction Data', increasing_line_color='#66BB6A', decreasing_line_color='#FF7043'
        ), row=1, col=1)
    
    # Actual processing
    if actual_df is not None and len(actual_df) > 0:
        if 'timestamps' in df.columns:
            if 'pred_timestamps' in locals():
                actual_timestamps = pred_timestamps
            else:
                if len(historical_df) > 0:
                    last_timestamp = historical_df['timestamps'].iloc[-1]
                    time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0] if len(df) > 1 else pd.Timedelta(hours=1)
                    actual_timestamps = pd.date_range(start=last_timestamp + time_diff, periods=len(actual_df), freq=time_diff)
                else:
                    actual_timestamps = range(len(historical_df), len(historical_df) + len(actual_df))
        else:
            actual_timestamps = range(len(historical_df), len(historical_df) + len(actual_df))
        
        fig.add_trace(go.Candlestick(
            x=actual_timestamps, open=actual_df['open'], high=actual_df['high'], low=actual_df['low'], close=actual_df['close'],
            name='Actual Data', increasing_line_color='#FF9800', decreasing_line_color='#F44336'
        ), row=1, col=1)
    
    # Update layout
    fig.update_layout(
        title='Kronos Financial Prediction Results',
        template='plotly_dark',
        paper_bgcolor='#151A22',
        plot_bgcolor='#0B0E14',
        height=800,
        showlegend=False,
        margin=dict(l=40, r=40, t=60, b=40)
    )
    fig.update_xaxes(gridcolor='#2B3342')
    fig.update_yaxes(gridcolor='#2B3342')
    
    if 'timestamps' in historical_df.columns:
        all_timestamps = []
        if len(historical_df) > 0: all_timestamps.extend(historical_df['timestamps'])
        if 'pred_timestamps' in locals(): all_timestamps.extend(pred_timestamps)
        if 'actual_timestamps' in locals(): all_timestamps.extend(actual_timestamps)
        
        if all_timestamps:
            all_timestamps = sorted(all_timestamps)
            fig.update_xaxes(range=[all_timestamps[0], all_timestamps[-1]], rangeslider_visible=False, type='date', row=3, col=1)
            fig.update_xaxes(rangeslider_visible=False, row=1, col=1)
            fig.update_xaxes(rangeslider_visible=False, row=2, col=1)
    
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

@app.route('/')
"""

content = content.replace(old_chart_func, new_chart_func)

# Add /api/binance/ticker
ticker_route = """@app.route('/api/binance/ticker')
def binance_ticker():
    config_path = os.path.join(os.path.dirname(__file__), 'binance_config.json')
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
            client = Client(config.get('api_key', ''), config.get('api_secret', ''))
            ticker = client.get_ticker(symbol='BTCUSDT')
            return jsonify({
                'success': True,
                'price': float(ticker['lastPrice']),
                'change_pct': float(ticker['priceChangePercent']),
                'high': float(ticker['highPrice']),
                'low': float(ticker['lowPrice']),
                'volume': float(ticker['volume'])
            })
        else:
            return jsonify({'success': False, 'error': 'Not configured'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

"""

if '/api/binance/ticker' not in content:
    content = content.replace('@app.route(\'/api/binance/config\'', ticker_route + '@app.route(\'/api/binance/config\'')

with open('d:/Coding/Kronos/webui/app.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("app.py updated successfully.")
