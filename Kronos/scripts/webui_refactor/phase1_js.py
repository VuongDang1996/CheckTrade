import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================
# NEW JS — inject before </script> closing or before DOMContentLoaded
# ============================================================
new_js = """
        // ===== LIVE CLOCK =====
        function startLiveClock() {
            const el = document.getElementById('live-clock');
            if (!el) return;
            function tick() {
                const now = new Date();
                el.textContent = now.toLocaleString('en-GB', {
                    day:'2-digit', month:'2-digit', year:'numeric',
                    hour:'2-digit', minute:'2-digit', second:'2-digit'
                });
            }
            tick();
            setInterval(tick, 1000);
        }

        // ===== TOAST SYSTEM =====
        let _toastPrev = null;
        function toast(type, title, msg) {
            const icons = { success:'✅', error:'❌', warning:'⚠️', info:'ℹ️' };
            const container = document.getElementById('toast-container');
            if (!container) { console.log(type, title, msg); return; }
            const t = document.createElement('div');
            t.className = `toast ${type}`;
            t.innerHTML = `
                <div class="toast-icon">${icons[type]||'📢'}</div>
                <div class="toast-body">
                    <div class="toast-title">${title}</div>
                    ${msg ? `<div class="toast-msg">${msg}</div>` : ''}
                </div>
                <div class="toast-close" onclick="this.parentElement.remove()">✕</div>
                <div class="toast-progress"></div>
            `;
            container.appendChild(t);
            setTimeout(() => {
                t.classList.add('hide');
                setTimeout(() => t.remove(), 300);
            }, 4000);
        }

        // Override showStatus to also fire a toast
        const _origShowStatus = showStatus;
        function showStatus(type, message) {
            _origShowStatus(type, message);
            const titleMap = { success:'Success', error:'Error', warning:'Warning', info:'Info' };
            toast(type, titleMap[type] || 'Notice', message);
        }

        // ===== ENHANCED TICKER with animations + symbol-aware =====
        let _lastTickerPrice = null;
        async function fetchLiveTicker() {
            try {
                const sourceEl = document.getElementById('data-source-type');
                const symEl    = document.getElementById('live-symbol');
                const symbol   = (sourceEl && sourceEl.value === 'live' && symEl) ? symEl.value : 'BTCUSDT';
                const displaySymbol = symbol.replace('USDT', '/USDT');
                
                const el = document.getElementById('ticker-symbol-label');
                if (el) el.textContent = displaySymbol;
                
                const response = await axios.get(`/api/binance/ticker?symbol=${symbol}`);
                if (!response.data.success) return;
                const d = response.data;

                // Price flash animation
                const priceEl = document.getElementById('ticker-price');
                if (priceEl) {
                    const newPrice = d.price;
                    const fmt = newPrice.toLocaleString('en-US', {minimumFractionDigits:2, maximumFractionDigits:2});
                    priceEl.textContent = '$' + fmt;
                    if (_lastTickerPrice !== null) {
                        priceEl.classList.remove('ticker-flash-green','ticker-flash-red');
                        void priceEl.offsetWidth; // reflow
                        priceEl.classList.add(newPrice >= _lastTickerPrice ? 'ticker-flash-green' : 'ticker-flash-red');
                    }
                    _lastTickerPrice = newPrice;
                }
                
                const changeEl = document.getElementById('ticker-change');
                if (changeEl) {
                    const c = d.change_pct;
                    changeEl.textContent = (c > 0 ? '+' : '') + c.toFixed(2) + '%';
                    changeEl.style.color = c >= 0 ? 'var(--neon-green)' : 'var(--neon-red)';
                    changeEl.style.background = c >= 0 ? 'rgba(16,185,129,0.1)' : 'rgba(239,68,68,0.1)';
                    changeEl.style.border = c >= 0 ? '1px solid rgba(16,185,129,0.3)' : '1px solid rgba(239,68,68,0.3)';
                }

                const setEl = (id, val) => { const e = document.getElementById(id); if(e) e.textContent = val; };
                setEl('ticker-high', d.high.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}));
                setEl('ticker-low',  d.low.toLocaleString('en-US', {minimumFractionDigits:2,maximumFractionDigits:2}));
                setEl('ticker-vol',  d.volume.toLocaleString('en-US',{maximumFractionDigits:0}));
                setEl('ticker-time', new Date().toLocaleTimeString('en-GB'));
            } catch(e) { console.error('Ticker error:', e); }
        }

        // ===== DUAL DATE PICKER LOGIC =====
        function updateSliderFromDate() {
            if (!sliderData) return;
            const startStr = document.getElementById('exact-start-date').value;
            if (!startStr) return;
            const startDate = new Date(startStr + 'T00:00:00');
            // End = start + 520 hours
            const endDate = new Date(startDate.getTime() + 520 * 60 * 60 * 1000);
            syncDatePickers(startDate, endDate);
            applyDatesToSlider(startDate);
        }

        function updateSliderFromEndDate() {
            if (!sliderData) return;
            const endStr = document.getElementById('exact-end-date').value;
            if (!endStr) return;
            const endDate = new Date(endStr + 'T00:00:00');
            const startDate = new Date(endDate.getTime() - 520 * 60 * 60 * 1000);
            const yyyy = startDate.getFullYear();
            const mm   = String(startDate.getMonth()+1).padStart(2,'0');
            const dd   = String(startDate.getDate()).padStart(2,'0');
            document.getElementById('exact-start-date').value = `${yyyy}-${mm}-${dd}`;
            syncDatePickers(startDate, endDate);
            applyDatesToSlider(startDate);
        }

        function syncDatePickers(startDate, endDate) {
            const fmt = d => {
                const y = d.getFullYear(), m = String(d.getMonth()+1).padStart(2,'0'), day = String(d.getDate()).padStart(2,'0');
                return `${day}/${m}/${y}`;
            };
            const startEl = document.getElementById('window-start');
            const endEl   = document.getElementById('window-end');
            if (startEl) startEl.textContent = fmt(startDate);
            if (endEl)   endEl.textContent   = fmt(endDate);

            // Set end date picker
            const endInput = document.getElementById('exact-end-date');
            if (endInput) {
                const y = endDate.getFullYear(), m = String(endDate.getMonth()+1).padStart(2,'0'), d = String(endDate.getDate()).padStart(2,'0');
                endInput.value = `${y}-${m}-${d}`;
            }
        }

        function applyDatesToSlider(startDate) {
            if (!sliderData) return;
            const totalTime = sliderData.endDate.getTime() - sliderData.startDate.getTime();
            const diff = startDate.getTime() - sliderData.startDate.getTime();
            let pct = diff / totalTime;
            const winPct = 520 / sliderData.totalRows;
            if (pct < 0) pct = 0;
            if (pct + winPct > 1) pct = 1 - winPct;
            updateStartHandle(pct);
        }

        function jumpToLatest() {
            if (!sliderData) { toast('warning','No Data','Load data first before jumping to latest.'); return; }
            const endDate   = new Date(sliderData.endDate);
            const startDate = new Date(endDate.getTime() - 520 * 60 * 60 * 1000);
            const fmt = d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
            document.getElementById('exact-start-date').value = fmt(startDate);
            syncDatePickers(startDate, endDate);
            applyDatesToSlider(startDate);
            toast('success','Jumped to Latest','Window is now set to the most recent 520 hours.');
        }

        // Override initializeTimeWindowSlider to also set dual pickers
        const _origInitTW = typeof initializeTimeWindowSlider === 'function' ? initializeTimeWindowSlider : null;
        function initializeTimeWindowSlider(dataInfo) {
            sliderData = {
                startDate: new Date(dataInfo.start_date),
                endDate:   new Date(dataInfo.end_date),
                totalRows: dataInfo.rows,
                timeframe: dataInfo.timeframe
            };
            const minEl = document.getElementById('min-label');
            const maxEl = document.getElementById('max-label');
            if (minEl) minEl.textContent = dataInfo.start_date.split('T')[0];
            if (maxEl) maxEl.textContent = dataInfo.end_date.split('T')[0];
            // Default to latest window
            jumpToLatest();
        }
"""

