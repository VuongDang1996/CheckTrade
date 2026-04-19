import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Add Live Ticker UI
ticker_html = """
        <div id="live-ticker" class="glass-panel" style="display: flex; justify-content: space-between; align-items: center; padding: 15px 25px; margin-bottom: 25px;">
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
        </div>

        <div class="main-content">"""

if 'id="live-ticker"' not in content:
    content = content.replace('<div class="main-content">', ticker_html)

# Add Trade History Table
trade_history_html = """
                    </div>
                    
                    <!-- Trade History Log -->
                    <div id="trade-history-section" style="margin-top: 30px;">
                        <h3>📋 Simulated Trade History</h3>
                        <table class="comparison-table" id="trade-history-table">
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Action</th>
                                    <th>Price Change</th>
                                    <th>Net PnL</th>
                                </tr>
                            </thead>
                            <tbody id="trade-history-tbody">
                                <!-- Dynamic rows go here -->
                            </tbody>
                        </table>
                    </div>
                    
                    <div class="error-details">"""

if 'id="trade-history-section"' not in content:
    content = content.replace('</div>\n                    \n                    <div class="error-details">', trade_history_html)

# Update Javascript to fetch Ticker and Log Trades
js_code = """
        // Fetch Live Ticker
        async function fetchLiveTicker() {
            try {
                const response = await axios.get('/api/binance/ticker');
                if (response.data.success) {
                    document.getElementById('ticker-price').textContent = '$' + response.data.price.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    
                    const changeSpan = document.getElementById('ticker-change');
                    const changePct = response.data.change_pct;
                    changeSpan.textContent = (changePct > 0 ? '+' : '') + changePct.toFixed(2) + '%';
                    changeSpan.style.color = changePct >= 0 ? 'var(--neon-green)' : 'var(--neon-red)';
                    changeSpan.style.background = changePct >= 0 ? 'rgba(16, 185, 129, 0.1)' : 'rgba(239, 68, 68, 0.1)';
                    
                    document.getElementById('ticker-high').textContent = response.data.high.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    document.getElementById('ticker-low').textContent = response.data.low.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    document.getElementById('ticker-vol').textContent = response.data.volume.toLocaleString(undefined, {maximumFractionDigits: 2});
                }
            } catch (error) {
                console.error('Failed to fetch ticker:', error);
            }
        }
        
        // Log Trade to History
        function logTradeToHistory(recommendation, actualChange, pnl) {
            if (recommendation === 'HOLD') return;
            
            const tbody = document.getElementById('trade-history-tbody');
            const row = document.createElement('tr');
            
            const dateStr = new Date().toLocaleString();
            const actionStr = recommendation;
            const changeStr = (actualChange > 0 ? '+' : '') + (actualChange * 100).toFixed(2) + '%';
            const pnlStr = (pnl >= 0 ? '+$' : '-$') + Math.abs(pnl).toFixed(2);
            
            const pnlColor = pnl >= 0 ? 'var(--neon-green)' : 'var(--neon-red)';
            const actionColor = actionStr.includes('BUY') ? 'var(--neon-green)' : 'var(--neon-red)';
            
            row.innerHTML = `
                <td>${dateStr}</td>
                <td style="color: ${actionColor}; font-weight: bold;">${actionStr}</td>
                <td>${changeStr}</td>
                <td style="color: ${pnlColor}; font-weight: bold;">${pnlStr}</td>
            `;
            
            // Insert at top
            if (tbody.firstChild) {
                tbody.insertBefore(row, tbody.firstChild);
            } else {
                tbody.appendChild(row);
            }
        }
"""

if 'function fetchLiveTicker()' not in content:
    content = content.replace('// Common variables', js_code + '\n        // Common variables')

# Add fetchLiveTicker call to checkBinanceConfig
if 'fetchLiveTicker();' not in content:
    content = content.replace('checkBinanceConfig();', 'checkBinanceConfig();\n            fetchLiveTicker();\n            setInterval(fetchLiveTicker, 10000); // Update every 10s')

# Add logTradeToHistory call to displayComparisonAnalysis
log_call = """
                if (recommendation === 'HOLD') {
                    pnlElement.textContent = '$0.00';
                    pnlElement.style.color = '#718096';
                    pnlBox.style.borderColor = '#cbd5e0';
                } else {
                    pnlElement.textContent = (pnl >= 0 ? '+$' : '-$') + Math.abs(pnl).toFixed(2);
                    pnlElement.style.color = pnl >= 0 ? 'var(--neon-green)' : 'var(--neon-red)';
                    pnlBox.style.borderColor = pnl >= 0 ? '#68d391' : '#fc8181';
                }
                
                logTradeToHistory(recommendation, actualChange, pnl);
            }
"""

content = re.sub(r"if \(recommendation === 'HOLD'\) \{[\s\S]*?pnlBox\.style\.borderColor = pnl >= 0 \? '#68d391' : '#fc8181';\n                \}\n            \}", log_call, content)

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("index.html updated successfully.")
