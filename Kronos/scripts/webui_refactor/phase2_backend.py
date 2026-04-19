import re

with open('d:/Coding/Kronos/webui/app.py', 'r', encoding='utf-8') as f:
    app_content = f.read()

# ============================================================
# PHASE 2: /api/indicators endpoint
# ============================================================
indicators_route = '''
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
'''

if '/api/indicators' not in app_content:
    app_content = app_content.replace("if __name__ == '__main__':", indicators_route + "\nif __name__ == '__main__':")

with open('d:/Coding/Kronos/webui/app.py', 'w', encoding='utf-8') as f:
    f.write(app_content)
print("Backend routes done.")
