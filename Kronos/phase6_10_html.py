import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# ===========================================================
# 1. NEW CSS
# ===========================================================
new_css = """
        /* === Phase 7: Price Alerts Panel === */
        .alerts-panel { background: rgba(245,158,11,0.04); border: 1px solid rgba(245,158,11,0.15); border-radius: 12px; padding: 16px; margin-bottom: 20px; }
        .alert-item { display: flex; align-items: center; justify-content: space-between; padding: 8px 10px; background: rgba(0,0,0,0.2); border-radius: 8px; margin-bottom: 6px; font-size: 0.85rem; }
        .alert-item .a-coin { font-weight: 700; color: var(--neon-blue); min-width: 40px; }
        .alert-item .a-dir  { color: var(--text-secondary); margin: 0 6px; }
        .alert-item .a-price { font-weight: 600; color: var(--text-primary); }
        .alert-item .a-del  { cursor: pointer; color: var(--neon-red); font-size: 1rem; opacity: 0.6; transition: opacity 0.2s; }
        .alert-item .a-del:hover { opacity: 1; }

        /* === Phase 6.2: Win Rate Tracker === */
        .win-rate-panel { display: flex; align-items: center; gap: 16px; padding: 14px; background: rgba(0,0,0,0.2); border: 1px solid var(--border-color); border-radius: 12px; margin-top: 15px; }
        .win-rate-ring  { width: 70px; height: 70px; flex-shrink: 0; }
        .win-rate-info  { flex: 1; }
        .win-rate-pct   { font-size: 1.4rem; font-weight: 700; color: var(--neon-green); }
        .win-rate-label { font-size: 0.8rem; color: var(--text-secondary); margin-top: 2px; }
        .win-history    { display: flex; gap: 4px; margin-top: 8px; }
        .win-dot        { width: 10px; height: 10px; border-radius: 50%; }
        .win-dot.w      { background: var(--neon-green); }
        .win-dot.l      { background: var(--neon-red); }

        /* === Phase 9.1: Fear & Greed === */
        .fg-widget { background: rgba(0,0,0,0.2); border: 1px solid var(--border-color); border-radius: 12px; padding: 16px; margin-bottom: 20px; }
        .fg-dial   { display: flex; align-items: center; gap: 16px; }
        .fg-value  { font-size: 2.5rem; font-weight: 800; }
        .fg-class  { font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1px; margin-top: 2px; }

        /* === Phase 9.2: News Feed === */
        .news-panel { margin-top: 20px; }
        .news-item  { display: flex; gap: 10px; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.04); cursor: pointer; transition: background 0.2s; border-radius: 6px; }
        .news-item:hover { background: rgba(255,255,255,0.02); }
        .news-sent  { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-top: 5px; flex-shrink: 0; }
        .news-sent.bullish { background: var(--neon-green); }
        .news-sent.bearish { background: var(--neon-red); }
        .news-sent.neutral { background: var(--text-secondary); }
        .news-title { font-size: 0.85rem; color: var(--text-primary); font-weight: 500; line-height: 1.4; }
        .news-pub   { font-size: 0.72rem; color: var(--text-secondary); margin-top: 3px; }

        /* === Phase 7.2: Auto Refresh === */
        .auto-refresh-bar { display: flex; align-items: center; gap: 12px; padding: 10px 14px; background: rgba(59,130,246,0.05); border: 1px solid rgba(59,130,246,0.15); border-radius: 10px; margin-bottom: 12px; font-size: 0.85rem; }
        .toggle-switch { position: relative; width: 36px; height: 20px; }
        .toggle-switch input { opacity: 0; width: 0; height: 0; }
        .toggle-slider { position: absolute; inset: 0; background: var(--border-color); border-radius: 20px; cursor: pointer; transition: 0.3s; }
        .toggle-slider:before { content: ''; position: absolute; width: 14px; height: 14px; left: 3px; top: 3px; background: white; border-radius: 50%; transition: 0.3s; }
        input:checked + .toggle-slider { background: var(--neon-blue); }
        input:checked + .toggle-slider:before { transform: translateX(16px); }

        /* === Phase 8: Export Buttons === */
        .export-bar { display: flex; gap: 8px; margin-top: 10px; flex-wrap: wrap; }
        .export-btn { font-size: 0.78rem; font-weight: 600; padding: 6px 12px; border-radius: 6px; cursor: pointer; border: 1px solid; transition: all 0.2s; background: transparent; }
        .export-btn.csv  { color: var(--neon-green);  border-color: rgba(16,185,129,0.3); }
        .export-btn.png  { color: var(--neon-blue);   border-color: rgba(59,130,246,0.3); }
        .export-btn.copy { color: var(--neon-purple); border-color: rgba(139,92,246,0.3); }
        .export-btn:hover { filter: brightness(1.3); }

        /* === Phase 10.1: Settings Drawer === */
        .settings-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.5); z-index: 998; display: none; }
        .settings-drawer  { position: fixed; top: 0; right: -420px; width: 380px; height: 100vh; background: var(--surface-color); border-left: 1px solid var(--border-color); z-index: 999; transition: right 0.35s cubic-bezier(0.34,1.56,0.64,1); overflow-y: auto; padding: 30px 25px; }
        .settings-drawer.open { right: 0; }
        .settings-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; }
        .settings-close  { cursor: pointer; font-size: 1.3rem; opacity: 0.6; transition: opacity 0.2s; }
        .settings-close:hover { opacity: 1; }
        .settings-section { margin-bottom: 22px; padding-bottom: 22px; border-bottom: 1px solid var(--border-color); }
        .settings-section h4 { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; color: var(--text-secondary); margin-bottom: 14px; }
        .settings-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; font-size: 0.9rem; }
        .settings-btn { position: fixed; bottom: 30px; right: 30px; width: 48px; height: 48px; border-radius: 50%; background: var(--surface-hover); border: 1px solid var(--border-color); font-size: 1.3rem; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.2s; z-index: 997; box-shadow: 0 4px 20px rgba(0,0,0,0.4); }
        .settings-btn:hover { border-color: var(--neon-blue); box-shadow: 0 0 20px rgba(59,130,246,0.3); }

        /* === Phase 10.2: Mobile === */
        @media (max-width: 768px) {
            .main-content { grid-template-columns: 1fr !important; }
            .market-overview { grid-template-columns: repeat(3,1fr) !important; }
            .header h1 { font-size: 1.8rem; }
            .header-live { flex-direction: column; gap: 6px; }
            #live-ticker { flex-direction: column; gap: 12px; padding: 12px 16px; }
            .indicator-grid { grid-template-columns: repeat(2,1fr) !important; }
            .error-stats { flex-direction: column; }
            .tw-pickers { grid-template-columns: 1fr; }
        }
        @media (max-width: 480px) {
            .market-overview { grid-template-columns: repeat(2,1fr) !important; }
            .container { padding: 15px 12px; }
        }
"""

