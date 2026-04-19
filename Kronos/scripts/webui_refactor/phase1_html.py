import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================
# 1. INJECT NEW CSS BEFORE </style>
# ============================================================
new_css = """
        /* ===== TOAST NOTIFICATIONS ===== */
        #toast-container {
            position: fixed; top: 20px; right: 20px; z-index: 9999;
            display: flex; flex-direction: column; gap: 10px; pointer-events: none;
        }
        .toast {
            display: flex; align-items: center; gap: 12px;
            background: rgba(21, 26, 34, 0.95);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 12px;
            padding: 14px 18px;
            min-width: 300px; max-width: 420px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.5);
            animation: slideInRight 0.4s cubic-bezier(0.34,1.56,0.64,1) forwards;
            pointer-events: all;
            font-size: 0.9rem; font-weight: 500;
        }
        .toast.hide { animation: slideOutRight 0.3s ease forwards; }
        .toast-icon { font-size: 1.3rem; flex-shrink: 0; }
        .toast-body { flex: 1; }
        .toast-title { font-weight: 700; margin-bottom: 2px; }
        .toast-msg { color: var(--text-secondary); font-size: 0.82rem; }
        .toast-close { cursor: pointer; opacity: 0.5; transition: opacity 0.2s; font-size: 1.1rem; }
        .toast-close:hover { opacity: 1; }
        .toast-progress { height: 3px; border-radius: 0 0 12px 12px;
            position: absolute; bottom: 0; left: 0; border-radius: 0 0 12px 12px;
            animation: toastProgress 4s linear forwards; }
        .toast { position: relative; overflow: hidden; }
        .toast.success { border-color: rgba(16,185,129,0.4); }
        .toast.success .toast-title { color: #10B981; }
        .toast.success .toast-progress { background: #10B981; }
        .toast.error { border-color: rgba(239,68,68,0.4); }
        .toast.error .toast-title { color: #EF4444; }
        .toast.error .toast-progress { background: #EF4444; }
        .toast.warning { border-color: rgba(245,158,11,0.4); }
        .toast.warning .toast-title { color: #F59E0B; }
        .toast.warning .toast-progress { background: #F59E0B; }
        .toast.info { border-color: rgba(59,130,246,0.4); }
        .toast.info .toast-title { color: #3B82F6; }
        .toast.info .toast-progress { background: #3B82F6; }
        @keyframes slideInRight {
            from { transform: translateX(120%); opacity: 0; }
            to   { transform: translateX(0);    opacity: 1; }
        }
        @keyframes slideOutRight {
            from { transform: translateX(0);    opacity: 1; }
            to   { transform: translateX(120%); opacity: 0; }
        }
        @keyframes toastProgress {
            from { width: 100%; } to { width: 0%; }
        }

        /* ===== LIVE TICKER ENHANCEMENTS ===== */
        #live-ticker { transition: box-shadow 0.3s ease; }
        #ticker-price {
            font-size: 1.6rem; font-weight: 700;
            transition: color 0.5s ease;
            font-variant-numeric: tabular-nums;
        }
        .ticker-flash-green { animation: flashGreen 0.8s ease; }
        .ticker-flash-red   { animation: flashRed   0.8s ease; }
        @keyframes flashGreen {
            0%, 100% { color: var(--text-primary); text-shadow: none; }
            50% { color: #10B981; text-shadow: 0 0 20px rgba(16,185,129,0.8); }
        }
        @keyframes flashRed {
            0%, 100% { color: var(--text-primary); text-shadow: none; }
            50% { color: #EF4444; text-shadow: 0 0 20px rgba(239,68,68,0.8); }
        }
        #ticker-symbol { font-size: 0.8rem; color: var(--text-secondary); margin-top: 2px; }
        
        /* ===== MODERN HEADER ===== */
        .header-live { display: flex; align-items: center; justify-content: center; gap: 15px; }
        .header-clock {
            background: rgba(255,255,255,0.04);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 6px 14px;
            font-size: 0.85rem;
            color: var(--text-secondary);
            font-variant-numeric: tabular-nums;
        }
        
        /* ===== MODERN TIME WINDOW ===== */
        .tw-card {
            background: rgba(11,14,20,0.6);
            border: 1px solid rgba(59,130,246,0.15);
            border-radius: 14px;
            padding: 18px;
            margin-bottom: 20px;
        }
        .tw-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }
        .tw-header h3 { margin: 0; font-size: 1rem; }
        .tw-jump-btn {
            font-size: 0.75rem; font-weight: 600;
            background: rgba(59,130,246,0.1);
            color: var(--neon-blue);
            border: 1px solid rgba(59,130,246,0.3);
            border-radius: 20px; padding: 4px 12px;
            cursor: pointer; transition: all 0.2s;
        }
        .tw-jump-btn:hover { background: rgba(59,130,246,0.2); box-shadow: 0 0 10px rgba(59,130,246,0.3); }
        .tw-pickers { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 16px; }
        .tw-picker-group label {
            display: block; font-size: 0.78rem; text-transform: uppercase;
            letter-spacing: 0.8px; color: var(--text-secondary); margin-bottom: 6px; font-weight: 600;
        }
        .tw-picker-group input[type=date] {
            width: 100%; padding: 10px 12px;
            background: #0B0E14;
            border: 1px solid var(--border-color);
            border-radius: 8px; color: var(--text-primary);
            font-family: 'Inter', sans-serif; font-size: 0.9rem;
            transition: border-color 0.2s, box-shadow 0.2s;
        }
        .tw-picker-group input[type=date]:focus {
            outline: none; border-color: var(--neon-blue);
            box-shadow: 0 0 0 3px rgba(59,130,246,0.15);
        }
        .tw-picker-group input[type=date]::-webkit-calendar-picker-indicator { filter: invert(0.6); cursor: pointer; }
        .tw-start input:focus { border-color: var(--neon-blue); box-shadow: 0 0 0 3px rgba(59,130,246,0.15); }
        .tw-end input:focus   { border-color: var(--neon-purple); box-shadow: 0 0 0 3px rgba(139,92,246,0.15); }
        .tw-timeline {
            display: flex; align-items: center; gap: 0; margin-top: 4px;
            background: rgba(0,0,0,0.3); border-radius: 10px; overflow: hidden;
        }
        .tw-tl-block {
            display: flex; flex-direction: column; align-items: center;
            justify-content: center; padding: 8px 0;
        }
        .tw-tl-label { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.5px; opacity: 0.7; }
        .tw-tl-val   { font-size: 0.8rem; font-weight: 600; margin-top: 2px; }
        .tw-tl-lookback { flex: 4; background: rgba(59,130,246,0.12); border-right: 1px solid rgba(59,130,246,0.2); }
        .tw-tl-pred     { flex: 1.2; background: rgba(139,92,246,0.12); }
        .tw-tl-divider  { font-size: 1rem; color: var(--neon-purple); padding: 0 8px; opacity: 0.5; }
        .tw-badge {
            display: flex; gap: 8px; margin-top: 10px;
        }
        .tw-badge span {
            font-size: 0.72rem; padding: 3px 9px; border-radius: 20px; font-weight: 600;
        }
        .tw-badge .b-lb { background: rgba(59,130,246,0.15); color: var(--neon-blue);   border: 1px solid rgba(59,130,246,0.3); }
        .tw-badge .b-pr { background: rgba(139,92,246,0.15); color: var(--neon-purple); border: 1px solid rgba(139,92,246,0.3); }
        .tw-badge .b-wn { background: rgba(16,185,129,0.15);  color: var(--neon-green);  border: 1px solid rgba(16,185,129,0.3); }
"""
content = content.replace('        @media (max-width: 1024px)', new_css + '\n        @media (max-width: 1024px)')

