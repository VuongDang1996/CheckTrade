import os
import re
import sqlite3
import pandas as pd
import numpy as np
import yfinance as yf
import json
from binance.client import Client
from binance.exceptions import BinanceAPIException
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.utils
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sys
import warnings
import datetime
warnings.filterwarnings('ignore')

# Add project root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from model import Kronos, KronosTokenizer, KronosPredictor
    MODEL_AVAILABLE = True
except ImportError:
    MODEL_AVAILABLE = False
    print("Warning: Kronos model cannot be imported, will use simulated data for demonstration")

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
HISTORY_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prediction_history.db')

# Global variables to store models
tokenizer = None
model = None
predictor = None

# Available model configurations
AVAILABLE_MODELS = {
    'kronos-mini': {
        'name': 'Kronos-mini',
        'model_id': 'NeoQuasar/Kronos-mini',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-2k',
        'context_length': 2048,
        'params': '4.1M',
        'description': 'Lightweight model, suitable for fast prediction'
    },
    'kronos-small': {
        'name': 'Kronos-small',
        'model_id': 'NeoQuasar/Kronos-small',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-base',
        'context_length': 512,
        'params': '24.7M',
        'description': 'Small model, balanced performance and speed'
    },
    'kronos-base': {
        'name': 'Kronos-base',
        'model_id': 'NeoQuasar/Kronos-base',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-base',
        'context_length': 512,
        'params': '102.3M',
        'description': 'Base model, provides better prediction quality'
    }
}

def load_data_files():
    """Scan data directory and return available data files"""
    data_files = []
    
    if os.path.exists(DATA_DIR):
        for file in os.listdir(DATA_DIR):
            if file.endswith(('.csv', '.feather')):
                file_path = os.path.join(DATA_DIR, file)
                file_size = os.path.getsize(file_path)
                data_files.append({
                    'name': file,
                    'path': file_path,
                    'size': f"{file_size / 1024:.1f} KB" if file_size < 1024*1024 else f"{file_size / (1024*1024):.1f} MB"
                })
    
    return data_files


def resolve_data_file_path(file_path):
    """Validate and resolve requested file path within the project data directory."""
    if not isinstance(file_path, str) or not file_path.strip():
        return None, 'File path cannot be empty'

    raw_path = file_path.strip()
    candidate = raw_path if os.path.isabs(raw_path) else os.path.join(DATA_DIR, raw_path)
    abs_path = os.path.abspath(candidate)
    data_root = os.path.abspath(DATA_DIR)

    if os.path.commonpath([abs_path, data_root]) != data_root:
        return None, 'Invalid file path: outside data directory'

    if not abs_path.endswith(('.csv', '.feather')):
        return None, 'Unsupported file format'

    if not os.path.exists(abs_path):
        return None, 'File does not exist'

    return abs_path, None

def load_data_file(file_path):
    """Load data file"""
    try:
        safe_path, path_error = resolve_data_file_path(file_path)
        if path_error:
            return None, path_error

        if safe_path.endswith('.csv'):
            df = pd.read_csv(safe_path)
        elif safe_path.endswith('.feather'):
            df = pd.read_feather(safe_path)
        else:
            return None, "Unsupported file format"
        
        # Check required columns
        required_cols = ['open', 'high', 'low', 'close']
        if not all(col in df.columns for col in required_cols):
            return None, f"Missing required columns: {required_cols}"
        
        # Process timestamp column
        if 'timestamps' in df.columns:
            df['timestamps'] = pd.to_datetime(df['timestamps'])
        elif 'timestamp' in df.columns:
            df['timestamps'] = pd.to_datetime(df['timestamp'])
        elif 'date' in df.columns:
            # If column name is 'date', rename it to 'timestamps'
            df['timestamps'] = pd.to_datetime(df['date'])
        else:
            # If no timestamp column exists, create one
            df['timestamps'] = pd.date_range(start='2024-01-01', periods=len(df), freq='1H')
        
        # Ensure numeric columns are numeric type
        for col in ['open', 'high', 'low', 'close']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Process volume column (optional)
        if 'volume' in df.columns:
            df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
        
        # Process amount column (optional, but not used for prediction)
        if 'amount' in df.columns:
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        
        # Remove rows containing NaN values
        df = df.dropna()
        
        return df, None
        
    except Exception as e:
        return None, f"Failed to load file: {str(e)}"

