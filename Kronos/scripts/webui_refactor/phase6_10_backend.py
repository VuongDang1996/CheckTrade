with open('d:/Coding/Kronos/webui/app.py', 'r', encoding='utf-8') as f:
    content = f.read()

new_routes = '''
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


@app.route('/api/fear-greed', methods=['GET'])
def get_fear_greed():
    """Fetch Fear & Greed Index from alternative.me (no API key needed)"""
    try:
        import urllib.request
        url = 'https://api.alternative.me/fng/?limit=1&format=json'
        with urllib.request.urlopen(url, timeout=5) as resp:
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
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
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
'''

if '/api/patterns' not in content:
    content = content.replace("if __name__ == '__main__':", new_routes + "\nif __name__ == '__main__':")

with open('d:/Coding/Kronos/webui/app.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("Backend phase 6-10 routes added.")
