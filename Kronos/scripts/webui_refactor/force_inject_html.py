with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# ===========================================================
# 1. Force-inject Settings Drawer before </body>
# ===========================================================
settings_html = """
    <!-- Phase 10.1: Settings FAB Button -->
    <button id="settings-toggle-btn" class="settings-btn" onclick="openSettings()" title="Settings (S)">&#9881;</button>

    <div class="settings-overlay" id="settings-overlay" onclick="closeSettings()"></div>
    <div class="settings-drawer" id="settings-drawer">
        <div class="settings-header">
            <h3 style="margin:0;">&#9881; Dashboard Settings</h3>
            <span class="settings-close" onclick="closeSettings()">&#10005;</span>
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
                    <option value="1">1 - Fast</option>
                    <option value="3">3 - Balanced</option>
                    <option value="5">5 - Thorough</option>
                </select>
            </div>
        </div>
        <div class="settings-section">
            <h4>Auto-Refresh</h4>
            <div class="settings-row">
                <span>Enable</span>
                <label class="toggle-switch"><input type="checkbox" id="setting-auto-refresh" onchange="toggleAutoRefresh()"><span class="toggle-slider"></span></label>
            </div>
            <div class="settings-row">
                <span>Interval</span>
                <select id="setting-refresh-interval" style="width:110px;padding:6px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.85rem;" onchange="saveSettings()">
                    <option value="30">30 min</option>
                    <option value="60" selected>60 min</option>
                    <option value="120">120 min</option>
                </select>
            </div>
            <div id="auto-refresh-status" style="font-size:0.8rem;color:var(--text-secondary);margin-top:8px;"></div>
        </div>
        <button class="btn btn-primary" onclick="closeSettings()" style="margin-top:10px;">Close</button>
    </div>

    <!-- Keyboard Shortcuts Modal -->
    <div id="shortcuts-modal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,0.75);z-index:1000;justify-content:center;align-items:center;">
        <div style="background:var(--surface-color);border:1px solid var(--border-color);border-radius:16px;padding:30px;width:360px;">
            <h3 style="margin:0 0 18px 0;">&#9000; Keyboard Shortcuts</h3>
            <table style="width:100%;font-size:0.9rem;border-collapse:collapse;">
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:700;width:30px;">P</td><td style="padding:8px 0;">Run Prediction</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:700;">J</td><td style="padding:8px 0;">Jump to Latest</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:700;">R</td><td style="padding:8px 0;">Refresh Indicators</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:700;">E</td><td style="padding:8px 0;">Export CSV</td></tr>
                <tr style="border-bottom:1px solid var(--border-color);"><td style="padding:8px 0;color:var(--neon-blue);font-weight:700;">S</td><td style="padding:8px 0;">Open Settings</td></tr>
                <tr><td style="padding:8px 0;color:var(--neon-blue);font-weight:700;">?</td><td style="padding:8px 0;">Toggle this help</td></tr>
            </table>
            <button class="btn btn-primary" onclick="document.getElementById('shortcuts-modal').style.display='none'" style="margin-top:20px;">Close</button>
        </div>
    </div>
"""

if 'settings-toggle-btn' not in content:
    content = content.replace('</body>', settings_html + '\n</body>')
    print("Settings HTML injected.")
else:
    print("Settings already present.")

# ===========================================================
# 2. Force-inject Price Alerts panel into Control Panel
# ===========================================================
alerts_html = """
                <!-- Phase 7.1: Price Alert System -->
                <div id="price-alerts-container" style="background:rgba(245,158,11,0.04);border:1px solid rgba(245,158,11,0.15);border-radius:12px;padding:16px;margin-bottom:20px;">
                    <h3 style="margin:0 0 12px 0;color:var(--neon-orange);">&#128276; Price Alerts</h3>
                    <div style="display:grid;grid-template-columns:1fr 1fr 70px auto;gap:6px;margin-bottom:10px;align-items:center;">
                        <select id="alert-coin" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                            <option value="BTCUSDT">BTC</option>
                            <option value="ETHUSDT">ETH</option>
                            <option value="SOLUSDT">SOL</option>
                            <option value="BNBUSDT">BNB</option>
                            <option value="XRPUSDT">XRP</option>
                        </select>
                        <input type="number" id="alert-price" placeholder="Price $" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;width:100%;">
                        <select id="alert-dir" style="padding:8px;background:#0B0E14;border:1px solid var(--border-color);border-radius:6px;color:var(--text-primary);font-size:0.82rem;">
                            <option value="above">&#8593; Above</option>
                            <option value="below">&#8595; Below</option>
                        </select>
                        <button onclick="addAlert()" class="tw-jump-btn">+ Add</button>
                    </div>
                    <div id="alerts-list"><div style="font-size:0.8rem;color:var(--text-secondary);">No alerts set.</div></div>
                </div>
"""

if 'price-alerts-container' not in content:
    # Find control panel h2 and inject after it
    marker = '<h2>&#127919; Control Panel</h2>'
    alt_marker = '<h2>🎯 Control Panel</h2>'
    if marker in content:
        content = content.replace(marker, marker + '\n' + alerts_html, 1)
        print("Alerts panel injected (marker 1).")
    elif alt_marker in content:
        content = content.replace(alt_marker, alt_marker + '\n' + alerts_html, 1)
        print("Alerts panel injected (marker 2).")
    else:
        # Find by searching for the control-panel div
        import re
        m = re.search(r'(<div class="control-panel">)\s*<h2>', content)
        if m:
            insert_pos = m.end() - 4  # before <h2>
            content = content[:insert_pos] + alerts_html + content[insert_pos:]
            print("Alerts panel injected via regex.")
        else:
            print("WARNING: Could not find insertion point for alerts panel.")
else:
    print("Alerts already present.")

# ===========================================================
# 3. Fix F&G SSL issue — use ssl context with verify=False workaround
# ===========================================================
with open('d:/Coding/Kronos/webui/app.py', 'r', encoding='utf-8') as f:
    app = f.read()

if 'ssl' not in app and 'fear-greed' in app:
    old_fg = "        url = 'https://api.alternative.me/fng/?limit=1&format=json'\n        with urllib.request.urlopen(url, timeout=5) as resp:"
    new_fg = "        import ssl\n        ctx = ssl.create_default_context()\n        ctx.check_hostname = False\n        ctx.verify_mode = ssl.CERT_NONE\n        url = 'https://api.alternative.me/fng/?limit=1&format=json'\n        with urllib.request.urlopen(url, timeout=8, context=ctx) as resp:"
    if old_fg in app:
        app = app.replace(old_fg, new_fg)
        print("F&G SSL fixed in app.py.")

old_news_req = "        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})\n        with urllib.request.urlopen(req, timeout=8) as resp:"
new_news_req = "        import ssl\n        ctx2 = ssl.create_default_context()\n        ctx2.check_hostname = False\n        ctx2.verify_mode = ssl.CERT_NONE\n        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})\n        with urllib.request.urlopen(req, timeout=10, context=ctx2) as resp:"
if old_news_req in app:
    app = app.replace(old_news_req, new_news_req)
    print("News SSL fixed in app.py.")

with open('d:/Coding/Kronos/webui/app.py', 'w', encoding='utf-8') as f:
    f.write(app)

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\nDone. Lines: {content.count(chr(10))}")
