import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

new_js = """
        // ================================================================
        // PHASE 6.2: Win Rate Tracker
        // ================================================================
        let _winRateHistory = JSON.parse(localStorage.getItem('kronos_win_history') || '[]');
        function recordPredictionResult(predictedUp, actualUp) {
            const correct = (predictedUp === actualUp);
            _winRateHistory.push(correct ? 'w' : 'l');
            if (_winRateHistory.length > 20) _winRateHistory.shift();
            localStorage.setItem('kronos_win_history', JSON.stringify(_winRateHistory));
            updateWinRateDisplay();
        }
        function updateWinRateDisplay() {
            const wins = _winRateHistory.filter(x => x === 'w').length;
            const total = _winRateHistory.length;
            const pct = total > 0 ? Math.round((wins / total) * 100) : 0;
            const pctEl = document.getElementById('win-rate-pct');
            const trEl  = document.getElementById('win-rate-trades');
            const histEl = document.getElementById('win-history');
            if (pctEl)  pctEl.textContent = pct + '%';
            if (pctEl)  pctEl.style.color = pct >= 50 ? 'var(--neon-green)' : 'var(--neon-red)';
            if (trEl)   trEl.textContent = `${wins}W / ${total - wins}L (${total} trades)`;
            if (histEl) histEl.innerHTML = _winRateHistory.slice(-10).map(x => `<div class="win-dot ${x}"></div>`).join('');
            // Draw gauge ring
            const ringEl = document.getElementById('win-rate-ring-container');
            if (ringEl && total > 0) {
                Plotly.newPlot(ringEl, [{
                    type: 'pie', values: [pct, 100 - pct], hole: 0.65,
                    marker: { colors: [pct >= 50 ? '#10B981' : '#EF4444', 'rgba(255,255,255,0.05)'] },
                    textinfo: 'none', hoverinfo: 'none'
                }], {
                    paper_bgcolor: 'transparent', plot_bgcolor: 'transparent',
                    margin: {t:0,b:0,l:0,r:0}, showlegend: false
                }, { displayModeBar: false, staticPlot: true });
            }
        }
        // Initialize on load
        updateWinRateDisplay();

        // ================================================================
        // PHASE 7.1: Price Alert System
        // ================================================================
        let _alerts = JSON.parse(localStorage.getItem('kronos_alerts') || '[]');
        let _alertPrices = {}; // latest price per symbol

        function addAlert() {
            const coin  = document.getElementById('alert-coin').value;
            const price = parseFloat(document.getElementById('alert-price').value);
            const dir   = document.getElementById('alert-dir').value;
            if (!price || isNaN(price)) { toast('warning', 'Invalid Price', 'Enter a valid price for the alert.'); return; }
            _alerts.push({ id: Date.now(), coin, price, dir, triggered: false });
            localStorage.setItem('kronos_alerts', JSON.stringify(_alerts));
            document.getElementById('alert-price').value = '';
            renderAlerts();
            toast('success', 'Alert Set', `Alert: ${coin.replace('USDT','')} ${dir} $${price.toLocaleString()}`);
        }

        function removeAlert(id) {
            _alerts = _alerts.filter(a => a.id !== id);
            localStorage.setItem('kronos_alerts', JSON.stringify(_alerts));
            renderAlerts();
        }

        function renderAlerts() {
            const el = document.getElementById('alerts-list');
            if (!el) return;
            if (_alerts.length === 0) { el.innerHTML = '<div style="font-size:0.8rem;color:var(--text-secondary);">No alerts set. Add one above.</div>'; return; }
            el.innerHTML = _alerts.map(a => `
                <div class="alert-item">
                    <span class="a-coin">${a.coin.replace('USDT','')}</span>
                    <span class="a-dir">${a.dir === 'above' ? '↑ Above' : '↓ Below'}</span>
                    <span class="a-price">$${Number(a.price).toLocaleString()}</span>
                    <span class="a-del" onclick="removeAlert(${a.id})">✕</span>
                </div>
            `).join('');
        }

        function checkAlerts(symbol, currentPrice) {
            _alertPrices[symbol] = currentPrice;
            _alerts.forEach(a => {
                if (a.triggered || a.coin !== symbol) return;
                const triggered = (a.dir === 'above' && currentPrice >= a.price) || (a.dir === 'below' && currentPrice <= a.price);
                if (triggered) {
                    a.triggered = true;
                    toast('warning', `🔔 Alert Triggered!`, `${a.coin.replace('USDT','')} is now ${a.dir} $${a.price.toLocaleString()} (current: $${currentPrice.toLocaleString()})`);
                    // Play beep
                    try {
                        const ctx = new AudioContext();
                        const osc = ctx.createOscillator();
                        osc.connect(ctx.destination);
                        osc.frequency.value = 880;
                        osc.start(); osc.stop(ctx.currentTime + 0.2);
                    } catch(e) {}
                    localStorage.setItem('kronos_alerts', JSON.stringify(_alerts));
                }
            });
        }
        renderAlerts();

        // ================================================================
        // PHASE 7.2: Auto-Refresh Predictions
        // ================================================================
        let _autoRefreshTimer = null;
        let _autoRefreshCountdown = 0;
        function toggleAutoRefresh() {
            const enabled = document.getElementById('setting-auto-refresh')?.checked;
            if (enabled) {
                startAutoRefresh();
                toast('info', 'Auto-Refresh ON', 'Predictions will re-run automatically.');
            } else {
                stopAutoRefresh();
                toast('info', 'Auto-Refresh OFF', 'Stopped automatic prediction refresh.');
            }
        }
        function startAutoRefresh() {
            const intervalMins = parseInt(document.getElementById('setting-refresh-interval')?.value || '60');
            _autoRefreshCountdown = intervalMins * 60;
            _autoRefreshTimer = setInterval(() => {
                _autoRefreshCountdown--;
                const mins = Math.floor(_autoRefreshCountdown / 60);
                const secs = _autoRefreshCountdown % 60;
                const statusEl = document.getElementById('auto-refresh-status');
                if (statusEl) statusEl.textContent = `Next refresh in: ${String(mins).padStart(2,'0')}:${String(secs).padStart(2,'0')}`;
                if (_autoRefreshCountdown <= 0) {
                    _autoRefreshCountdown = intervalMins * 60;
                    const predictBtn = document.getElementById('predict-btn');
                    if (predictBtn && !predictBtn.disabled) { predictBtn.click(); toast('info', 'Auto-Refresh', 'Running scheduled prediction...'); }
                }
            }, 1000);
        }
        function stopAutoRefresh() {
            if (_autoRefreshTimer) { clearInterval(_autoRefreshTimer); _autoRefreshTimer = null; }
            const statusEl = document.getElementById('auto-refresh-status');
            if (statusEl) statusEl.textContent = '';
        }

        // ================================================================
        // PHASE 8: Export Tools
        // ================================================================
        let _lastPredictionData = null; // populated after prediction

        function exportCSV() {
            if (!_lastPredictionData) { toast('warning', 'No Data', 'Run a prediction first.'); return; }
            const rows = [['Timestamp','Predicted_Close','Type']];
            if (_lastPredictionData.hist_timestamps && _lastPredictionData.hist_close) {
                _lastPredictionData.hist_timestamps.forEach((t, i) => rows.push([t, _lastPredictionData.hist_close[i], 'Historical']));
            }
            if (_lastPredictionData.pred_timestamps && _lastPredictionData.pred_close) {
                _lastPredictionData.pred_timestamps.forEach((t, i) => rows.push([t, _lastPredictionData.pred_close[i], 'Predicted']));
            }
            const csv = rows.map(r => r.join(',')).join('\\n');
            const blob = new Blob([csv], { type: 'text/csv' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a'); a.href = url;
            const sym = (document.getElementById('live-symbol')?.value || 'BTC').replace('USDT','');
            a.download = `kronos_prediction_${sym}_${new Date().toISOString().split('T')[0]}.csv`;
            a.click(); URL.revokeObjectURL(url);
            toast('success', 'CSV Exported', a.download);
        }

        function exportChartPNG() {
            const chartEl = document.getElementById('chart');
            if (!chartEl || !chartEl.data || chartEl.data.length === 0) { toast('warning', 'No Chart', 'Load data and run a prediction first.'); return; }
            const sym = (document.getElementById('live-symbol')?.value || 'BTC').replace('USDT','');
            Plotly.downloadImage(chartEl, { format: 'png', width: 1600, height: 800, filename: `kronos_chart_${sym}_${new Date().toISOString().split('T')[0]}` });
            toast('success', 'Chart Saved', 'High-res PNG downloaded.');
        }

        function copyReport() {
            const fgVal   = document.getElementById('fg-value')?.textContent || '--';
            const fgClass = document.getElementById('fg-class')?.textContent || '--';
            const overall = document.getElementById('ind-overall')?.textContent || '--';
            const rsi     = document.getElementById('ind-rsi')?.textContent || '--';
            const macd    = document.getElementById('ind-macd')?.textContent || '--';
            const price   = document.getElementById('ticker-price')?.textContent || '--';
            const sym     = document.getElementById('ticker-symbol-label')?.textContent || 'BTC/USDT';
            const date    = new Date().toLocaleDateString();
            const report = `## Kronos AI Analysis — ${sym} (${date})\\n\\n**Live Price:** ${price}\\n**Overall Signal:** ${overall}\\n\\n### Technical Indicators\\n- RSI (14): ${rsi}\\n- MACD: ${macd}\\n\\n### Market Sentiment\\n- Fear & Greed: ${fgVal}/100 (${fgClass})\\n\\n*Generated by Kronos AI Trading Dashboard*`;
            navigator.clipboard.writeText(report).then(() => toast('success', 'Report Copied', 'Analysis summary is in your clipboard.'));
        }

        // Show export bar after prediction
        const _origDisplayResults = typeof displayPredictionResults === 'function' ? displayPredictionResults : null;

        // ================================================================
        // PHASE 9.1: Fear & Greed Index
        // ================================================================
        async function fetchFearGreed() {
            try {
                const res = await axios.get('/api/fear-greed');
                if (!res.data.success) return;
                const val = res.data.value;
                const cls = res.data.classification;
                const el  = document.getElementById('fg-value');
                const clEl = document.getElementById('fg-class');
                if (el)   el.textContent  = val;
                if (clEl) clEl.textContent = cls;
                // Color based on value
                let color = '#EF4444';
                if (val >= 75) color = '#10B981';
                else if (val >= 50) color = '#F59E0B';
                else if (val >= 25) color = '#F59E0B';
                if (el) el.style.color = color;
                // Draw small gauge
                const gaugeEl = document.getElementById('fg-gauge');
                if (gaugeEl) {
                    Plotly.newPlot(gaugeEl, [{
                        type: 'pie', values: [val, 100 - val], hole: 0.65,
                        marker: { colors: [color, 'rgba(255,255,255,0.05)'] },
                        textinfo: 'none', hoverinfo: 'none'
                    }], {
                        paper_bgcolor: 'transparent', plot_bgcolor: 'transparent',
                        margin: {t:0,b:0,l:0,r:0}, showlegend: false
                    }, { displayModeBar: false, staticPlot: true });
                }
            } catch(e) { console.error('Fear & Greed error:', e); }
        }

        // ================================================================
        // PHASE 9.2: Crypto News Feed
        // ================================================================
        let _allNews = [];
        let _newsFilter = 'all';

        async function fetchNews() {
            const listEl = document.getElementById('news-list');
            try {
                const res = await axios.get('/api/news');
                if (!res.data.success) { if (listEl) listEl.innerHTML = '<div style="color:var(--text-secondary);font-size:0.85rem;">News unavailable.</div>'; return; }
                _allNews = res.data.news;
                renderNews();
            } catch(e) {
                if (listEl) listEl.innerHTML = '<div style="color:var(--text-secondary);font-size:0.85rem;">Could not load news.</div>';
            }
        }

        function filterNews(f) {
            _newsFilter = f;
            ['all','bull','bear'].forEach(id => {
                const b = document.getElementById(`news-${id}`);
                if (b) b.style.background = id === (f === 'bullish' ? 'bull' : f === 'bearish' ? 'bear' : 'all') ? 'rgba(59,130,246,0.2)' : '';
            });
            renderNews();
        }

        function renderNews() {
            const listEl = document.getElementById('news-list');
            if (!listEl) return;
            const filtered = _newsFilter === 'all' ? _allNews : _allNews.filter(n => n.sentiment === _newsFilter);
            if (filtered.length === 0) { listEl.innerHTML = '<div style="color:var(--text-secondary);font-size:0.85rem;">No news matching filter.</div>'; return; }
            listEl.innerHTML = filtered.map(n => `
                <div class="news-item" onclick="window.open('${n.link}','_blank')">
                    <div class="news-sent ${n.sentiment}"></div>
                    <div>
                        <div class="news-title">${n.title}</div>
                        <div class="news-pub">${n.pub ? new Date(n.pub).toLocaleDateString() : ''}</div>
                    </div>
                </div>
            `).join('');
        }

        // ================================================================
        // PHASE 6.3: Candlestick Patterns
        // ================================================================
        async function fetchPatterns(filePath) {
            try {
                const res = await axios.get(`/api/patterns?file_path=${encodeURIComponent(filePath)}`);
                if (!res.data.success || !res.data.patterns.length) return;
                displayPatterns(res.data.patterns);
            } catch(e) { console.error('Pattern error:', e); }
        }

        function displayPatterns(patterns) {
            // Find or create patterns summary
            let pEl = document.getElementById('patterns-summary');
            if (!pEl) {
                pEl = document.createElement('div');
                pEl.id = 'patterns-summary';
                pEl.style.cssText = 'margin-top:15px;padding:14px;background:rgba(0,0,0,0.2);border:1px solid var(--border-color);border-radius:10px;';
                const chartDiv = document.getElementById('chart');
                if (chartDiv) chartDiv.parentNode.insertBefore(pEl, chartDiv.nextSibling);
            }
            const bullP = patterns.filter(p => p.bullish === true);
            const bearP = patterns.filter(p => p.bullish === false);
            const neutP = patterns.filter(p => p.bullish === null);
            pEl.innerHTML = `
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
                    <h4 style="margin:0;font-size:0.95rem;">🕯️ Detected Patterns (last 50 candles)</h4>
                    <span style="font-size:0.75rem;color:var(--text-secondary);">${patterns.length} patterns</span>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;">
                    ${patterns.slice(-8).map(p => `
                        <div style="padding:5px 10px;border-radius:20px;font-size:0.75rem;font-weight:600;border:1px solid;
                            ${p.bullish === true  ? 'background:rgba(16,185,129,0.1);color:#10B981;border-color:rgba(16,185,129,0.3);' : ''}
                            ${p.bullish === false ? 'background:rgba(239,68,68,0.1);color:#EF4444;border-color:rgba(239,68,68,0.3);' : ''}
                            ${p.bullish === null  ? 'background:rgba(148,163,184,0.1);color:#94A3B8;border-color:rgba(148,163,184,0.2);' : ''}
                        " title="${p.description}">${p.pattern}</div>
                    `).join('')}
                </div>
            `;
        }

        // ================================================================
        // PHASE 10.1: Settings Panel
        // ================================================================
        function openSettings() {
            document.getElementById('settings-drawer').classList.add('open');
            document.getElementById('settings-overlay').style.display = 'block';
        }
        function closeSettings() {
            document.getElementById('settings-drawer').classList.remove('open');
            document.getElementById('settings-overlay').style.display = 'none';
        }
        function saveSettings() {
            const s = {
                predLen:      document.getElementById('setting-pred-len')?.value,
                sampleCount:  document.getElementById('setting-sample-count')?.value,
                autoRefresh:  document.getElementById('setting-auto-refresh')?.checked,
                interval:     document.getElementById('setting-refresh-interval')?.value,
                compactGrid:  document.getElementById('setting-compact-grid')?.checked,
            };
            localStorage.setItem('kronos_settings', JSON.stringify(s));
            // Apply settings immediately
            const predLenEl = document.getElementById('pred-len');
            if (predLenEl && s.predLen) predLenEl.value = s.predLen;
            const sampleEl = document.getElementById('sample-count');
            if (sampleEl && s.sampleCount) sampleEl.value = s.sampleCount;
        }
        function loadSettings() {
            const s = JSON.parse(localStorage.getItem('kronos_settings') || '{}');
            if (s.predLen)     { const el = document.getElementById('setting-pred-len');          if (el) el.value = s.predLen; }
            if (s.sampleCount) { const el = document.getElementById('setting-sample-count');      if (el) el.value = s.sampleCount; }
            if (s.autoRefresh) { const el = document.getElementById('setting-auto-refresh');      if (el) el.checked = s.autoRefresh; if (s.autoRefresh) startAutoRefresh(); }
            if (s.interval)    { const el = document.getElementById('setting-refresh-interval');  if (el) el.value = s.interval; }
        }

        // ================================================================
        // PHASE 10.3: Keyboard Shortcuts
        // ================================================================
        document.addEventListener('keydown', (e) => {
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'SELECT') return;
            switch(e.key.toLowerCase()) {
                case 'p': document.getElementById('predict-btn')?.click(); break;
                case 'j': if (typeof jumpToLatest === 'function') jumpToLatest(); break;
                case 'r': if (typeof refreshIndicators === 'function') refreshIndicators(); break;
                case 'e': exportCSV(); break;
                case 's': openSettings(); break;
                case '?': {
                    const m = document.getElementById('shortcuts-modal');
                    if (m) m.style.display = m.style.display === 'flex' ? 'none' : 'flex';
                    break;
                }
            }
        });

        // Hook into fetchLiveTicker to check alerts
        const _origFetchTicker = fetchLiveTicker;
        async function fetchLiveTicker() {
            await _origFetchTicker.apply(this, arguments);
            // Check alerts for BTC (simplified — checks based on last known price)
            if (_lastTickerPrice) {
                const symEl = document.getElementById('ticker-symbol-label');
                const sym = symEl ? symEl.textContent.replace('/','').replace(' ','') + 'T' : 'BTCUSDT';
                checkAlerts(sym, _lastTickerPrice);
            }
        }
"""

