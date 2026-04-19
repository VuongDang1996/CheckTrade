import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================
# FIX 1: Inject Market Overview HTML before .main-content if missing
# ============================================================
if 'mc-BTCUSDT' not in content:
    market_html = """
        <!-- Phase 5: Market Overview Grid -->
        <div class="market-overview" id="market-overview">
            <div class="market-card" id="mc-BTCUSDT" onclick="selectMarketCoin('BTCUSDT')">
                <div class="mc-header"><span class="mc-symbol">BTC</span><span class="mc-change" id="mc-change-BTCUSDT">--</span></div>
                <div class="mc-price" id="mc-price-BTCUSDT">--</div>
                <div id="mc-spark-BTCUSDT" class="mc-sparkline"></div>
            </div>
            <div class="market-card" id="mc-ETHUSDT" onclick="selectMarketCoin('ETHUSDT')">
                <div class="mc-header"><span class="mc-symbol">ETH</span><span class="mc-change" id="mc-change-ETHUSDT">--</span></div>
                <div class="mc-price" id="mc-price-ETHUSDT">--</div>
                <div id="mc-spark-ETHUSDT" class="mc-sparkline"></div>
            </div>
            <div class="market-card" id="mc-SOLUSDT" onclick="selectMarketCoin('SOLUSDT')">
                <div class="mc-header"><span class="mc-symbol">SOL</span><span class="mc-change" id="mc-change-SOLUSDT">--</span></div>
                <div class="mc-price" id="mc-price-SOLUSDT">--</div>
                <div id="mc-spark-SOLUSDT" class="mc-sparkline"></div>
            </div>
            <div class="market-card" id="mc-BNBUSDT" onclick="selectMarketCoin('BNBUSDT')">
                <div class="mc-header"><span class="mc-symbol">BNB</span><span class="mc-change" id="mc-change-BNBUSDT">--</span></div>
                <div class="mc-price" id="mc-price-BNBUSDT">--</div>
                <div id="mc-spark-BNBUSDT" class="mc-sparkline"></div>
            </div>
            <div class="market-card" id="mc-XRPUSDT" onclick="selectMarketCoin('XRPUSDT')">
                <div class="mc-header"><span class="mc-symbol">XRP</span><span class="mc-change" id="mc-change-XRPUSDT">--</span></div>
                <div class="mc-price" id="mc-price-XRPUSDT">--</div>
                <div id="mc-spark-XRPUSDT" class="mc-sparkline"></div>
            </div>
        </div>
"""
    content = content.replace('        <div class="main-content">', market_html + '        <div class="main-content">')
    print("Market overview HTML injected.")
else:
    print("Market overview HTML already present.")

# ============================================================
# FIX 2: Inject Indicator panel after chart div if missing
# ============================================================
if 'indicator-panel' not in content:
    indicator_html = """
                <!-- Phase 2: Technical Analysis Summary Panel -->
                <div class="indicator-panel" id="indicator-panel" style="display:none; margin-top:20px;">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
                        <h3 style="margin:0;">📊 Technical Analysis</h3>
                        <button class="tw-jump-btn" onclick="refreshIndicators()">🔄 Refresh</button>
                    </div>
                    <div class="indicator-grid">
                        <div class="ind-card"><div class="ind-name">RSI (14)</div><div class="ind-value" id="ind-rsi">--</div><div class="ind-badge sig-NEUTRAL" id="ind-rsi-sig">NEUTRAL</div></div>
                        <div class="ind-card"><div class="ind-name">MACD (12,26,9)</div><div class="ind-value" id="ind-macd">--</div><div class="ind-badge sig-NEUTRAL" id="ind-macd-sig">NEUTRAL</div></div>
                        <div class="ind-card"><div class="ind-name">Bollinger %B</div><div class="ind-value" id="ind-bb">--</div><div class="ind-badge sig-NEUTRAL" id="ind-bb-sig">NEUTRAL</div></div>
                        <div class="ind-card"><div class="ind-name">SMA 20 / 50</div><div class="ind-value" id="ind-sma">--</div><div class="ind-badge sig-NEUTRAL" id="ind-sma-sig">NEUTRAL</div></div>
                    </div>
                    <div class="ind-overall">
                        <span style="color:var(--text-secondary);font-size:0.9rem;">Overall Signal:</span>
                        <span class="ind-badge sig-NEUTRAL" id="ind-overall" style="font-size:1rem;padding:6px 20px;">--</span>
                        <span style="color:var(--text-secondary);font-size:0.85rem;" id="ind-last-price"></span>
                    </div>
                </div>
"""
    # Inject after <div id="chart">
    content = content.replace('                <div id="chart"></div>', '                <div id="chart"></div>' + indicator_html)
    print("Indicator panel HTML injected.")
else:
    print("Indicator panel already present.")

# ============================================================
# FIX 3: Ensure DOMContentLoaded starts clock + market overview
# ============================================================
# Check if startLiveClock is called on DOMContentLoaded
if 'startLiveClock' not in content:
    # Inject startLiveClock call
    content = content.replace(
        "document.addEventListener('DOMContentLoaded', async function() {",
        "document.addEventListener('DOMContentLoaded', async function() {\n            startLiveClock();",
        1
    )
    print("startLiveClock wired to DOMContentLoaded.")

if 'fetchMarketOverview()' not in content:
    content = content.replace(
        "document.addEventListener('DOMContentLoaded', async function() {",
        "document.addEventListener('DOMContentLoaded', async function() {\n            fetchMarketOverview();\n            setInterval(fetchMarketOverview, 30000);",
        1
    )
    print("fetchMarketOverview wired to DOMContentLoaded.")

# ============================================================
# FIX 4: Ensure fetchLiveTicker is wired (call + interval)
# ============================================================
dcl_count = content.count("document.addEventListener('DOMContentLoaded'")
print(f"DOMContentLoaded count: {dcl_count}")
# Make sure fetchLiveTicker is called exactly once
if 'fetchLiveTicker();' not in content:
    content = content.replace(
        "document.addEventListener('DOMContentLoaded', async function() {",
        "document.addEventListener('DOMContentLoaded', async function() {\n            fetchLiveTicker();\n            setInterval(fetchLiveTicker, 10000);",
        1
    )
    print("fetchLiveTicker wired.")

# ============================================================
# FIX 5: Wire refreshIndicators after data load
# ============================================================
if 'currentDataFileForIndicators' not in content:
    target = "currentDataFile = response.data.file_path;"
    replace = """currentDataFile = response.data.file_path;
                    currentDataFileForIndicators = response.data.file_path;
                    setTimeout(() => refreshIndicators(), 500);"""
    if target in content:
        content = content.replace(target, replace, 1)
        print("Indicator refresh wired to data load.")

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("\nAll fixes applied. Total lines:", content.count('\n'))
