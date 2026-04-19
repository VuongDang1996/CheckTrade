import os

with open('d:/Coding/Kronos/webui/app.py', 'r', encoding='utf-8') as f:
    content = f.read()

klines_route = """@app.route('/api/binance/klines', methods=['GET'])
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

"""

if '/api/binance/klines' not in content:
    content = content.replace('@app.route(\'/api/binance/ticker\')', klines_route + '@app.route(\'/api/binance/ticker\')')

with open('d:/Coding/Kronos/webui/app.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("app.py updated with live klines endpoint.")
