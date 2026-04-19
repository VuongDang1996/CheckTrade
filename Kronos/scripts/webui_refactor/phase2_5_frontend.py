import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================
# PHASE 3 CSS: Animated background + glassmorphism upgrades
# ============================================================
phase3_css = """
        /* ===== PHASE 3: Animated Background ===== */
        body::before {
            content: '';
            position: fixed; inset: 0; z-index: -1;
            background:
                radial-gradient(ellipse at 20% 50%, rgba(59,130,246,0.04) 0%, transparent 50%),
                radial-gradient(ellipse at 80% 20%, rgba(139,92,246,0.04) 0%, transparent 50%),
                radial-gradient(ellipse at 50% 80%, rgba(16,185,129,0.03) 0%, transparent 50%);
            animation: bgPulse 8s ease-in-out infinite alternate;
        }
        @keyframes bgPulse {
            0%   { opacity: 0.6; }
            100% { opacity: 1;   }
        }
        .glass-panel {
            background: rgba(255,255,255,0.02) !important;
            backdrop-filter: blur(20px) saturate(180%) !important;
            border: 1px solid rgba(255,255,255,0.06) !important;
            transition: box-shadow 0.3s ease, border-color 0.3s ease !important;
        }
        .glass-panel:hover {
            border-color: rgba(59,130,246,0.15) !important;
            box-shadow: 0 0 30px rgba(59,130,246,0.05) !important;
        }

        /* ===== PHASE 2: Indicator Panel ===== */
        .indicator-panel {
            background: var(--surface-color);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 20px;
            margin-top: 20px;
        }
        .indicator-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin-top: 14px;
        }
        .ind-card {
            background: #0B0E14;
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 14px;
            text-align: center;
            transition: border-color 0.3s, box-shadow 0.3s;
        }
        .ind-card:hover { border-color: rgba(59,130,246,0.3); box-shadow: 0 0 12px rgba(59,130,246,0.1); }
        .ind-name  { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.8px; color: var(--text-secondary); margin-bottom: 8px; }
        .ind-value { font-size: 1.1rem; font-weight: 700; color: var(--text-primary); margin-bottom: 8px; }
        .ind-badge {
            display: inline-block; font-size: 0.7rem; font-weight: 700;
            padding: 3px 10px; border-radius: 20px; letter-spacing: 0.5px;
        }
        .sig-BUY     { background: rgba(16,185,129,0.15); color: #10B981; border: 1px solid rgba(16,185,129,0.3); }
        .sig-SELL    { background: rgba(239,68,68,0.15);  color: #EF4444; border: 1px solid rgba(239,68,68,0.3); }
        .sig-NEUTRAL { background: rgba(148,163,184,0.1); color: #94A3B8; border: 1px solid rgba(148,163,184,0.2); }
        .ind-overall {
            display: flex; align-items: center; justify-content: center;
            gap: 10px; margin-top: 16px; padding: 14px;
            border-radius: 10px; background: rgba(0,0,0,0.3);
        }

        /* ===== PHASE 4: Risk Calculator ===== */
        .risk-calc {
            background: rgba(0,0,0,0.2);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 18px;
            margin-top: 15px;
        }
        .risk-row { display: flex; justify-content: space-between; align-items: center; padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,0.04); font-size: 0.9rem; }
        .risk-row:last-child { border-bottom: none; }
        .risk-label { color: var(--text-secondary); }
        .risk-value { font-weight: 600; color: var(--text-primary); }
        .rr-good { color: #10B981; }
        .rr-bad  { color: #EF4444; }

        /* ===== PHASE 5: Market Overview Grid ===== */
        .market-overview {
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 12px;
            margin-bottom: 25px;
        }
        .market-card {
            background: var(--surface-color);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 14px 16px;
            cursor: pointer;
            transition: all 0.25s ease;
        }
        .market-card:hover {
            border-color: rgba(59,130,246,0.4);
            box-shadow: 0 0 20px rgba(59,130,246,0.1);
            transform: translateY(-2px);
        }
        .mc-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
        .mc-symbol { font-weight: 700; font-size: 0.9rem; color: var(--text-primary); }
        .mc-change { font-size: 0.75rem; font-weight: 600; padding: 2px 7px; border-radius: 4px; }
        .mc-price  { font-size: 1.1rem; font-weight: 700; color: var(--text-primary); }
        .mc-sparkline { height: 35px; margin-top: 8px; }

        @media (max-width: 1024px) { .market-overview { grid-template-columns: repeat(3, 1fr); } .indicator-grid { grid-template-columns: repeat(2,1fr); } }
        @media (max-width: 600px)  { .market-overview { grid-template-columns: repeat(2, 1fr); } }
"""