# ============================================================
# 2. ADD TOAST CONTAINER AFTER <body>
# ============================================================
content = content.replace('<body>\n    <div class="container">', '<body>\n    <div id="toast-container"></div>\n    <div class="container">')

# ============================================================
# 3. REPLACE HEADER to add live clock
# ============================================================
old_header = '''        <div class="header">
            <h1>🚀 Kronos Financial Prediction Web UI</h1>
            <p>AI-based financial K-line data prediction analysis platform</p>
        </div>'''
new_header = '''        <div class="header">
            <h1>🚀 Kronos AI Trading Dashboard</h1>
            <div class="header-live">
                <p style="margin:0;">AI-powered financial prediction &amp; live trading platform</p>
                <div class="header-clock" id="live-clock">--</div>
            </div>
        </div>'''
if old_header in content:
    content = content.replace(old_header, new_header)

# ============================================================
# 4. REPLACE LIVE TICKER BAR — symbol aware + animations
# ============================================================
old_ticker = '''        <div id="live-ticker" class="glass-panel" style="display: flex; justify-content: space-between; align-items: center; padding: 15px 25px; margin-bottom: 25px;">
            <div style="display: flex; align-items: center; gap: 15px;">
                <h3 style="margin: 0; color: var(--neon-blue);">BTC/USDT Live</h3>
                <span id="ticker-price" style="font-size: 1.5rem; font-weight: 700;">--</span>
                <span id="ticker-change" style="font-size: 1rem; font-weight: 600; padding: 4px 8px; border-radius: 4px; background: rgba(255,255,255,0.05);">--</span>
            </div>
            <div style="display: flex; gap: 30px; text-align: right;">
                <div>
                    <div style="font-size: 0.8rem; color: var(--text-secondary);">24h High</div>
                    <div id="ticker-high" style="font-weight: 600;">--</div>
                </div>
                <div>
                    <div style="font-size: 0.8rem; color: var(--text-secondary);">24h Low</div>
                    <div id="ticker-low" style="font-weight: 600;">--</div>
                </div>
                <div>
                    <div style="font-size: 0.8rem; color: var(--text-secondary);">24h Vol(BTC)</div>
                    <div id="ticker-vol" style="font-weight: 600;">--</div>
                </div>
            </div>
        </div>'''
