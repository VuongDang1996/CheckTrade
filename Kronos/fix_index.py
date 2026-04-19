import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Change limit=550 to limit=1000 in fetchLiveKlines
content = content.replace('limit=550', 'limit=1000')

# Fix 2: Add fetchLiveTicker function if it's missing
fetch_ticker_code = """
        // Fetch Live Ticker
        async function fetchLiveTicker() {
            try {
                // If live mode, get symbol, else default to BTCUSDT
                const source = document.getElementById('data-source-type');
                const symbolInput = document.getElementById('live-symbol');
                const symbol = (source && source.value === 'live' && symbolInput) ? symbolInput.value : 'BTCUSDT';
                
                const response = await axios.get(`/api/binance/ticker?symbol=${symbol}`);
                if (response.data.success) {
                    const priceEl = document.getElementById('ticker-price');
                    if (priceEl) priceEl.textContent = '$' + response.data.price.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    
                    const changeSpan = document.getElementById('ticker-change');
                    if (changeSpan) {
                        const changePct = response.data.change_pct;
                        changeSpan.textContent = (changePct > 0 ? '+' : '') + changePct.toFixed(2) + '%';
                        changeSpan.style.color = changePct >= 0 ? 'var(--neon-green)' : 'var(--neon-red)';
                        changeSpan.style.background = changePct >= 0 ? 'rgba(16, 185, 129, 0.1)' : 'rgba(239, 68, 68, 0.1)';
                    }
                    
                    const highEl = document.getElementById('ticker-high');
                    if (highEl) highEl.textContent = response.data.high.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    
                    const lowEl = document.getElementById('ticker-low');
                    if (lowEl) lowEl.textContent = response.data.low.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    
                    const volEl = document.getElementById('ticker-vol');
                    if (volEl) volEl.textContent = response.data.volume.toLocaleString(undefined, {maximumFractionDigits: 2});
                }
            } catch (error) {
                console.error('Failed to fetch ticker:', error);
            }
        }
"""

if 'function fetchLiveTicker' not in content:
    # Append after loadDataFiles function
    content = re.sub(r'(async function loadDataFiles\(\) \{[\s\S]*?\n        \})', r'\1\n' + fetch_ticker_code, content)

# Fix 3: Also ensure fetchLiveTicker is called on page load
if 'fetchLiveTicker();' not in content:
    content = content.replace('checkBinanceConfig();', 'checkBinanceConfig();\n            fetchLiveTicker();\n            setInterval(fetchLiveTicker, 10000); // Update every 10s')

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("index.html fixed.")