if '.alerts-panel' not in content:
    content = content.replace('        @media (max-width: 1024px) {', new_css + '\n        @media (max-width: 1024px) {', 1)
    print("CSS injected.")

# ===========================================================
# 2. HTML PANELS — inject before </body>
# ===========================================================

# Settings button (fixed position)
settings_btn_html = """
    <!-- Settings Button -->
    <button class="settings-btn" onclick="openSettings()" title="Settings (S)">⚙️</button>

    <!-- Settings Drawer -->
    <div class="settings-overlay" id="settings-overlay" onclick="closeSettings()"></div>
    <div class="settings-drawer" id="settings-drawer">
        <div class="settings-header">
            <h3 style="margin:0;">⚙️ Dashboard Settings</h3>
            <span class="settings-close" onclick="closeSettings()">✕</span>
        </div>

        <div class="settings-section">
            <h4>Prediction Defaults</h4>
            <div class="settings-row">
                <span>Prediction Length</span>
                <select id="setting-pred-len" style="width:110px;padding:6px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.85rem;" onchange="saveSettings()">
                    <option value="120">120 hrs (5d)</option>
                    <option value="240">240 hrs (10d)</option>
                    <option value="336">336 hrs (14d)</option>
                </select>
            </div>
            <div class="settings-row">
                <span>Sample Count</span>
                <select id="setting-sample-count" style="width:110px;padding:6px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.85rem;" onchange="saveSettings()">
                    <option value="1">1 (Fast)</option>
                    <option value="3">3 (Balanced)</option>
                    <option value="5">5 (Thorough)</option>
                </select>
            </div>
        </div>

        <div class="settings-section">
            <h4>Auto-Refresh</h4>
            <div class="settings-row">
                <span>Enable Auto-Refresh</span>
                <label class="toggle-switch"><input type="checkbox" id="setting-auto-refresh" onchange="toggleAutoRefresh()"><span class="toggle-slider"></span></label>
            </div>
            <div class="settings-row">
                <span>Refresh Interval</span>
                <select id="setting-refresh-interval" style="width:110px;padding:6px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.85rem;" onchange="saveSettings()">
                    <option value="30">30 min</option>
                    <option value="60" selected>60 min</option>
                    <option value="120">120 min</option>
                </select>
            </div>
            <div id="auto-refresh-status" style="font-size:0.8rem;color:var(--text-secondary);margin-top:8px;"></div>
        </div>

        <div class="settings-section">
            <h4>Display</h4>
            <div class="settings-row">
                <span>Compact Market Grid</span>
                <label class="toggle-switch"><input type="checkbox" id="setting-compact-grid" onchange="saveSettings()"><span class="toggle-slider"></span></label>
            </div>
        </div>

        <div style="font-size:0.75rem;color:var(--text-secondary);margin-top:20px;">Settings are saved locally in your browser.</div>
    </div>

    <!-- Keyboard Shortcuts Help Modal -->
    <div id="shortcuts-modal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,0.7);z-index:1000;display:none;align-items:center;justify-content:center;">
        <div style="background:var(--surface-color);border:1px solid var(--border-color);border-radius:16px;padding:30px;width:380px;max-width:90vw;">
            <h3 style="margin:0 0 20px 0;">⌨️ Keyboard Shortcuts</h3>
            <table style="width:100%;font-size:0.9rem;border-collapse:collapse;">
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--text-secondary);">P</td><td style="padding:8px 0;">Start Prediction</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--text-secondary);">J</td><td style="padding:8px 0;">Jump to Latest</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--text-secondary);">R</td><td style="padding:8px 0;">Refresh Indicators</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--text-secondary);">E</td><td style="padding:8px 0;">Export CSV</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--text-secondary);">S</td><td style="padding:8px 0;">Open Settings</td></tr>
                <tr><td style="padding:8px 0;color:var(--text-secondary);">?</td><td style="padding:8px 0;">Show this help</td></tr>
            </table>
            <button onclick="document.getElementById('shortcuts-modal').style.display='none'" class="btn btn-primary" style="margin-top:20px;">Close</button>
        </div>
    </div>
"""