new_ticker = '''        <div id="live-ticker" class="glass-panel" style="display: flex; justify-content: space-between; align-items: center; padding: 14px 25px; margin-bottom: 25px;">
            <div style="display: flex; align-items: center; gap: 18px;">
                <div>
                    <div style="display:flex;align-items:center;gap:8px;">
                        <div style="width:8px;height:8px;border-radius:50%;background:#10B981;box-shadow:0 0 8px #10B981;animation:spin 3s linear infinite;flex-shrink:0;"></div>
                        <span id="ticker-symbol-label" style="font-size:0.85rem;font-weight:700;color:var(--neon-blue);letter-spacing:1px;">BTC/USDT</span>
                        <span style="font-size:0.75rem;color:var(--text-secondary);">LIVE</span>
                    </div>
                    <div id="ticker-price" style="font-size:1.7rem;font-weight:700;margin-top:2px;">--</div>
                </div>
                <span id="ticker-change" style="font-size:0.95rem;font-weight:700;padding:5px 12px;border-radius:6px;background:rgba(255,255,255,0.05);">--</span>
            </div>
            <div style="display: flex; gap: 30px;">
                <div style="text-align:center;">
                    <div style="font-size:0.75rem;color:var(--text-secondary);text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">24h High</div>
                    <div id="ticker-high" style="font-weight:600;color:#10B981;">--</div>
                </div>
                <div style="text-align:center;">
                    <div style="font-size:0.75rem;color:var(--text-secondary);text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">24h Low</div>
                    <div id="ticker-low" style="font-weight:600;color:#EF4444;">--</div>
                </div>
                <div style="text-align:center;">
                    <div style="font-size:0.75rem;color:var(--text-secondary);text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">24h Volume</div>
                    <div id="ticker-vol" style="font-weight:600;color:var(--text-primary);">--</div>
                </div>
                <div style="text-align:center;">
                    <div style="font-size:0.75rem;color:var(--text-secondary);text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">Updated</div>
                    <div id="ticker-time" style="font-weight:600;color:var(--text-secondary);font-size:0.85rem;">--</div>
                </div>
            </div>
        </div>'''
if old_ticker in content:
    content = content.replace(old_ticker, new_ticker)