# Find the spot right before DOMContentLoaded to inject our functions
insert_marker = "document.addEventListener('DOMContentLoaded'"
if insert_marker in content:
    content = content.replace(insert_marker, new_js + "\n        " + insert_marker)

# Remove duplicate fetchLiveTicker definitions if any
# Keep only the new one above - remove old ones that lack animations
old_ticker_fn = """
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
        }"""
if old_ticker_fn in content:
    content = content.replace(old_ticker_fn, '// fetchLiveTicker now defined above with animations')

# Replace old updateSliderFromDate if present to avoid duplicates
old_usd_fn = """
        // Update slider based on Exact Date input
        function updateSliderFromDate() {"""
if old_usd_fn in content:
    # find and remove until matching closing brace
    start_idx = content.find(old_usd_fn)
    # find the next 'function' or a safe end marker after it
    end_marker = '\n        // Update slider based on input fields'
    end_idx = content.find(end_marker, start_idx)
    if end_idx > start_idx:
        content = content[:start_idx] + content[end_idx:]

# Also remove duplicated jumpToLatest if any
# Start clock on DOMContentLoaded
old_dcl = "document.addEventListener('DOMContentLoaded', async function() {"
new_dcl = "document.addEventListener('DOMContentLoaded', async function() {\n            startLiveClock();"
if old_dcl in content:
    content = content.replace(old_dcl, new_dcl, 1)

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Phase 1 JS done.")
