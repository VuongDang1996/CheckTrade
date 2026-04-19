with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the line with DOMContentLoaded that calls initializeApp
insert_before = None
for i, line in enumerate(lines):
    if "document.addEventListener('DOMContentLoaded', function() {" in line and i > 1400:
        insert_before = i
        break

if insert_before is None:
    print("ERROR: Could not find DOMContentLoaded marker")
    exit(1)

print(f"Inserting Phase 6-10 JS before line {insert_before + 1}")

phase6_10_js = r"""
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
            const wins  = _winRateHistory.filter(x => x === 'w').length;
            const total = _winRateHistory.length;
            const pct   = total > 0 ? Math.round((wins / total) * 100) : 0;
            const pctEl = document.getElementById('win-rate-pct');
            const trEl  = document.getElementById('win-rate-trades');
            const histEl = document.getElementById('win-history');
            if (pctEl)  { pctEl.textContent = pct + '%'; pctEl.style.color = pct >= 50 ? 'var(--neon-green)' : 'var(--neon-red)'; }
            if (trEl)   trEl.textContent = `${wins}W / ${total - wins}L (${total} trades)`;
            if (histEl) histEl.innerHTML = _winRateHistory.slice(-10).map(x => `<div class="win-dot ${x}"></div>`).join('');
            const ringEl = document.getElementById('win-rate-ring-container');
            if (ringEl && total > 0) {
                Plotly.newPlot(ringEl, [{type:'pie',values:[pct,100-pct],hole:0.65,marker:{colors:[pct>=50?'#10B981':'#EF4444','rgba(255,255,255,0.05)']},textinfo:'none',hoverinfo:'none'}],
                    {paper_bgcolor:'transparent',plot_bgcolor:'transparent',margin:{t:0,b:0,l:0,r:0},showlegend:false},{displayModeBar:false,staticPlot:true});
            }
        }

        // ================================================================
        // PHASE 7.1: Price Alert System
        // ================================================================
        let _alerts = JSON.parse(localStorage.getItem('kronos_alerts') || '[]');
        function addAlert() {
            const coin  = document.getElementById('alert-coin').value;
            const price = parseFloat(document.getElementById('alert-price').value);
            const dir   = document.getElementById('alert-dir').value;
            if (!price || isNaN(price)) { toast('warning','Invalid Price','Enter a valid price.'); return; }
            _alerts.push({ id: Date.now(), coin, price, dir, triggered: false });
            localStorage.setItem('kronos_alerts', JSON.stringify(_alerts));
            document.getElementById('alert-price').value = '';
            renderAlerts();
            toast('success','Alert Set',`${coin.replace('USDT','')} ${dir} $${price.toLocaleString()}`);
        }
        function removeAlert(id) {
            _alerts = _alerts.filter(a => a.id !== id);
            localStorage.setItem('kronos_alerts', JSON.stringify(_alerts));
            renderAlerts();
        }
        function renderAlerts() {
            const el = document.getElementById('alerts-list');
            if (!el) return;
            if (!_alerts.length) { el.innerHTML='<div style="font-size:0.8rem;color:var(--text-secondary);">No alerts set.</div>'; return; }
            el.innerHTML = _alerts.map(a => `<div class="alert-item"><span class="a-coin">${a.coin.replace('USDT','')}</span><span class="a-dir">${a.dir==='above'?'&#8593;':'&#8595;'}</span><span class="a-price">$${Number(a.price).toLocaleString()}</span>${a.triggered?'<span style="color:var(--neon-orange);font-size:0.7rem;margin:0 4px;">HIT</span>':''}<span class="a-del" onclick="removeAlert(${a.id})">&#10005;</span></div>`).join('');
        }
        function checkAlerts(symbol, currentPrice) {
            let changed = false;
            _alerts.forEach(a => {
                if (a.triggered || a.coin !== symbol) return;
                if ((a.dir==='above'&&currentPrice>=a.price)||(a.dir==='below'&&currentPrice<=a.price)) {
                    a.triggered = true; changed = true;
                    toast('warning','\uD83D\uDD14 Alert Triggered!',`${a.coin.replace('USDT','')} is ${a.dir} $${a.price.toLocaleString()}`);
                    try { const c=new AudioContext(),o=c.createOscillator(); o.connect(c.destination); o.frequency.value=880; o.start(); o.stop(c.currentTime+0.2); } catch(e){}
                }
            });
            if (changed) { localStorage.setItem('kronos_alerts', JSON.stringify(_alerts)); renderAlerts(); }
        }
        renderAlerts();

        // ================================================================
        // PHASE 7.2: Auto-Refresh
        // ================================================================
        let _autoRefreshTimer = null, _autoRefreshCountdown = 0;
        function toggleAutoRefresh() {
            const enabled = document.getElementById('setting-auto-refresh')?.checked;
            enabled ? startAutoRefresh() : stopAutoRefresh();
            toast('info', enabled ? 'Auto-Refresh ON' : 'Auto-Refresh OFF', enabled ? 'Predictions will run automatically.' : 'Stopped.');
        }
        function startAutoRefresh() {
            stopAutoRefresh();
            const mins = parseInt(document.getElementById('setting-refresh-interval')?.value || '60');
            _autoRefreshCountdown = mins * 60;
            _autoRefreshTimer = setInterval(() => {
                _autoRefreshCountdown--;
                const m = Math.floor(_autoRefreshCountdown/60), s = _autoRefreshCountdown % 60;
                const el = document.getElementById('auto-refresh-status');
                if (el) el.textContent = `Next refresh in: ${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
                if (_autoRefreshCountdown <= 0) {
                    _autoRefreshCountdown = mins * 60;
                    const btn = document.getElementById('predict-btn');
                    if (btn && !btn.disabled) { btn.click(); toast('info','Auto-Refresh','Running scheduled prediction...'); }
                }
            }, 1000);
        }
        function stopAutoRefresh() {
            if (_autoRefreshTimer) { clearInterval(_autoRefreshTimer); _autoRefreshTimer = null; }
            const el = document.getElementById('auto-refresh-status'); if (el) el.textContent = '';
        }

        // ================================================================
        // PHASE 8: Export Tools
        // ================================================================
        let _lastPredictionData = null;
        function exportCSV() {
            if (!_lastPredictionData) { toast('warning','No Data','Run a prediction first.'); return; }
            const rows = [['Timestamp','Value','Type']];
            (_lastPredictionData.hist_timestamps||[]).forEach((t,i) => rows.push([t, _lastPredictionData.hist_close?.[i]||'', 'Historical']));
            (_lastPredictionData.pred_timestamps||[]).forEach((t,i) => rows.push([t, _lastPredictionData.pred_close?.[i]||'', 'Predicted']));
            const csv = rows.map(r=>r.join(',')).join('\n');
            const a = document.createElement('a');
            a.href = URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
            const sym = (document.getElementById('live-symbol')?.value||'BTC').replace('USDT','');
            a.download = `kronos_${sym}_${new Date().toISOString().split('T')[0]}.csv`;
            a.click(); toast('success','CSV Exported', a.download);
        }
        function exportChartPNG() {
            const el = document.getElementById('chart');
            if (!el||!el.data?.length) { toast('warning','No Chart','Load data first.'); return; }
            const sym = (document.getElementById('live-symbol')?.value||'BTC').replace('USDT','');
            Plotly.downloadImage(el,{format:'png',width:1600,height:800,filename:`kronos_chart_${sym}_${new Date().toISOString().split('T')[0]}`});
            toast('success','Chart Saved','High-res PNG downloaded.');
        }
        function copyReport() {
            const g = id => document.getElementById(id)?.textContent || '--';
            const report = `## Kronos AI — ${g('ticker-symbol-label')} (${new Date().toLocaleDateString()})\n\n**Price:** ${g('ticker-price')}  **Signal:** ${g('ind-overall')}\n\n### Indicators\n- RSI: ${g('ind-rsi')}\n- MACD: ${g('ind-macd')}\n\n**Fear & Greed:** ${g('fg-value')}/100 (${g('fg-class')})\n\n*Kronos AI Trading Dashboard*`;
            navigator.clipboard.writeText(report).then(() => toast('success','Report Copied','Analysis in clipboard.'));
        }

        // ================================================================
        // PHASE 9.1: Fear & Greed Index
        // ================================================================
        async function fetchFearGreed() {
            try {
                const res = await axios.get('/api/fear-greed');
                if (!res.data.success) return;
                const val = res.data.value, cls = res.data.classification;
                const color = val>=75?'#10B981':val>=50?'#F59E0B':'#EF4444';
                const vEl=document.getElementById('fg-value'), cEl=document.getElementById('fg-class');
                if (vEl) { vEl.textContent=val; vEl.style.color=color; }
                if (cEl)   cEl.textContent=cls;
                const gEl = document.getElementById('fg-gauge');
                if (gEl) Plotly.newPlot(gEl,[{type:'pie',values:[val,100-val],hole:0.65,marker:{colors:[color,'rgba(255,255,255,0.05)']},textinfo:'none',hoverinfo:'none'}],
                    {paper_bgcolor:'transparent',plot_bgcolor:'transparent',margin:{t:0,b:0,l:0,r:0},showlegend:false},{displayModeBar:false,staticPlot:true});
            } catch(e){ console.error('F&G error:',e); }
        }

        // ================================================================
        // PHASE 9.2: Crypto News Feed
        // ================================================================
        let _allNews = [], _newsFilter = 'all';
        async function fetchNews() {
            const el = document.getElementById('news-list');
            try {
                const res = await axios.get('/api/news');
                if (!res.data.success) { if(el) el.innerHTML='<div style="color:var(--text-secondary);font-size:0.85rem;">News unavailable.</div>'; return; }
                _allNews = res.data.news; renderNews();
            } catch(e) { if(el) el.innerHTML='<div style="color:var(--text-secondary);font-size:0.85rem;">News unavailable.</div>'; }
        }
        function filterNews(f) {
            _newsFilter = f;
            renderNews();
        }
        function renderNews() {
            const el = document.getElementById('news-list'); if (!el) return;
            const filtered = _newsFilter==='all' ? _allNews : _allNews.filter(n=>n.sentiment===_newsFilter);
            if (!filtered.length) { el.innerHTML='<div style="color:var(--text-secondary);font-size:0.85rem;">No matching news.</div>'; return; }
            el.innerHTML = filtered.map(n=>`<div class="news-item" onclick="window.open('${n.link}','_blank')"><div class="news-sent ${n.sentiment}"></div><div><div class="news-title">${n.title.replace(/</g,'&lt;')}</div><div class="news-pub">${n.pub?new Date(n.pub).toLocaleDateString():''}</div></div></div>`).join('');
        }

        // ================================================================
        // PHASE 6.3: Candlestick Pattern Detection
        // ================================================================
        async function fetchPatterns(filePath) {
            try {
                const res = await axios.get(`/api/patterns?file_path=${encodeURIComponent(filePath)}`);
                if (!res.data.success || !res.data.patterns?.length) return;
                displayPatterns(res.data.patterns);
            } catch(e) { console.error('Pattern error:',e); }
        }
        function displayPatterns(patterns) {
            let pEl = document.getElementById('patterns-summary');
            if (!pEl) {
                pEl = document.createElement('div');
                pEl.id = 'patterns-summary';
                pEl.style.cssText = 'margin-top:15px;padding:14px;background:rgba(0,0,0,0.2);border:1px solid var(--border-color);border-radius:10px;';
                const chartDiv = document.getElementById('chart');
                if (chartDiv?.parentNode) chartDiv.parentNode.insertBefore(pEl, chartDiv.nextSibling);
            }
            pEl.innerHTML = `<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;"><h4 style="margin:0;font-size:0.9rem;">&#x1F56F;&#xFE0F; Detected Patterns (last 50 candles)</h4><span style="font-size:0.75rem;color:var(--text-secondary);">${patterns.length} found</span></div><div style="display:flex;gap:8px;flex-wrap:wrap;">${patterns.slice(-8).map(p=>`<div style="padding:5px 10px;border-radius:20px;font-size:0.75rem;font-weight:600;border:1px solid;${p.bullish===true?'background:rgba(16,185,129,0.1);color:#10B981;border-color:rgba(16,185,129,0.3);':p.bullish===false?'background:rgba(239,68,68,0.1);color:#EF4444;border-color:rgba(239,68,68,0.3);':'background:rgba(148,163,184,0.1);color:#94A3B8;border-color:rgba(148,163,184,0.2);'}" title="${p.description}">${p.pattern}</div>`).join('')}</div>`;
        }

        // ================================================================
        // PHASE 10.1: Settings Panel
        // ================================================================
        function openSettings()  { document.getElementById('settings-drawer')?.classList.add('open'); const o=document.getElementById('settings-overlay'); if(o) o.style.display='block'; }
        function closeSettings() { document.getElementById('settings-drawer')?.classList.remove('open'); const o=document.getElementById('settings-overlay'); if(o) o.style.display='none'; }
        function saveSettings() {
            const s = { predLen:document.getElementById('setting-pred-len')?.value, sampleCount:document.getElementById('setting-sample-count')?.value, autoRefresh:document.getElementById('setting-auto-refresh')?.checked, interval:document.getElementById('setting-refresh-interval')?.value };
            localStorage.setItem('kronos_settings', JSON.stringify(s));
            const pl = document.getElementById('pred-len'); if(pl&&s.predLen) pl.value = s.predLen;
        }
        function loadSettings() {
            const s = JSON.parse(localStorage.getItem('kronos_settings')||'{}');
            if(s.predLen)     { const el=document.getElementById('setting-pred-len');         if(el) el.value=s.predLen; }
            if(s.sampleCount) { const el=document.getElementById('setting-sample-count');     if(el) el.value=s.sampleCount; }
            if(s.interval)    { const el=document.getElementById('setting-refresh-interval'); if(el) el.value=s.interval; }
            if(s.autoRefresh) { const el=document.getElementById('setting-auto-refresh');     if(el&&s.autoRefresh===true) { el.checked=true; startAutoRefresh(); } }
            const pl = document.getElementById('pred-len'); if(pl&&s.predLen) pl.value=s.predLen;
        }

        // ================================================================
        // PHASE 10.3: Keyboard Shortcuts
        // ================================================================
        document.addEventListener('keydown', (e) => {
            if (['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName)) return;
            switch(e.key.toLowerCase()) {
                case 'p': document.getElementById('predict-btn')?.click(); break;
                case 'j': if(typeof jumpToLatest==='function') jumpToLatest(); break;
                case 'r': if(typeof refreshIndicators==='function') refreshIndicators(); break;
                case 'e': exportCSV(); break;
                case 's': openSettings(); break;
                case '?': { const m=document.getElementById('shortcuts-modal'); if(m) m.style.display=m.style.display==='flex'?'none':'flex'; break; }
            }
        });

        // Wire alert checking into ticker updates
        const _origFLT2 = fetchLiveTicker;
        async function fetchLiveTicker() {
            await _origFLT2.apply(this, arguments);
            if (_lastTickerPrice) {
                const symEl = document.getElementById('ticker-symbol-label');
                const rawSym = symEl ? symEl.textContent.replace('/','').replace(/ /g,'') : 'BTCUSDT';
                const sym = rawSym.endsWith('USDT') ? rawSym : rawSym + 'USDT';
                checkAlerts(sym, _lastTickerPrice);
            }
        }

"""

new_lines = phase6_10_js.split('\n')
new_lines = [l + '\n' for l in new_lines]
lines = lines[:insert_before] + new_lines + lines[insert_before:]

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print(f"Done. Injected {len(new_lines)} lines before line {insert_before+1}.")
print(f"Total lines: {len(lines)}")
