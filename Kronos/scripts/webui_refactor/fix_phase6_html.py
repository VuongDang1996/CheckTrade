import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================
# FIX 1: Settings button + drawer + shortcuts modal (before </body>)
# ============================================================
if 'settings-drawer' not in content:
    settings_html = """
    <!-- Phase 10.1: Settings Button -->
    <button class="settings-btn" id="settings-toggle-btn" onclick="openSettings()" title="Settings (press S)">⚙️</button>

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
                    <option value="1">1 — Fast</option>
                    <option value="3">3 — Balanced</option>
                    <option value="5">5 — Thorough</option>
                </select>
            </div>
        </div>
        <div class="settings-section">
            <h4>Auto-Refresh Predictions</h4>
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
            <h4>About</h4>
            <p style="font-size:0.82rem;color:var(--text-secondary);">Kronos AI Trading Dashboard v2.0<br>All settings saved to localStorage.</p>
        </div>
        <button class="btn btn-primary" onclick="closeSettings()" style="margin-top:10px;">Close</button>
    </div>

    <!-- Keyboard Shortcuts Modal -->
    <div id="shortcuts-modal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,0.75);z-index:1000;align-items:center;justify-content:center;">
        <div style="background:var(--surface-color);border:1px solid var(--border-color);border-radius:16px;padding:30px;width:380px;max-width:90vw;">
            <h3 style="margin:0 0 20px 0;">⌨️ Keyboard Shortcuts</h3>
            <table style="width:100%;font-size:0.9rem;border-collapse:collapse;">
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:600;">P</td><td style="padding:8px 0;">Run Prediction</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:600;">J</td><td style="padding:8px 0;">Jump to Latest Window</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:600;">R</td><td style="padding:8px 0;">Refresh Indicators</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:600;">E</td><td style="padding:8px 0;">Export CSV</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:600;">S</td><td style="padding:8px 0;">Open Settings</td></tr>
                <tr><td style="padding:8px 0;color:var(--neon-blue);font-weight:600;">?</td><td style="padding:8px 0;">Toggle this help</td></tr>
            </table>
            <button class="btn btn-primary" onclick="document.getElementById('shortcuts-modal').style.display='none'" style="margin-top:20px;">Close</button>
        </div>
    </div>
"""
    content = content.replace('</body>', settings_html + '\n</body>')
    print("Settings drawer HTML injected.")
else:
    print("Settings drawer already present.")

# ============================================================
# FIX 2: Price Alerts panel — inject inside control panel
# ============================================================
if 'alerts-panel' not in content:
    alerts_html = """
                <!-- Phase 7.1: Price Alert System -->
                <div class="alerts-panel" id="alerts-panel">
                    <h3 style="margin:0 0 12px 0;color:var(--neon-orange);">🔔 Price Alerts</h3>
                    <div style="display:grid;grid-template-columns:1fr 1fr 70px auto;gap:6px;margin-bottom:10px;align-items:center;">
                        <select id="alert-coin" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                            <option value="BTCUSDT">BTC</option>
                            <option value="ETHUSDT">ETH</option>
                            <option value="SOLUSDT">SOL</option>
                            <option value="BNBUSDT">BNB</option>
                            <option value="XRPUSDT">XRP</option>
                        </select>
                        <input type="number" id="alert-price" placeholder="Price $" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                        <select id="alert-dir" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                            <option value="above">&#8593; Above</option>
                            <option value="below">&#8595; Below</option>
                        </select>
                        <button onclick="addAlert()" class="tw-jump-btn" style="white-space:nowrap;">+ Add</button>
                    </div>
                    <div id="alerts-list"><div style="font-size:0.8rem;color:var(--text-secondary);">No alerts set.</div></div>
                </div>
"""
    # Find the h2 Control Panel and inject after it
    control_panel_marker = '<h2>🎯 Control Panel</h2>'
    if control_panel_marker in content:
        content = content.replace(control_panel_marker, control_panel_marker + '\n' + alerts_html)
        print("Price alerts panel injected after Control Panel header.")
    else:
        print("WARNING: Could not find Control Panel marker.")
else:
    print("Alerts panel already present.")

# ============================================================
# FIX 3: Test F&G API directly to see if it works
# ============================================================
import urllib.request, json
try:
    with urllib.request.urlopen('https://api.alternative.me/fng/?limit=1&format=json', timeout=5) as r:
        d = json.loads(r.read())
    print(f"F&G API works: value={d['data'][0]['value']}, class={d['data'][0]['value_classification']}")
except Exception as e:
    print(f"F&G API failed: {e}")

# ============================================================
# FIX 4: Ensure fetchFearGreed + fetchNews wired in initializeApp
# ============================================================
if 'fetchFearGreed()' not in content:
    content = content.replace(
        "// Check Binance config\n            checkBinanceConfig();",
        "// Check Binance config\n            checkBinanceConfig();\n\n            // Phase 9: Intelligence panels\n            fetchFearGreed();\n            fetchNews();\n            setInterval(fetchFearGreed, 3600000);\n            setInterval(fetchNews, 300000);\n\n            // Phase 10.1: Load settings\n            loadSettings();"
    )
    print("F&G and news wired into initializeApp.")
else:
    print("F&G already wired.")

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print(f"\nAll fixes applied. Total lines: {content.count(chr(10))}")