# Inject before the DOMContentLoaded listener
dcl_marker = "        document.addEventListener('DOMContentLoaded', function() {"
if dcl_marker in content and 'Phase 6.2: Win Rate Tracker' not in content:
    content = content.replace(dcl_marker, new_js + '\n        ' + dcl_marker.strip())
    print("Phase 6-10 JS injected.")
else:
    print("JS already present or marker not found.")

# Wire new functions into initializeApp
old_init_end = "            // Check Binance config\n            checkBinanceConfig();\n            \n            console.log('✅ Application initialization completed');"
new_init_end = """            // Check Binance config
            checkBinanceConfig();

            // Phase 9: Intelligence
            fetchFearGreed();
            fetchNews();
            setInterval(fetchFearGreed, 3600000); // hourly
            setInterval(fetchNews, 300000); // every 5 min

            // Phase 10.1: Load saved settings
            loadSettings();
            
            console.log('✅ Application initialization completed');"""
if old_init_end in content:
    content = content.replace(old_init_end, new_init_end)
    print("initializeApp() wired with new functions.")

# Wire export bar + patterns + win rate after data load
old_data_load = "                    currentDataFileForIndicators = response.data.file_path;\n                    setTimeout(() => refreshIndicators(), 500);"
new_data_load = """                    currentDataFileForIndicators = response.data.file_path;
                    setTimeout(() => refreshIndicators(), 500);
                    setTimeout(() => fetchPatterns(response.data.file_path), 800);"""
if old_data_load in content:
    content = content.replace(old_data_load, new_data_load)
    print("Pattern detection wired to data load.")

# Show export bar after prediction
old_pred_success = "                if (response.data.success) {"
export_bar_show = """                if (response.data.success) {
                    // Show export bar (Phase 8)
                    const eb = document.getElementById('export-bar');
                    if (eb) eb.style.display = 'flex';
                    // Store prediction data for export
                    _lastPredictionData = response.data;"""
# Only replace the first occurrence in predict function
if old_pred_success in content and '_lastPredictionData = response.data' not in content:
    content = content.replace(old_pred_success, export_bar_show, 1)
    print("Export bar wired to prediction success.")

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print(f"\nAll Phase 6-10 JS done. Total lines: {content.count(chr(10))}")