if '.indicator-panel' not in content:
    content = content.replace('        @media (max-width: 1024px)', phase3_css + '\n        @media (max-width: 1024px)', 1)

# ============================================================
# PHASE 5 HTML: Market Overview Grid (inject after live-ticker div)
# ============================================================
market_overview_html = """
        <!-- Phase 5: Market Overview Grid -->
        <div class="market-overview" id="market-overview">
            <div class="market-card" id="mc-BTCUSDT" onclick="selectMarketCoin('BTCUSDT')">
                <div class="mc-header"><span class="mc-symbol">BTC</span><span class="mc-change" id="mc-change-BTCUSDT">--</span></div>
                <div class="mc-price" id="mc-price-BTCUSDT">--</div>
                <div class="mc-sparkline" id="mc-spark-BTCUSDT"></div>
            </div>
            <div class="market-card" id="mc-ETHUSDT" onclick="selectMarketCoin('ETHUSDT')">
                <div class="mc-header"><span class="mc-symbol">ETH</span><span class="mc-change" id="mc-change-ETHUSDT">--</span></div>
                <div class="mc-price" id="mc-price-ETHUSDT">--</div>
                <div class="mc-sparkline" id="mc-spark-ETHUSDT"></div>
            </div>
            <div class="market-card" id="mc-SOLUSDT" onclick="selectMarketCoin('SOLUSDT')">
                <div class="mc-header"><span class="mc-symbol">SOL</span><span class="mc-change" id="mc-change-SOLUSDT">--</span></div>
                <div class="mc-price" id="mc-price-SOLUSDT">--</div>
                <div class="mc-sparkline" id="mc-spark-SOLUSDT"></div>
            </div>
            <div class="market-card" id="mc-BNBUSDT" onclick="selectMarketCoin('BNBUSDT')">
                <div class="mc-header"><span class="mc-symbol">BNB</span><span class="mc-change" id="mc-change-BNBUSDT">--</span></div>
                <div class="mc-price" id="mc-price-BNBUSDT">--</div>
                <div class="mc-sparkline" id="mc-spark-BNBUSDT"></div>
            </div>
            <div class="market-card" id="mc-XRPUSDT" onclick="selectMarketCoin('XRPUSDT')">
                <div class="mc-header"><span class="mc-symbol">XRP</span><span class="mc-change" id="mc-change-XRPUSDT">--</span></div>
                <div class="mc-price" id="mc-price-XRPUSDT">--</div>
                <div class="mc-sparkline" id="mc-spark-XRPUSDT"></div>
            </div>
        </div>
"""
if 'market-overview' not in content:
    content = content.replace('<div class="main-content">', market_overview_html + '\n        <div class="main-content">')