if 'settings-btn' not in content:
    content = content.replace('</body>', settings_btn_html + '\n</body>')
    print("Settings drawer HTML injected.")

# Price Alerts panel — inject inside control panel after model section
alerts_html = """
                <!-- Phase 7.1: Price Alert System -->
                <div class="alerts-panel" id="alerts-panel">
                    <h3 style="margin:0 0 12px 0;color:var(--neon-orange);">🔔 Price Alerts</h3>
                    <div style="display:grid;grid-template-columns:1fr 1fr 60px auto;gap:6px;margin-bottom:10px;align-items:center;">
                        <select id="alert-coin" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                            <option value="BTCUSDT">BTC</option>
                            <option value="ETHUSDT">ETH</option>
                            <option value="SOLUSDT">SOL</option>
                            <option value="BNBUSDT">BNB</option>
                            <option value="XRPUSDT">XRP</option>
                        </select>
                        <input type="number" id="alert-price" placeholder="Price $" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                        <select id="alert-dir" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                            <option value="above">↑ Above</option>
                            <option value="below">↓ Below</option>
                        </select>
                        <button onclick="addAlert()" class="tw-jump-btn">+ Add</button>
                    </div>
                    <div id="alerts-list"></div>
                </div>
"""

if 'alerts-panel' not in content:
    content = content.replace('<!-- Time Window Selector -->', alerts_html + '\n                <!-- Time Window Selector -->')
    print("Alerts panel HTML injected.")

# Fear & Greed + News — inject after indicator panel in chart section
fg_news_html = """
                <!-- Phase 9: Fear & Greed + News -->
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px;" id="intelligence-row">
                    <div class="fg-widget">
                        <h3 style="margin:0 0 12px 0;font-size:1rem;">😱 Fear & Greed Index</h3>
                        <div class="fg-dial">
                            <div id="fg-gauge" style="width:80px;height:80px;flex-shrink:0;"></div>
                            <div>
                                <div class="fg-value" id="fg-value">--</div>
                                <div class="fg-class" id="fg-class" style="color:var(--text-secondary);">Loading...</div>
                                <div style="font-size:0.72rem;color:var(--text-secondary);margin-top:4px;">0=Extreme Fear → 100=Extreme Greed</div>
                            </div>
                        </div>
                    </div>
                    <div class="win-rate-panel" style="flex-direction:column;align-items:flex-start;">
                        <div style="display:flex;align-items:center;gap:16px;width:100%;">
                            <div id="win-rate-ring-container" style="width:70px;height:70px;flex-shrink:0;"></div>
                            <div class="win-rate-info">
                                <div class="win-rate-pct" id="win-rate-pct">--</div>
                                <div class="win-rate-label">Direction Accuracy</div>
                                <div style="font-size:0.75rem;color:var(--text-secondary);" id="win-rate-trades">No predictions yet</div>
                            </div>
                        </div>
                        <div class="win-history" id="win-history"></div>
                    </div>
                </div>

                <!-- News Feed -->
                <div class="fg-widget news-panel" style="margin-top:20px;" id="news-panel">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
                        <h3 style="margin:0;font-size:1rem;">📰 Crypto News</h3>
                        <div style="display:flex;gap:6px;">
                            <button class="tw-jump-btn" onclick="filterNews('all')" id="news-all">All</button>
                            <button class="tw-jump-btn" onclick="filterNews('bullish')" id="news-bull">🟢 Bull</button>
                            <button class="tw-jump-btn" onclick="filterNews('bearish')" id="news-bear">🔴 Bear</button>
                        </div>
                    </div>
                    <div id="news-list"><div style="color:var(--text-secondary);font-size:0.85rem;">Loading news...</div></div>
                </div>

                <!-- Export Bar -->
                <div class="export-bar" id="export-bar" style="display:none;">
                    <button class="export-btn csv" onclick="exportCSV()">📥 Export CSV</button>
                    <button class="export-btn png" onclick="exportChartPNG()">📸 Save Chart</button>
                    <button class="export-btn copy" onclick="copyReport()">📋 Copy Report</button>
                </div>
"""

if 'intelligence-row' not in content:
    content = content.replace('<!-- Comparison Analysis -->', fg_news_html + '\n                <!-- Comparison Analysis -->')
    print("F&G + News + Export HTML injected.")

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Phase 6-10 HTML/CSS done.")