def save_prediction_results(file_path, prediction_type, prediction_results, actual_data, input_data, prediction_params):
    """Save prediction results to file"""
    try:
        # Create prediction results directory
        results_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prediction_results')
        os.makedirs(results_dir, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'prediction_{timestamp}.json'
        filepath = os.path.join(results_dir, filename)
        
        # Prepare data for saving
        save_data = {
            'timestamp': datetime.datetime.now().isoformat(),
            'file_path': file_path,
            'prediction_type': prediction_type,
            'prediction_params': prediction_params,
            'input_data_summary': {
                'rows': len(input_data),
                'columns': list(input_data.columns),
                'price_range': {
                    'open': {'min': float(input_data['open'].min()), 'max': float(input_data['open'].max())},
                    'high': {'min': float(input_data['high'].min()), 'max': float(input_data['high'].max())},
                    'low': {'min': float(input_data['low'].min()), 'max': float(input_data['low'].max())},
                    'close': {'min': float(input_data['close'].min()), 'max': float(input_data['close'].max())}
                },
                'last_values': {
                    'open': float(input_data['open'].iloc[-1]),
                    'high': float(input_data['high'].iloc[-1]),
                    'low': float(input_data['low'].iloc[-1]),
                    'close': float(input_data['close'].iloc[-1])
                }
            },
            'prediction_results': prediction_results,
            'actual_data': actual_data,
            'analysis': {}
        }
        
        # If actual data exists, perform comparison analysis
        if actual_data and len(actual_data) > 0:
            # Calculate continuity analysis
            if len(prediction_results) > 0 and len(actual_data) > 0:
                last_pred = prediction_results[0]  # First prediction point
            first_actual = actual_data[0]      # First actual point
                
            save_data['analysis']['continuity'] = {
                    'last_prediction': {
                        'open': last_pred['open'],
                        'high': last_pred['high'],
                        'low': last_pred['low'],
                        'close': last_pred['close']
                    },
                    'first_actual': {
                        'open': first_actual['open'],
                        'high': first_actual['high'],
                        'low': first_actual['low'],
                        'close': first_actual['close']
                    },
                    'gaps': {
                        'open_gap': abs(last_pred['open'] - first_actual['open']),
                        'high_gap': abs(last_pred['high'] - first_actual['high']),
                        'low_gap': abs(last_pred['low'] - first_actual['low']),
                        'close_gap': abs(last_pred['close'] - first_actual['close'])
                    },
                    'gap_percentages': {
                        'open_gap_pct': (abs(last_pred['open'] - first_actual['open']) / first_actual['open']) * 100,
                        'high_gap_pct': (abs(last_pred['high'] - first_actual['high']) / first_actual['high']) * 100,
                        'low_gap_pct': (abs(last_pred['low'] - first_actual['low']) / first_actual['low']) * 100,
                        'close_gap_pct': (abs(last_pred['close'] - first_actual['close']) / first_actual['close']) * 100
                    }
                }
        
        # Save to file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2, ensure_ascii=False)

        # Also persist into local SQLite database for fast history queries.
        upsert_history_record(filename, save_data)
        
        print(f"Prediction results saved to: {filepath}")
        return filepath
        
    except Exception as e:
        print(f"Failed to save prediction results: {e}")
        return None


def get_prediction_results_dir():
    """Return the prediction results directory path."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prediction_results')


def init_history_db():
    """Initialize local SQLite database for prediction history."""
    conn = sqlite3.connect(HISTORY_DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_history (
                filename TEXT PRIMARY KEY,
                timestamp TEXT,
                file_path TEXT,
                symbol TEXT,
                prediction_type TEXT,
                lookback INTEGER,
                pred_len INTEGER,
                direction TEXT,
                predicted_change_pct REAL,
                actual_change_pct REAL,
                direction_match INTEGER,
                mae REAL,
                has_actual INTEGER NOT NULL DEFAULT 0,
                record_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_hist_timestamp ON prediction_history(timestamp)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_hist_symbol ON prediction_history(symbol)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_hist_match ON prediction_history(direction_match)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_hist_actual ON prediction_history(has_actual)")
        conn.commit()
    finally:
        conn.close()


def get_history_db_connection():
    """Get SQLite connection with row mapping."""
    init_history_db()
    conn = sqlite3.connect(HISTORY_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def build_history_row(filename, record):
    """Build a DB row payload from a prediction record."""
    metrics = compute_history_metrics(record)
    prediction_params = record.get('prediction_params') or {}
    file_path = record.get('file_path') or ''
    symbol = os.path.basename(file_path) if file_path else 'unknown'
    pred_change = metrics.get('predicted_change_pct')

    if pred_change is None:
        direction = 'unknown'
    elif pred_change >= 0:
        direction = 'up'
    else:
        direction = 'down'

    direction_match = metrics.get('direction_match')
    direction_match_int = None if direction_match is None else (1 if direction_match else 0)

    return {
        'filename': filename,
        'timestamp': record.get('timestamp'),
        'file_path': file_path,
        'symbol': symbol,
        'prediction_type': record.get('prediction_type'),
        'lookback': prediction_params.get('lookback'),
        'pred_len': prediction_params.get('pred_len'),
        'direction': direction,
        'predicted_change_pct': metrics.get('predicted_change_pct'),
        'actual_change_pct': metrics.get('actual_change_pct'),
        'direction_match': direction_match_int,
        'mae': metrics.get('mae'),
        'has_actual': 1 if metrics.get('has_actual') else 0,
        'record_json': json.dumps(record, ensure_ascii=False),
        'updated_at': datetime.datetime.now().isoformat()
    }


def upsert_history_record(filename, record):
    """Insert or update a prediction record in the local SQLite history DB."""
    try:
        row = build_history_row(filename, record)
        conn = get_history_db_connection()
        try:
            conn.execute(
                """
                INSERT INTO prediction_history (
                    filename, timestamp, file_path, symbol, prediction_type,
                    lookback, pred_len, direction, predicted_change_pct,
                    actual_change_pct, direction_match, mae, has_actual,
                    record_json, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(filename) DO UPDATE SET
                    timestamp=excluded.timestamp,
                    file_path=excluded.file_path,
                    symbol=excluded.symbol,
                    prediction_type=excluded.prediction_type,
                    lookback=excluded.lookback,
                    pred_len=excluded.pred_len,
                    direction=excluded.direction,
                    predicted_change_pct=excluded.predicted_change_pct,
                    actual_change_pct=excluded.actual_change_pct,
                    direction_match=excluded.direction_match,
                    mae=excluded.mae,
                    has_actual=excluded.has_actual,
                    record_json=excluded.record_json,
                    updated_at=excluded.updated_at
                """,
                (
                    row['filename'], row['timestamp'], row['file_path'], row['symbol'], row['prediction_type'],
                    row['lookback'], row['pred_len'], row['direction'], row['predicted_change_pct'],
                    row['actual_change_pct'], row['direction_match'], row['mae'], row['has_actual'],
                    row['record_json'], row['updated_at']
                )
            )
            conn.commit()
        finally:
            conn.close()
    except Exception as e:
        print(f"Failed to upsert history record {filename}: {e}")


def sync_history_db_from_files():
    """Backfill SQLite history DB from JSON files if entries are missing."""
    results_dir = get_prediction_results_dir()
    if not os.path.exists(results_dir):
        return

    files = [
        f for f in os.listdir(results_dir)
        if f.endswith('.json') and f.startswith('prediction_')
    ]
    if not files:
        return

    conn = get_history_db_connection()
    try:
        existing = {row['filename'] for row in conn.execute("SELECT filename FROM prediction_history").fetchall()}
    finally:
        conn.close()

    for filename in files:
        if filename in existing:
            continue
        filepath = os.path.join(results_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                record = json.load(f)
            upsert_history_record(filename, record)
        except Exception as file_error:
            print(f"Skipping invalid prediction record {filename}: {file_error}")


def compute_history_metrics(record):
    """Compute summary metrics from a saved prediction record."""
    prediction_results = record.get('prediction_results') or []
    actual_data = record.get('actual_data') or []

    predicted_change_pct = None
    actual_change_pct = None
    direction_match = None
    mae = None

    if len(prediction_results) >= 2:
        first_pred = float(prediction_results[0].get('close', 0) or 0)
        last_pred = float(prediction_results[-1].get('close', 0) or 0)
        if first_pred != 0:
            predicted_change_pct = ((last_pred - first_pred) / first_pred) * 100

    if len(actual_data) >= 2:
        first_actual = float(actual_data[0].get('close', 0) or 0)
        last_actual = float(actual_data[-1].get('close', 0) or 0)
        if first_actual != 0:
            actual_change_pct = ((last_actual - first_actual) / first_actual) * 100

    if predicted_change_pct is not None and actual_change_pct is not None:
        direction_match = (predicted_change_pct >= 0) == (actual_change_pct >= 0)

    min_len = min(len(prediction_results), len(actual_data))
    if min_len > 0:
        err_sum = 0.0
        for i in range(min_len):
            pred_close = float(prediction_results[i].get('close', 0) or 0)
            act_close = float(actual_data[i].get('close', 0) or 0)
            err_sum += abs(pred_close - act_close)
        mae = err_sum / min_len

    return {
        'predicted_change_pct': round(predicted_change_pct, 4) if predicted_change_pct is not None else None,
        'actual_change_pct': round(actual_change_pct, 4) if actual_change_pct is not None else None,
        'direction_match': direction_match,
        'mae': round(mae, 6) if mae is not None else None,
        'has_actual': len(actual_data) > 0,
        'prediction_count': len(prediction_results),
        'actual_count': len(actual_data)
    }

def create_prediction_chart(df, pred_df, lookback, pred_len, actual_df=None, historical_start_idx=0):
    """Create prediction chart with MACD, RSI, and Bollinger Bands"""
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
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/guide')
def guide_page():
    """Dedicated user guide page"""
    return render_template('guide.html')

@app.route('/api/data-files')
def get_data_files():
    """Get available data file list"""
    data_files = load_data_files()
    return jsonify(data_files)

@app.route('/api/load-data', methods=['POST'])
def load_data():
    """Load data file"""
    try:
        data = request.get_json()
        file_path = data.get('file_path')
        
        if not file_path:
            return jsonify({'error': 'File path cannot be empty'}), 400
        
        df, error = load_data_file(file_path)
        if error:
            return jsonify({'error': error}), 400
        
        # Detect data time frequency
        def detect_timeframe(df):
            if len(df) < 2:
                return "Unknown"
            
            time_diffs = []
            for i in range(1, min(10, len(df))):  # Check first 10 time differences
                diff = df['timestamps'].iloc[i] - df['timestamps'].iloc[i-1]
                time_diffs.append(diff)
            
            if not time_diffs:
                return "Unknown"
            
            # Calculate average time difference
            avg_diff = sum(time_diffs, pd.Timedelta(0)) / len(time_diffs)
            
            # Convert to readable format
            if avg_diff < pd.Timedelta(minutes=1):
                return f"{avg_diff.total_seconds():.0f} seconds"
            elif avg_diff < pd.Timedelta(hours=1):
                return f"{avg_diff.total_seconds() / 60:.0f} minutes"
            elif avg_diff < pd.Timedelta(days=1):
                return f"{avg_diff.total_seconds() / 3600:.0f} hours"
            else:
                return f"{avg_diff.days} days"
        
        # Return data information
        data_info = {
            'rows': len(df),
            'columns': list(df.columns),
            'start_date': df['timestamps'].min().isoformat() if 'timestamps' in df.columns else 'N/A',
            'end_date': df['timestamps'].max().isoformat() if 'timestamps' in df.columns else 'N/A',
            'price_range': {
                'min': float(df[['open', 'high', 'low', 'close']].min().min()),
                'max': float(df[['open', 'high', 'low', 'close']].max().max())
            },
            'prediction_columns': ['open', 'high', 'low', 'close'] + (['volume'] if 'volume' in df.columns else []),
            'timeframe': detect_timeframe(df)
        }
        
        return jsonify({
            'success': True,
            'data_info': data_info,
            'message': f'Successfully loaded data, total {len(df)} rows'
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to load data: {str(e)}'}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Perform prediction"""
    try:
        data = request.get_json()
        file_path = data.get('file_path')
        lookback = int(data.get('lookback', 400))
        pred_len = int(data.get('pred_len', 120))
        
        # Get prediction quality parameters
        temperature = float(data.get('temperature', 1.0))
        top_p = float(data.get('top_p', 0.9))
        sample_count = int(data.get('sample_count', 1))
        
        if not file_path:
            return jsonify({'error': 'File path cannot be empty'}), 400
        
        # Load data
        df, error = load_data_file(file_path)
        if error:
            return jsonify({'error': error}), 400
        
        if len(df) < lookback:
            return jsonify({'error': f'Insufficient data length, need at least {lookback} rows'}), 400
        
        # Perform prediction
        if MODEL_AVAILABLE and predictor is not None:
            try:
                # Use real Kronos model
                # Only use necessary columns: OHLCV, excluding amount
                required_cols = ['open', 'high', 'low', 'close']
                if 'volume' in df.columns:
                    required_cols.append('volume')
                
                # Process prediction mode
                prediction_mode = data.get('prediction_mode', 'historical')
                start_date = data.get('start_date')
                actual_data = []
                actual_df = None

                if prediction_mode == 'future':
                    # True Future Forecast: lock to the end of the dataset
                    historical_start_idx = len(df) - lookback
                    x_df = df.iloc[-lookback:][required_cols].reset_index(drop=True)
                    x_timestamp = df.iloc[-lookback:]['timestamps'].reset_index(drop=True)
                    
                    # Generate future timestamps
                    last_timestamp = x_timestamp.iloc[-1]
                    time_diff = x_timestamp.iloc[-1] - x_timestamp.iloc[-2] if len(x_timestamp) > 1 else pd.Timedelta(hours=1)
                    y_timestamp = pd.Series(pd.date_range(start=last_timestamp + time_diff, periods=pred_len, freq=time_diff), name='timestamps')
                    
                    prediction_type = "Kronos model true future forecast (from today)"
                    future_timestamps = y_timestamp

                else:
                    # Historical Comparison mode
                    if start_date:
                        start_dt = pd.to_datetime(start_date)
                        if getattr(df['timestamps'].dt, 'tz', None) is not None and start_dt.tzinfo is None:
                            start_dt = start_dt.tz_localize('UTC')
                        elif getattr(df['timestamps'].dt, 'tz', None) is None and start_dt.tzinfo is not None:
                            start_dt = start_dt.tz_localize(None)
                        mask = df['timestamps'] >= start_dt
                        time_range_df = df[mask]
                        historical_start_idx = df[mask].index[0] if len(df[mask]) > 0 else 0
                        
                        if len(time_range_df) < lookback + pred_len:
                            return jsonify({'error': f'Insufficient data from start time {start_dt.strftime("%Y-%m-%d %H:%M")}, need at least {lookback + pred_len} data points, currently only {len(time_range_df)} available'}), 400
                        
                        x_df = time_range_df.iloc[:lookback][required_cols]
                        x_timestamp = time_range_df.iloc[:lookback]['timestamps']
                        y_timestamp = time_range_df.iloc[lookback:lookback+pred_len]['timestamps']
                        
                        start_timestamp = time_range_df['timestamps'].iloc[0]
                        end_timestamp = time_range_df['timestamps'].iloc[lookback+pred_len-1]
                        time_span = end_timestamp - start_timestamp
                        prediction_type = f"Kronos model prediction (within selected window)"
                        
                        actual_df = time_range_df.iloc[lookback:lookback+pred_len]
                    else:
                        historical_start_idx = 0
                        x_df = df.iloc[:lookback][required_cols]
                        x_timestamp = df.iloc[:lookback]['timestamps']
                        y_timestamp = df.iloc[lookback:lookback+pred_len]['timestamps']
                        prediction_type = "Kronos model prediction (latest data)"
                        actual_df = df.iloc[lookback:lookback+pred_len] if len(df) >= lookback + pred_len else None
                    
                    future_timestamps = y_timestamp

                # Ensure timestamps are Series format, not DatetimeIndex, to avoid .dt attribute error in Kronos model
                if isinstance(x_timestamp, pd.DatetimeIndex):
                    x_timestamp = pd.Series(x_timestamp, name='timestamps')
                if isinstance(y_timestamp, pd.DatetimeIndex):
                    y_timestamp = pd.Series(y_timestamp, name='timestamps')
                
                pred_df = predictor.predict(
                    df=x_df,
                    x_timestamp=x_timestamp,
                    y_timestamp=y_timestamp,
                    pred_len=pred_len,
                    T=temperature,
                    top_p=top_p,
                    sample_count=sample_count
                )
                
            except Exception as e:
                import traceback
                traceback.print_exc()
                return jsonify({'error': f'Kronos model prediction failed: {str(e)}'}), 500
        else:
            return jsonify({'error': 'Kronos model not loaded, please load model first'}), 400
        
        # Prepare actual data for comparison (if exists)
        if actual_df is not None:
            for i, (_, row) in enumerate(actual_df.iterrows()):
                actual_data.append({
                    'timestamp': row['timestamps'].isoformat() if hasattr(row['timestamps'], 'isoformat') else str(row['timestamps']),
                    'open': float(row['open']),
                    'high': float(row['high']),
                    'low': float(row['low']),
                    'close': float(row['close']),
                    'volume': float(row['volume']) if 'volume' in row else 0,
                    'amount': float(row['amount']) if 'amount' in row else 0
                })
        
        chart_json = create_prediction_chart(df, pred_df, lookback, pred_len, actual_df, historical_start_idx)
        
        prediction_results = []
        for i, (_, row) in enumerate(pred_df.iterrows()):
            if i < len(future_timestamps):
                ts_val = future_timestamps.iloc[i] if hasattr(future_timestamps, 'iloc') else future_timestamps[i]
                ts_str = ts_val.isoformat() if hasattr(ts_val, 'isoformat') else str(ts_val)
            else:
                ts_str = f"T{i}"
                
            prediction_results.append({
                'timestamp': ts_str,
                'open': float(row['open']),
                'high': float(row['high']),
                'low': float(row['low']),
                'close': float(row['close']),
                'volume': float(row['volume']) if 'volume' in row else 0,
                'amount': float(row['amount']) if 'amount' in row else 0
            })
        
        # Save prediction results to file
        try:
            save_prediction_results(
                file_path=file_path,
                prediction_type=prediction_type,
                prediction_results=prediction_results,
                actual_data=actual_data,
                input_data=x_df,
                prediction_params={
                    'lookback': lookback,
                    'pred_len': pred_len,
                    'temperature': temperature,
                    'top_p': top_p,
                    'sample_count': sample_count,
                    'start_date': start_date if start_date else 'latest'
                }
            )
        except Exception as e:
            print(f"Failed to save prediction results: {e}")
        
        return jsonify({
            'success': True,
            'prediction_type': prediction_type,
            'chart': chart_json,
            'prediction_results': prediction_results,
            'actual_data': actual_data,
            'has_comparison': len(actual_data) > 0,
            'message': f'Prediction completed, generated {pred_len} prediction points' + (f', including {len(actual_data)} actual data points for comparison' if len(actual_data) > 0 else '')
        })
        
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500

@app.route('/api/load-model', methods=['POST'])
def load_model():
    """Load Kronos model"""
    global tokenizer, model, predictor
    
    try:
        if not MODEL_AVAILABLE:
            return jsonify({'error': 'Kronos model library not available'}), 400
        
        data = request.get_json()
        model_key = data.get('model_key', 'kronos-small')
        device = data.get('device', 'cpu')
        
        if model_key not in AVAILABLE_MODELS:
            return jsonify({'error': f'Unsupported model: {model_key}'}), 400
        
        model_config = AVAILABLE_MODELS[model_key]
        
        # Load tokenizer and model
        tokenizer = KronosTokenizer.from_pretrained(model_config['tokenizer_id'])
        model = Kronos.from_pretrained(model_config['model_id'])
        
        # Create predictor
        predictor = KronosPredictor(model, tokenizer, device=device, max_context=model_config['context_length'])
        
        return jsonify({
            'success': True,
            'message': f'Model loaded successfully: {model_config["name"]} ({model_config["params"]}) on {device}',
            'model_info': {
                'name': model_config['name'],
                'params': model_config['params'],
                'context_length': model_config['context_length'],
                'description': model_config['description']
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'Model loading failed: {str(e)}'}), 500

@app.route('/api/fetch-data', methods=['POST'])
def fetch_data():
    """Fetch online market data via yfinance"""
    try:
        data = request.get_json()
        ticker = data.get('ticker', 'BTC-USD').upper()
        interval = data.get('interval', '1h')
        days = int(data.get('days', 60))
        days = max(1, min(3650, days))
        min_required_rows = 520
        
        # Use explicit day range from UI to support short data pulls (e.g., 20 days).
        period = f'{days}d'
        
        print(f"Fetching {ticker} data with {interval} interval for {days} days...")
        df = yf.download(tickers=ticker, period=period, interval=interval, progress=False)
        
        if len(df) == 0:
            return jsonify({'error': f'No data found for ticker {ticker}'}), 400
            
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [col[0].lower() for col in df.columns]
        else:
            df.columns = [col.lower() for col in df.columns]
            
        df.reset_index(inplace=True)
        
        if 'Datetime' in df.columns:
            df.rename(columns={'Datetime': 'timestamps'}, inplace=True)
        elif 'Date' in df.columns:
            df.rename(columns={'Date': 'timestamps'}, inplace=True)
        elif 'datetime' in df.columns:
            df.rename(columns={'datetime': 'timestamps'}, inplace=True)
            
        required_cols = ['timestamps', 'open', 'high', 'low', 'close', 'volume']
        try:
            df = df[required_cols]
        except KeyError as e:
            return jsonify({'error': f'Missing expected columns from Yahoo Finance. Columns found: {list(df.columns)}'}), 400
            
        df.dropna(inplace=True)
        insufficient_rows = len(df) < min_required_rows
            
        output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
        os.makedirs(output_dir, exist_ok=True)
        
        # Sanitize filename
        safe_ticker = "".join([c for c in ticker if c.isalpha() or c.isdigit() or c=='-']).rstrip()
        output_path = os.path.join(output_dir, f'{safe_ticker}.csv')
        
        df.to_csv(output_path, index=False)

        message = f'Successfully fetched {len(df)} rows for {ticker} ({days} days, {interval}).'
        warning = None
        if insufficient_rows:
            warning = f'Fetched data is below the default 520-row requirement for 400+120 prediction window. Consider more days, a smaller interval, or reducing lookback/prediction length.'
            message += f' Warning: {warning}'
        
        return jsonify({
            'success': True,
            'message': message,
            'warning': warning,
            'rows': len(df),
            'required_rows': min_required_rows,
            'days': days,
            'interval': interval,
            'file_name': f'{safe_ticker}.csv'
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to fetch data: {str(e)}'}), 500

@app.route('/api/available-models')
def get_available_models():
    """Get available model list"""
    return jsonify({
        'models': AVAILABLE_MODELS,
        'model_available': MODEL_AVAILABLE
    })

@app.route('/api/model-status')
def get_model_status():
    """Get model status"""
    if MODEL_AVAILABLE:
        if predictor is not None:
            return jsonify({
                'available': True,
                'loaded': True,
                'message': 'Kronos model loaded and available',
                'current_model': {
                    'name': predictor.model.__class__.__name__,
                    'device': str(next(predictor.model.parameters()).device)
                }
            })
        else:
            return jsonify({
                'available': True,
                'loaded': False,
                'message': 'Kronos model available but not loaded'
            })
    else:
        return jsonify({
            'available': False,
            'loaded': False,
            'message': 'Kronos model library not available, please install related dependencies'
        })

BINANCE_CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'binance_config.json')

def get_binance_client():
    if not os.path.exists(BINANCE_CONFIG_FILE):
        return None
    with open(BINANCE_CONFIG_FILE, 'r') as f:
        config = json.load(f)
    api_key = config.get('api_key')
    api_secret = config.get('api_secret')
    if not api_key or not api_secret:
        return None
    return Client(api_key, api_secret)

@app.route('/api/binance/klines', methods=['GET'])
def binance_klines():
    symbol = request.args.get('symbol', 'BTCUSDT')
    limit = int(request.args.get('limit', 550))
    try:
        # Use anonymous client for public klines
        client = Client()
        klines = client.get_klines(symbol=symbol, interval=Client.KLINE_INTERVAL_1HOUR, limit=limit)
        
        df_data = []
        for k in klines:
            dt = pd.to_datetime(k[0], unit='ms', utc=True)
            df_data.append({
                'timestamps': dt,
                'open': float(k[1]),
                'high': float(k[2]),
                'low': float(k[3]),
                'close': float(k[4]),
                'volume': float(k[5]),
                'amount': float(k[7])
            })
        
        df = pd.DataFrame(df_data)
        
        # Save to temp file
        temp_dir = os.path.join(os.path.dirname(__file__), 'data')
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join('data', f"{symbol}_live.csv")
        full_temp_path = os.path.join(os.path.dirname(__file__), temp_path)
        df.to_csv(full_temp_path, index=False)
        
        return jsonify({'success': True, 'file_path': temp_path, 'rows': len(df)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/binance/ticker')
def binance_ticker():
    symbol = request.args.get('symbol', 'BTCUSDT')
    try:
        client = Client()
        ticker = client.get_ticker(symbol=symbol)
        return jsonify({
            'success': True,
            'price': float(ticker['lastPrice']),
            'change_pct': float(ticker['priceChangePercent']),
            'high': float(ticker['highPrice']),
            'low': float(ticker['lowPrice']),
            'volume': float(ticker['volume'])
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/binance/config', methods=['GET', 'POST'])
def binance_config():
    if request.method == 'GET':
        exists = os.path.exists(BINANCE_CONFIG_FILE)
        return jsonify({'configured': exists})
    else:
        data = request.get_json()
        api_key = data.get('api_key')
        api_secret = data.get('api_secret')
        if not api_key or not api_secret:
            return jsonify({'error': 'API Key and Secret required'}), 400
        
        # Test connection
        try:
            client = Client(api_key, api_secret)
            client.get_account() # tests keys
        except BinanceAPIException as e:
            return jsonify({'error': f'Invalid API keys: {e.message}'}), 400
        except Exception as e:
            return jsonify({'error': f'Connection failed: {str(e)}'}), 400
            
        with open(BINANCE_CONFIG_FILE, 'w') as f:
            json.dump({'api_key': api_key, 'api_secret': api_secret}, f)
        return jsonify({'success': True, 'message': 'Binance API keys saved successfully'})

@app.route('/api/binance/balance', methods=['GET'])
def binance_balance():
    client = get_binance_client()
    if not client:
        return jsonify({'error': 'Binance API not configured'}), 400
    try:
        account = client.get_account()
        balances = account.get('balances', [])
        usdt = next((b for b in balances if b['asset'] == 'USDT'), {'free': '0'})
        btc = next((b for b in balances if b['asset'] == 'BTC'), {'free': '0'})
        return jsonify({
            'success': True,
            'balances': {
                'USDT': float(usdt['free']),
                'BTC': float(btc['free'])
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/binance/trade', methods=['POST'])
def binance_trade():
    client = get_binance_client()
    if not client:
        return jsonify({'error': 'Binance API not configured'}), 400
    
    data = request.get_json()
    action = (data.get('action') or '').upper()  # BUY or SELL
    symbol = (data.get('symbol', 'BTCUSDT') or 'BTCUSDT').upper()
    quantity = data.get('quantity')
    quoteOrderQty = data.get('quoteOrderQty')
    
    if action not in {'BUY', 'SELL'}:
        return jsonify({'error': 'Action must be BUY or SELL'}), 400

    if not re.fullmatch(r'[A-Z0-9]{6,20}', symbol):
        return jsonify({'error': 'Invalid symbol format'}), 400

    try:
        if quoteOrderQty is not None:
            quoteOrderQty = float(quoteOrderQty)
        if quantity is not None:
            quantity = float(quantity)
    except (TypeError, ValueError):
        return jsonify({'error': 'Quantity fields must be numeric'}), 400

    if action == 'BUY':
        if quoteOrderQty is None or quoteOrderQty <= 0:
            return jsonify({'error': 'BUY orders require quoteOrderQty > 0'}), 400
    else:
        if quantity is None or quantity <= 0:
            return jsonify({'error': 'SELL orders require quantity > 0'}), 400
        
    try:
        side = Client.SIDE_BUY if action == 'BUY' else Client.SIDE_SELL
        
        if quoteOrderQty is not None and side == Client.SIDE_BUY:
            # Buy using specific amount of USDT
            order = client.create_order(
                symbol=symbol,
                side=side,
                type=Client.ORDER_TYPE_MARKET,
                quoteOrderQty=quoteOrderQty
            )
        elif quantity is not None:
            # Buy/Sell specific amount of BTC
            order = client.create_order(
                symbol=symbol,
                side=side,
                type=Client.ORDER_TYPE_MARKET,
                quantity=quantity
            )
        else:
            return jsonify({'error': 'Quantity or quoteOrderQty required'}), 400
            
        return jsonify({
            'success': True,
            'message': f'Successfully executed {action} order on {symbol}',
            'order': order
        })
    except BinanceAPIException as e:
        return jsonify({'error': f'Binance API Error: {e.message}'}), 400
    except Exception as e:
        return jsonify({'error': f'Trade failed: {str(e)}'}), 500


@app.route('/api/indicators', methods=['GET'])
def get_indicators():
    """Return technical indicator summary for a given file/symbol"""
    file_path = request.args.get('file_path', '')
    try:
        df, error = load_data_file(file_path)
        if error or df is None:
            return jsonify({'success': False, 'error': error or 'No data'})

        close = df['close']
        n = len(close)
        indicators = {}

        # RSI(14)
        delta = close.diff()
        gain = delta.clip(lower=0).rolling(14).mean()
        loss = (-delta.clip(upper=0)).rolling(14).mean()
        rs = gain / loss
        rsi_series = 100 - (100 / (1 + rs))
        rsi = float(rsi_series.iloc[-1]) if not rsi_series.empty else 50.0
        if rsi > 70:   rsi_signal = 'SELL'
        elif rsi < 30: rsi_signal = 'BUY'
        else:          rsi_signal = 'NEUTRAL'
        indicators['RSI_14'] = {'value': round(rsi, 2), 'signal': rsi_signal}

        # MACD (12,26,9)
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        macd_line = ema12 - ema26
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        macd_val = float(macd_line.iloc[-1])
        sig_val  = float(signal_line.iloc[-1])
        macd_signal = 'BUY' if macd_val > sig_val else 'SELL'
        indicators['MACD'] = {'value': round(macd_val, 2), 'signal': macd_signal,
                               'signal_line': round(sig_val, 2)}

        # Bollinger Bands (20, 2)
        sma20 = close.rolling(20).mean()
        std20 = close.rolling(20).std()
        bb_upper = sma20 + 2 * std20
        bb_lower = sma20 - 2 * std20
        last_close = float(close.iloc[-1])
        bb_pct = float((last_close - bb_lower.iloc[-1]) / (bb_upper.iloc[-1] - bb_lower.iloc[-1])) if (bb_upper.iloc[-1] - bb_lower.iloc[-1]) != 0 else 0.5
        if bb_pct > 0.8:   bb_signal = 'SELL'
        elif bb_pct < 0.2: bb_signal = 'BUY'
        else:               bb_signal = 'NEUTRAL'
        indicators['Bollinger'] = {'value': round(bb_pct * 100, 1), 'signal': bb_signal,
                                    'upper': round(float(bb_upper.iloc[-1]), 2),
                                    'lower': round(float(bb_lower.iloc[-1]), 2)}

        # SMA 20/50 Golden/Death Cross
        sma50 = close.rolling(50).mean()
        sma20_val = float(sma20.iloc[-1])
        sma50_val = float(sma50.iloc[-1]) if not sma50.dropna().empty else sma20_val
        sma_signal = 'BUY' if sma20_val > sma50_val else 'SELL'
        indicators['SMA_20_50'] = {'value_20': round(sma20_val, 2), 'value_50': round(sma50_val, 2),
                                    'signal': sma_signal}

        # Overall sentiment (majority vote)
        sigs = [v['signal'] for v in indicators.values()]
        buy_count  = sigs.count('BUY')
        sell_count = sigs.count('SELL')
        if buy_count > sell_count:   overall = 'BUY'
        elif sell_count > buy_count: overall = 'SELL'
        else:                        overall = 'NEUTRAL'

        return jsonify({'success': True, 'indicators': indicators, 'overall': overall,
                        'last_price': last_close})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/binance/orderbook', methods=['GET'])
def get_orderbook():
    """Get order book snapshot from Binance (public)"""
    symbol = request.args.get('symbol', 'BTCUSDT')
    try:
        client = Client()
        depth = client.get_order_book(symbol=symbol, limit=5)
        return jsonify({'success': True,
                        'bids': depth['bids'],
                        'asks': depth['asks']})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/patterns', methods=['GET'])
def get_patterns():
    """Detect candlestick patterns in the loaded data"""
    file_path = request.args.get('file_path', '')
    try:
        df, error = load_data_file(file_path)
        if error or df is None:
            return jsonify({'success': False, 'error': error or 'No data'})

        patterns = []
        lookback = min(50, len(df))
        df_slice = df.tail(lookback).reset_index(drop=True)

        for i in range(2, len(df_slice)):
            o, h, l, c = float(df_slice['open'][i]), float(df_slice['high'][i]), float(df_slice['low'][i]), float(df_slice['close'][i])
            po, ph, pl, pc = float(df_slice['open'][i-1]), float(df_slice['high'][i-1]), float(df_slice['low'][i-1]), float(df_slice['close'][i-1])
            body = abs(c - o)
            prev_body = abs(pc - po)
            candle_range = h - l
            ts = df_slice['timestamps'][i].isoformat() if hasattr(df_slice['timestamps'][i], 'isoformat') else str(df_slice['timestamps'][i])

            # Doji: very small body
            if candle_range > 0 and body / candle_range < 0.1:
                patterns.append({'pattern': 'Doji', 'timestamp': ts, 'price': c, 'bullish': None, 'description': 'Indecision — potential reversal'})

            # Hammer: small body at top, long lower shadow
            lower_shadow = min(o, c) - l
            upper_shadow = h - max(o, c)
            if body > 0 and lower_shadow > 2 * body and upper_shadow < body:
                patterns.append({'pattern': 'Hammer', 'timestamp': ts, 'price': c, 'bullish': True, 'description': 'Bullish reversal signal'})

            # Shooting Star: small body at bottom, long upper shadow
            if body > 0 and upper_shadow > 2 * body and lower_shadow < body:
                patterns.append({'pattern': 'Shooting Star', 'timestamp': ts, 'price': c, 'bullish': False, 'description': 'Bearish reversal signal'})

            # Bullish Engulfing
            if pc > po and c > o and o < pc and c > po:
                patterns.append({'pattern': 'Bullish Engulfing', 'timestamp': ts, 'price': c, 'bullish': True, 'description': 'Strong bullish reversal'})

            # Bearish Engulfing
            if pc < po and c < o and o > pc and c < po:
                patterns.append({'pattern': 'Bearish Engulfing', 'timestamp': ts, 'price': c, 'bullish': False, 'description': 'Strong bearish reversal'})

        return jsonify({'success': True, 'patterns': patterns[-10:], 'total': len(patterns)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/prediction-history', methods=['GET'])
def get_prediction_history():
    """List recent prediction records with computed analysis summary."""
    try:
        sync_history_db_from_files()

        all_records = (request.args.get('all') or '').strip().lower() == 'true'
        limit = int(request.args.get('limit', 20))
        limit = max(1, min(100, limit))
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', limit))
        page = max(1, page)
        page_size = max(1, min(100, page_size))
        symbol_query = (request.args.get('symbol') or '').strip().lower()
        has_actual_filter = (request.args.get('has_actual') or 'all').strip().lower()
        match_filter = (request.args.get('match') or 'all').strip().lower()
        sort_by = (request.args.get('sort') or 'latest').strip().lower()

        where_clauses = []
        query_params = []

        if symbol_query:
            where_clauses.append("LOWER(symbol) LIKE ?")
            query_params.append(f"%{symbol_query}%")

        if has_actual_filter in {'true', 'false'}:
            where_clauses.append("has_actual = ?")
            query_params.append(1 if has_actual_filter == 'true' else 0)

        if match_filter in {'true', 'false'}:
            where_clauses.append("direction_match = ?")
            query_params.append(1 if match_filter == 'true' else 0)

        where_sql = ''
        if where_clauses:
            where_sql = 'WHERE ' + ' AND '.join(where_clauses)

        sort_map = {
            'oldest': 'timestamp ASC',
            'mae_asc': 'mae IS NULL, mae ASC',
            'mae_desc': 'mae IS NULL, mae DESC',
            'pred_abs_desc': 'ABS(COALESCE(predicted_change_pct, 0)) DESC',
            'actual_abs_desc': 'ABS(COALESCE(actual_change_pct, 0)) DESC',
            'latest': 'timestamp DESC'
        }
        order_sql = sort_map.get(sort_by, 'timestamp DESC')

        conn = get_history_db_connection()
        try:
            filtered_total = conn.execute(
                f"SELECT COUNT(*) AS cnt FROM prediction_history {where_sql}",
                query_params
            ).fetchone()['cnt']

            select_sql = f"""
                SELECT
                    filename, timestamp, file_path, symbol, direction,
                    prediction_type, lookback, pred_len,
                    predicted_change_pct, actual_change_pct,
                    direction_match, mae, has_actual
                FROM prediction_history
                {where_sql}
                ORDER BY {order_sql}
            """

            fetch_params = list(query_params)
            if all_records:
                rows = conn.execute(select_sql, fetch_params).fetchall()
            elif 'page' not in request.args and 'page_size' not in request.args:
                rows = conn.execute(select_sql + " LIMIT ?", fetch_params + [limit]).fetchall()
                filtered_total = min(filtered_total, limit)
            else:
                start_idx = (page - 1) * page_size
                rows = conn.execute(
                    select_sql + " LIMIT ? OFFSET ?",
                    fetch_params + [page_size, start_idx]
                ).fetchall()
        finally:
            conn.close()

        items = []
        for row in rows:
            direction_match = row['direction_match']
            metrics = {
                'predicted_change_pct': row['predicted_change_pct'],
                'actual_change_pct': row['actual_change_pct'],
                'direction_match': None if direction_match is None else bool(direction_match),
                'mae': row['mae'],
                'has_actual': bool(row['has_actual'])
            }

            items.append({
                'filename': row['filename'],
                'timestamp': row['timestamp'],
                'file_path': row['file_path'],
                'symbol': row['symbol'],
                'direction': row['direction'],
                'prediction_type': row['prediction_type'],
                'lookback': row['lookback'],
                'pred_len': row['pred_len'],
                'metrics': metrics
            })

        total = len(items)
        with_actual = [i for i in items if i['metrics'].get('has_actual')]
        matched = [i for i in with_actual if i['metrics'].get('direction_match') is True]
        avg_pred_change = [i['metrics']['predicted_change_pct'] for i in items if i['metrics'].get('predicted_change_pct') is not None]
        avg_actual_change = [i['metrics']['actual_change_pct'] for i in with_actual if i['metrics'].get('actual_change_pct') is not None]
        avg_mae = [i['metrics']['mae'] for i in with_actual if i['metrics'].get('mae') is not None]

        best_run = None
        worst_run = None
        scored_items = [
            i for i in with_actual
            if i['metrics'].get('mae') is not None and i['metrics'].get('predicted_change_pct') is not None
        ]
        if scored_items:
            scored_items.sort(key=lambda i: (i['metrics'].get('mae') or 0, not bool(i['metrics'].get('direction_match'))))
            best_run = {
                'filename': scored_items[0]['filename'],
                'symbol': scored_items[0].get('symbol'),
                'mae': scored_items[0]['metrics'].get('mae'),
                'direction_match': scored_items[0]['metrics'].get('direction_match')
            }
            worst_run = {
                'filename': scored_items[-1]['filename'],
                'symbol': scored_items[-1].get('symbol'),
                'mae': scored_items[-1]['metrics'].get('mae'),
                'direction_match': scored_items[-1]['metrics'].get('direction_match')
            }

        summary = {
            'total': total,
            'with_actual': len(with_actual),
            'direction_accuracy_pct': round((len(matched) / len(with_actual)) * 100, 2) if with_actual else None,
            'avg_predicted_change_pct': round(sum(avg_pred_change) / len(avg_pred_change), 4) if avg_pred_change else None,
            'avg_actual_change_pct': round(sum(avg_actual_change) / len(avg_actual_change), 4) if avg_actual_change else None,
            'avg_mae': round(sum(avg_mae) / len(avg_mae), 6) if avg_mae else None,
            'best_run': best_run,
            'worst_run': worst_run
        }

        return jsonify({
            'success': True,
            'items': items,
            'summary': summary,
            'pagination': {
                'page': 1 if all_records else page,
                'page_size': filtered_total if all_records else page_size,
                'filtered_total': filtered_total,
                'total_pages': 1 if all_records else max(1, (filtered_total + page_size - 1) // page_size),
                'has_prev': False if all_records else page > 1,
                'has_next': False if all_records else page * page_size < filtered_total
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/prediction-history/<filename>', methods=['GET'])
def get_prediction_history_detail(filename):
    """Get a single prediction record and detailed metrics."""
    try:
        sync_history_db_from_files()

        if '/' in filename or '\\' in filename or not filename.endswith('.json'):
            return jsonify({'success': False, 'error': 'Invalid filename'}), 400

        record = None
        conn = get_history_db_connection()
        try:
            row = conn.execute(
                "SELECT record_json FROM prediction_history WHERE filename = ?",
                (filename,)
            ).fetchone()
        finally:
            conn.close()

        if row and row['record_json']:
            record = json.loads(row['record_json'])
        else:
            # Backward-compatible fallback to JSON files.
            results_dir = get_prediction_results_dir()
            filepath = os.path.join(results_dir, filename)
            if not os.path.exists(filepath):
                return jsonify({'success': False, 'error': 'Record not found'}), 404
            with open(filepath, 'r', encoding='utf-8') as f:
                record = json.load(f)
            upsert_history_record(filename, record)

        metrics = compute_history_metrics(record)
        continuity = (record.get('analysis') or {}).get('continuity') or {}

        return jsonify({
            'success': True,
            'filename': filename,
            'record': {
                'timestamp': record.get('timestamp'),
                'file_path': record.get('file_path'),
                'prediction_type': record.get('prediction_type'),
                'prediction_params': record.get('prediction_params') or {},
                'counts': {
                    'prediction_results': len(record.get('prediction_results') or []),
                    'actual_data': len(record.get('actual_data') or [])
                }
            },
            'series': {
                'prediction': [
                    {
                        'timestamp': p.get('timestamp'),
                        'close': p.get('close')
                    }
                    for p in (record.get('prediction_results') or [])
                ],
                'actual': [
                    {
                        'timestamp': a.get('timestamp'),
                        'close': a.get('close')
                    }
                    for a in (record.get('actual_data') or [])
                ]
            },
            'metrics': metrics,
            'continuity': continuity
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/prediction-history/cleanup', methods=['POST'])
def cleanup_prediction_history():
    """Keep the newest N history rows and remove older rows from DB and optional JSON files."""
    try:
        sync_history_db_from_files()

        payload = request.get_json(silent=True) or {}
        keep_last = int(payload.get('keep_last', 200))
        keep_last = max(1, min(20000, keep_last))
        dry_run = bool(payload.get('dry_run', True))
        delete_files = bool(payload.get('delete_files', True))

        conn = get_history_db_connection()
        try:
            total_before = conn.execute("SELECT COUNT(*) AS cnt FROM prediction_history").fetchone()['cnt']
            stale_rows = conn.execute(
                """
                SELECT filename
                FROM prediction_history
                ORDER BY timestamp DESC
                LIMIT -1 OFFSET ?
                """,
                (keep_last,)
            ).fetchall()

            stale_filenames = [row['filename'] for row in stale_rows]

            deleted_db_rows = 0
            deleted_files = 0
            missing_files = 0

            if not dry_run and stale_filenames:
                placeholders = ','.join(['?'] * len(stale_filenames))
                cur = conn.execute(
                    f"DELETE FROM prediction_history WHERE filename IN ({placeholders})",
                    stale_filenames
                )
                deleted_db_rows = cur.rowcount
                conn.commit()

                if delete_files:
                    results_dir = get_prediction_results_dir()
                    for filename in stale_filenames:
                        path = os.path.join(results_dir, filename)
                        if os.path.exists(path):
                            try:
                                os.remove(path)
                                deleted_files += 1
                            except Exception as file_error:
                                print(f"Failed to delete history file {path}: {file_error}")
                        else:
                            missing_files += 1

            total_after = total_before if dry_run else conn.execute("SELECT COUNT(*) AS cnt FROM prediction_history").fetchone()['cnt']
        finally:
            conn.close()

        return jsonify({
            'success': True,
            'dry_run': dry_run,
            'keep_last': keep_last,
            'delete_files': delete_files,
            'total_before': total_before,
            'candidates': len(stale_filenames),
            'candidate_filenames_sample': stale_filenames[:20],
            'deleted_db_rows': deleted_db_rows,
            'deleted_files': deleted_files,
            'missing_files': missing_files,
            'total_after': total_after
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/fear-greed', methods=['GET'])
def get_fear_greed():
    """Fetch Fear & Greed Index from alternative.me (no API key needed)"""
    try:
        import urllib.request
        import ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        url = 'https://api.alternative.me/fng/?limit=1&format=json'
        with urllib.request.urlopen(url, timeout=8, context=ctx) as resp:
            import json as _json
            data = _json.loads(resp.read())
        fg = data['data'][0]
        return jsonify({
            'success': True,
            'value': int(fg['value']),
            'classification': fg['value_classification'],
            'timestamp': fg['timestamp']
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/news', methods=['GET'])
def get_crypto_news():
    """Fetch latest crypto news from CoinDesk RSS (no API key needed)"""
    try:
        import urllib.request
        import xml.etree.ElementTree as ET
        url = 'https://www.coindesk.com/arc/outboundfeeds/rss/'
        import ssl
        ctx2 = ssl.create_default_context()
        ctx2.check_hostname = False
        ctx2.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10, context=ctx2) as resp:
            tree = ET.fromstring(resp.read())
        ns = {'content': 'http://purl.org/rss/1.0/modules/content/'}
        items = tree.findall('.//item')[:6]
        news = []
        for item in items:
            title = item.findtext('title', '').strip()
            link  = item.findtext('link', '').strip()
            pub   = item.findtext('pubDate', '').strip()
            desc  = item.findtext('description', '').strip()[:150]
            # Simple sentiment
            lower = (title + desc).lower()
            bull_words = ['surge', 'rally', 'gain', 'rise', 'bullish', 'high', 'record', 'break', 'pump']
            bear_words = ['crash', 'drop', 'fall', 'decline', 'bearish', 'low', 'dump', 'sell', 'fear']
            bull_score = sum(1 for w in bull_words if w in lower)
            bear_score = sum(1 for w in bear_words if w in lower)
            if bull_score > bear_score:   sentiment = 'bullish'
            elif bear_score > bull_score: sentiment = 'bearish'
            else:                         sentiment = 'neutral'
            news.append({'title': title, 'link': link, 'pub': pub, 'desc': desc, 'sentiment': sentiment})
        return jsonify({'success': True, 'news': news})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("Starting Kronos Web UI...")
    print(f"Model availability: {MODEL_AVAILABLE}")
    if MODEL_AVAILABLE:
        print("Tip: You can load Kronos model through /api/load-model endpoint")
    else:
        print("Tip: Will use simulated data for demonstration")
    
    app.run(debug=True, host='0.0.0.0', port=7070)