# ============================================================
# PHASE 2 HTML: Indicator Panel (inject after chart div)
# ============================================================
indicator_html = """
                <!-- Phase 2: Technical Indicator Summary Panel -->
                <div class="indicator-panel" id="indicator-panel" style="display:none;">
                    <div style="display:flex;align-items:center;justify-content:space-between;">
                        <h3 style="margin:0;">📊 Technical Analysis Summary</h3>
                        <button class="tw-jump-btn" onclick="refreshIndicators()">🔄 Refresh</button>
                    </div>
                    <div class="indicator-grid" id="indicator-grid">
                        <div class="ind-card"><div class="ind-name">RSI (14)</div><div class="ind-value" id="ind-rsi">--</div><div class="ind-badge sig-NEUTRAL" id="ind-rsi-sig">--</div></div>
                        <div class="ind-card"><div class="ind-name">MACD (12,26,9)</div><div class="ind-value" id="ind-macd">--</div><div class="ind-badge sig-NEUTRAL" id="ind-macd-sig">--</div></div>
                        <div class="ind-card"><div class="ind-name">Bollinger %B</div><div class="ind-value" id="ind-bb">--</div><div class="ind-badge sig-NEUTRAL" id="ind-bb-sig">--</div></div>
                        <div class="ind-card"><div class="ind-name">SMA 20/50</div><div class="ind-value" id="ind-sma">--</div><div class="ind-badge sig-NEUTRAL" id="ind-sma-sig">--</div></div>
                    </div>
                    <div class="ind-overall">
                        <span style="color:var(--text-secondary);font-size:0.9rem;">Overall Signal:</span>
                        <span class="ind-badge sig-NEUTRAL" id="ind-overall" style="font-size:1rem;padding:6px 18px;">--</span>
                        <span style="color:var(--text-secondary);font-size:0.85rem;" id="ind-last-price"></span>
                    </div>
                </div>
"""
if 'indicator-panel' not in content:
    content = content.replace('<!-- Comparison Analysis -->', indicator_html + '\n                <!-- Comparison Analysis -->')

# ============================================================
# PHASE 4 HTML: Stop-Loss/Take-Profit + Risk Calculator
# ============================================================
risk_calc_html = """
                        <!-- Phase 4: Stop-Loss / Take-Profit -->
                        <div class="risk-calc" id="risk-calc-section" style="display:none;">
                            <h4 style="margin:0 0 12px 0;color:var(--neon-orange);">⚠️ Risk Management</h4>
                            <div class="form-group" style="margin-bottom:10px;">
                                <label style="font-size:0.8rem;">Stop-Loss Price (USDT)</label>
                                <input type="number" id="stop-loss-price" placeholder="e.g. 75000" oninput="updateRiskCalc()">
                            </div>
                            <div class="form-group" style="margin-bottom:12px;">
                                <label style="font-size:0.8rem;">Take-Profit Price (USDT)</label>
                                <input type="number" id="take-profit-price" placeholder="e.g. 90000" oninput="updateRiskCalc()">
                            </div>
                            <div id="risk-summary">
                                <div class="risk-row"><span class="risk-label">Entry Price</span><span class="risk-value" id="rk-entry">--</span></div>
                                <div class="risk-row"><span class="risk-label">Stop-Loss</span><span class="risk-value rr-bad" id="rk-sl">--</span></div>
                                <div class="risk-row"><span class="risk-label">Take-Profit</span><span class="risk-value rr-good" id="rk-tp">--</span></div>
                                <div class="risk-row"><span class="risk-label">Max Loss</span><span class="risk-value rr-bad" id="rk-loss">--</span></div>
                                <div class="risk-row"><span class="risk-label">Max Gain</span><span class="risk-value rr-good" id="rk-gain">--</span></div>
                                <div class="risk-row"><span class="risk-label">R:R Ratio</span><span class="risk-value" id="rk-rr">--</span></div>
                            </div>
                        </div>
"""
if 'risk-calc-section' not in content:
    content = content.replace('<button id="execute-trade-btn"', risk_calc_html + '\n                    <button id="execute-trade-btn"')