# ============================================================
# 5. REPLACE TIME WINDOW SECTION with modern dual date picker
# ============================================================
old_tw = '''                <!-- Time Window Selector -->
                <div class="time-window-container" id="time-window-container">
                    <h3>⏰ Time Window Selection</h3>
                    <div class="modern-time-picker" style="margin-bottom: 25px; background: rgba(21, 26, 34, 0.6); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 15px;">
                        <div style="display: flex; align-items: center;">
                            <div style="flex: 1; padding-right: 20px; border-right: 1px solid rgba(255,255,255,0.1);">
                                <label for="exact-start-date" style="display: flex; align-items: center; gap: 8px; font-size: 0.9rem; margin-bottom: 10px; color: var(--text-primary); font-weight: 500;">
                                    <span style="color: var(--neon-blue);">🗓️</span> Pick Start Date
                                </label>
                                <input type="date" id="exact-start-date" class="modern-date-input" onchange="updateSliderFromDate()">
                            </div>
                            
                            <div style="flex: 2; padding-left: 20px;">
                                <div class="timeline-visual">
                                    <div class="timeline-point start-point">
                                        <div class="point-label">Start</div>
                                        <div class="point-value" id="window-start">--</div>
                                    </div>
                                    <div class="timeline-line">
                                        <div class="timeline-duration" id="window-size">21 Days (520 pts)</div>
                                    </div>
                                    <div class="timeline-point end-point">
                                        <div class="point-label">End</div>
                                        <div class="point-value" id="window-end">--</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="time-window-slider">
                        <div class="slider-track">
                            <div class="slider-handle start-handle" id="start-handle"></div>
                            <div class="slider-selection" id="slider-selection"></div>
                            <div class="slider-handle end-handle" id="end-handle"></div>
                        </div>
                        <div class="slider-labels">
                            <span id="min-label">Earliest</span>
                            <span id="max-label">Latest</span>
                        </div>
                    </div>
                    
                    <small class="form-text">Drag slider to select time window position for 520 data points, green area represents fixed 400+120 data point range</small>
                </div>'''
new_tw = '''                <!-- Modern Time Window Selector -->
                <div class="tw-card" id="time-window-container">
                    <div class="tw-header">
                        <h3 style="margin:0;">⏰ Time Window Selection</h3>
                        <button class="tw-jump-btn" onclick="jumpToLatest()">⚡ Jump to Latest</button>
                    </div>

                    <div class="tw-pickers">
                        <div class="tw-picker-group tw-start">
                            <label>🟦 Start Date (Lookback)</label>
                            <input type="date" id="exact-start-date" onchange="updateSliderFromDate()">
                        </div>
                        <div class="tw-picker-group tw-end">
                            <label>🟣 End Date (Prediction ends)</label>
                            <input type="date" id="exact-end-date" onchange="updateSliderFromEndDate()" title="Auto-calculated. You can also set end date manually.">
                        </div>
                    </div>

                    <div class="tw-timeline">
                        <div class="tw-tl-block tw-tl-lookback" style="flex:4">
                            <div class="tw-tl-label" style="color:var(--neon-blue);">Lookback</div>
                            <div class="tw-tl-val" style="color:var(--neon-blue);">400 hrs</div>
                        </div>
                        <div class="tw-tl-block tw-tl-pred" style="flex:1.2">
                            <div class="tw-tl-label" style="color:var(--neon-purple);">Predict</div>
                            <div class="tw-tl-val" style="color:var(--neon-purple);">120 hrs</div>
                        </div>
                    </div>

                    <div class="tw-badge" style="margin-top:12px;">
                        <span class="b-lb">📅 Start: <strong id="window-start">--</strong></span>
                        <span class="b-pr">📅 End: <strong id="window-end">--</strong></span>
                        <span class="b-wn" id="window-size">~21 days total</span>
                    </div>

                    <!-- Hidden slider handles kept for JS compatibility -->
                    <div style="display:none">
                        <div id="start-handle" style="left:0%"></div>
                        <div id="slider-selection"></div>
                        <div id="end-handle" style="left:52%"></div>
                        <span id="min-label"></span>
                        <span id="max-label"></span>
                    </div>
                </div>'''

if old_tw in content:
    content = content.replace(old_tw, new_tw)
else:
    # fallback: try to find by partial match
    print("WARNING: Could not find exact time window HTML to replace.")

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Phase 1 HTML/CSS done.")