# ============================================================
# PHASE 2+4+5 JAVASCRIPT
# ============================================================
new_frontend_js = """
        // ===== PHASE 2: Technical Indicators =====
        let currentDataFileForIndicators = null;
        async function refreshIndicators() {
            if (!currentDataFileForIndicators) return;
            try {
                const res = await axios.get(`/api/indicators?file_path=${encodeURIComponent(currentDataFileForIndicators)}`);
                if (!res.data.success) return;
                const ind = res.data.indicators;
                const overall = res.data.overall;
                
                const setInd = (id, valId, sigId, val, sig) => {
                    const ve = document.getElementById(valId), se = document.getElementById(sigId);
                    if (ve) ve.textContent = val;
                    if (se) { se.textContent = sig; se.className = `ind-badge sig-${sig}`; }
                };
                
                if (ind.RSI_14)     setInd('rsi',  'ind-rsi',  'ind-rsi-sig',  ind.RSI_14.value, ind.RSI_14.signal);
                if (ind.MACD)       setInd('macd', 'ind-macd', 'ind-macd-sig', ind.MACD.value,   ind.MACD.signal);
                if (ind.Bollinger)  setInd('bb',   'ind-bb',   'ind-bb-sig',   ind.Bollinger.value + '%', ind.Bollinger.signal);
                if (ind.SMA_20_50)  setInd('sma',  'ind-sma',  'ind-sma-sig',  `${ind.SMA_20_50.value_20} / ${ind.SMA_20_50.value_50}`, ind.SMA_20_50.signal);
                
                const oe = document.getElementById('ind-overall');
                if (oe) { oe.textContent = overall; oe.className = `ind-badge sig-${overall}`; oe.style.fontSize='1rem'; oe.style.padding='6px 18px'; }
                
                const lpe = document.getElementById('ind-last-price');
                if (lpe) lpe.textContent = `Last: $${res.data.last_price.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})}`;
                
                document.getElementById('indicator-panel').style.display = 'block';
            } catch(e) { console.error('Indicator error:', e); }
        }

        // ===== PHASE 4: Risk Calculator =====
        let _entryPrice = null;
        function updateRiskCalc() {
            const ep = _entryPrice || _lastTickerPrice;
            if (!ep) return;
            const sl = parseFloat(document.getElementById('stop-loss-price').value);
            const tp = parseFloat(document.getElementById('take-profit-price').value);
            const amt = parseFloat(document.getElementById('trade-amount')?.value) || 1000;
            
            const set = (id, val) => { const e = document.getElementById(id); if(e) e.textContent = val; };
            set('rk-entry', '$' + ep.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}));
            set('rk-sl',  sl ? '$' + sl.toLocaleString() : '--');
            set('rk-tp',  tp ? '$' + tp.toLocaleString() : '--');
            
            if (sl && tp && ep) {
                const maxLoss = Math.abs((ep - sl) / ep) * amt;
                const maxGain = Math.abs((tp - ep) / ep) * amt;
                const rr = maxLoss > 0 ? (maxGain / maxLoss).toFixed(2) : '--';
                set('rk-loss', '-$' + maxLoss.toFixed(2));
                set('rk-gain', '+$' + maxGain.toFixed(2));
                const rre = document.getElementById('rk-rr');
                if (rre) {
                    rre.textContent = rr !== '--' ? `1 : ${rr}` : '--';
                    rre.className = 'risk-value ' + (rr !== '--' && parseFloat(rr) >= 1.5 ? 'rr-good' : 'rr-bad');
                }
            }
        }

        // ===== PHASE 5: Market Overview Grid =====
        const MARKET_COINS = ['BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'];
        let _marketFetchTimer = null;
        const _sparklineHistory = {};

        async function fetchMarketOverview() {
            for (const sym of MARKET_COINS) {
                try {
                    const res = await axios.get(`/api/binance/ticker?symbol=${sym}`);
                    if (!res.data.success) continue;
                    const d = res.data;
                    const priceEl  = document.getElementById(`mc-price-${sym}`);
                    const changeEl = document.getElementById(`mc-change-${sym}`);
                    if (priceEl)  priceEl.textContent  = '$' + d.price.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
                    if (changeEl) {
                        const c = d.change_pct;
                        changeEl.textContent = (c >= 0 ? '+' : '') + c.toFixed(2) + '%';
                        changeEl.style.background = c >= 0 ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)';
                        changeEl.style.color = c >= 0 ? '#10B981' : '#EF4444';
                        changeEl.style.border = c >= 0 ? '1px solid rgba(16,185,129,0.3)' : '1px solid rgba(239,68,68,0.3)';
                    }
                    // Update sparkline history
                    if (!_sparklineHistory[sym]) _sparklineHistory[sym] = [];
                    _sparklineHistory[sym].push(d.price);
                    if (_sparklineHistory[sym].length > 20) _sparklineHistory[sym].shift();
                    drawSparkline(sym, _sparklineHistory[sym], d.change_pct >= 0);
                } catch(e) { /* skip */ }
            }
        }

        function drawSparkline(sym, prices, isUp) {
            const el = document.getElementById(`mc-spark-${sym}`);
            if (!el || prices.length < 2) return;
            const color = isUp ? '#10B981' : '#EF4444';
            Plotly.newPlot(el, [{
                y: prices, type: 'scatter', mode: 'lines',
                line: { color, width: 1.5, shape: 'spline' },
                fill: 'tozeroy', fillcolor: isUp ? 'rgba(16,185,129,0.08)' : 'rgba(239,68,68,0.08)'
            }], {
                paper_bgcolor:'transparent', plot_bgcolor:'transparent',
                margin:{t:0,b:0,l:0,r:0}, xaxis:{visible:false}, yaxis:{visible:false},
                showlegend:false
            }, {displayModeBar:false, staticPlot:true});
        }

        function selectMarketCoin(sym) {
            // Highlight selected
            document.querySelectorAll('.market-card').forEach(c => c.style.borderColor = '');
            const card = document.getElementById(`mc-${sym}`);
            if (card) card.style.borderColor = 'rgba(59,130,246,0.6)';
            // Switch ticker to this coin
            const symLbl = document.getElementById('ticker-symbol-label');
            if (symLbl) symLbl.textContent = sym.replace('USDT','/USDT');
            // If live source, update dropdown
            const symSel = document.getElementById('live-symbol');
            if (symSel) symSel.value = sym;
            fetchLiveTicker();
        }
"""

# Inject before DOMContentLoaded
dom_marker = "document.addEventListener('DOMContentLoaded'"
if dom_marker in content and 'refreshIndicators' not in content:
    content = content.replace(dom_marker, new_frontend_js + "\n        " + dom_marker)

# ============================================================
# Wire up new JS functions to DOMContentLoaded
# ============================================================
# After startLiveClock(); add market overview fetch + interval
old_dcl_start = "document.addEventListener('DOMContentLoaded', async function() {\n            startLiveClock();"
new_dcl_start = """document.addEventListener('DOMContentLoaded', async function() {
            startLiveClock();
            fetchMarketOverview();
            setInterval(fetchMarketOverview, 30000); // Market grid updates every 30s"""
if old_dcl_start in content:
    content = content.replace(old_dcl_start, new_dcl_start, 1)

# Wire indicator refresh when data is loaded
# After currentDataFile is set show the indicator panel
old_set_file = "currentDataFile = response.data.file_path;"
new_set_file = """currentDataFile = response.data.file_path;
                    currentDataFileForIndicators = response.data.file_path;
                    refreshIndicators();"""
if old_set_file in content and 'currentDataFileForIndicators' not in content:
    content = content.replace(old_set_file, new_set_file, 1)

# Show risk calc section when trading section is visible
old_show_trading = "document.getElementById('trading-section').style.display = 'block';"
new_show_trading = """document.getElementById('trading-section').style.display = 'block';
                const rcs = document.getElementById('risk-calc-section');
                if (rcs) rcs.style.display = 'block';
                _entryPrice = _lastTickerPrice;
                updateRiskCalc();"""
if old_show_trading in content and '_entryPrice' not in content:
    content = content.replace(old_show_trading, new_show_trading, 1)

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Phase 2-5 frontend done.")
