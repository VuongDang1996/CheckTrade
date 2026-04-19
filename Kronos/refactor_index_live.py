import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

data_source_html = """
                <!-- Data Source Selection -->
                <div class="form-group">
                    <label for="data-source-type">Data Source:</label>
                    <select id="data-source-type" onchange="toggleDataSource()">
                        <option value="live">Live Binance API</option>
                        <option value="csv">Local CSV File</option>
                    </select>
                </div>
                
                <div class="form-group" id="live-symbol-group">
                    <label for="live-symbol">Trading Pair:</label>
                    <select id="live-symbol">
                        <option value="BTCUSDT">BTC / USDT</option>
                        <option value="ETHUSDT">ETH / USDT</option>
                        <option value="SOLUSDT">SOL / USDT</option>
                        <option value="BNBUSDT">BNB / USDT</option>
                        <option value="XRPUSDT">XRP / USDT</option>
                    </select>
                    <button onclick="fetchLiveKlines()" class="btn btn-primary" style="margin-top: 10px;" id="fetch-live-btn">⚡ Fetch Live Data</button>
                </div>

                <div class="form-group" id="csv-file-group" style="display: none;">
                    <label for="data-file">Select Data File:</label>
                    <div style="display: flex; gap: 10px;">
                        <select id="data-file" style="flex: 1;">
                            <option value="">Loading...</option>
                        </select>
                        <button onclick="loadDataFiles()" class="btn btn-purple" style="width: auto; padding: 12px; margin-bottom: 0;" title="Refresh File List">🔄</button>
                    </div>
                    <button id="load-data-btn" class="btn btn-primary" onclick="loadData()" disabled style="margin-top: 10px;">Load CSV Data</button>
                </div>
"""

# Replace old data file selection
old_data_file_html = re.search(r'<div class="form-group">[\s]*<label for="data-file">Select Data File:</label>.*?<button id="load-data-btn".*?</button>[\s]*</div>', content, re.DOTALL)
if old_data_file_html:
    content = content.replace(old_data_file_html.group(0), data_source_html)


# Add Portfolio Donut Chart into Binance Trading Section
donut_html = """
                    <div style="display: flex; gap: 20px; margin-bottom: 15px;">
                        <div style="flex: 1;">
                            <div class="balance-box" style="margin-bottom: 10px;">
                                <div>USDT Balance</div>
                                <div id="usdt-balance">0.00</div>
                            </div>
                            <div class="balance-box">
                                <div>BTC Balance</div>
                                <div id="btc-balance">0.00000</div>
                            </div>
                        </div>
                        <div style="flex: 1;" class="balance-box">
                            <div style="margin-bottom: 5px;">Portfolio Allocation</div>
                            <div id="portfolio-chart" style="width: 100%; height: 160px;"></div>
                        </div>
                    </div>
"""
old_balance_html = re.search(r'<div class="flex-gap" style="display: flex; gap: 20px; margin-bottom: 15px;">.*?</div>[\s]*</div>', content, re.DOTALL)
if old_balance_html:
    content = content.replace(old_balance_html.group(0), donut_html)

# Add Javascript functions
js_additions = """
        function toggleDataSource() {
            const type = document.getElementById('data-source-type').value;
            if (type === 'live') {
                document.getElementById('live-symbol-group').style.display = 'block';
                document.getElementById('csv-file-group').style.display = 'none';
            } else {
                document.getElementById('live-symbol-group').style.display = 'none';
                document.getElementById('csv-file-group').style.display = 'block';
            }
        }
        
        async function fetchLiveKlines() {
            const symbol = document.getElementById('live-symbol').value;
            const btn = document.getElementById('fetch-live-btn');
            
            btn.disabled = true;
            btn.textContent = 'Fetching...';
            showLoading(true);
            
            try {
                const response = await axios.get(`/api/binance/klines?symbol=${symbol}&limit=550`);
                if (response.data.success) {
                    showStatus('success', `Live data fetched: ${response.data.rows} rows. Ready for prediction!`);
                    // Automatically load the temp file into the app's context
                    currentDataFile = response.data.file_path;
                    
                    // Fetch data info to update UI limits
                    const infoResponse = await axios.get(`/api/data-info?file_path=${currentDataFile}`);
                    if (infoResponse.data.success) {
                        const info = infoResponse.data.data_info;
                        document.getElementById('data-info-content').innerHTML = `
                            <p><strong>Source:</strong> Live Binance API (${symbol})</p>
                            <p><strong>Rows:</strong> ${info.rows}</p>
                            <p><strong>Timeframe:</strong> ${info.timeframe}</p>
                            <p><strong>Start:</strong> ${info.start_date}</p>
                            <p><strong>End:</strong> ${info.end_date}</p>
                        `;
                        
                        // Update slider
                        const startDate = new Date(info.start_date);
                        const endDate = new Date(info.end_date);
                        updateTimeWindowSlider(startDate, endDate);
                        
                        document.getElementById('predict-btn').disabled = false;
                        
                        // Switch ticker to current symbol
                        document.querySelector('#live-ticker h3').textContent = `${symbol} Live`;
                    }
                } else {
                    showStatus('error', response.data.error);
                }
            } catch (error) {
                showStatus('error', 'Failed to fetch live data: ' + error.message);
            } finally {
                btn.disabled = false;
                btn.textContent = '⚡ Fetch Live Data';
                showLoading(false);
            }
        }
        
        // Function to draw Portfolio Donut Chart
        function drawPortfolioChart(usdtBalance, btcBalance, currentBtcPrice) {
            const btcValueInUsdt = btcBalance * currentBtcPrice;
            const data = [{
                values: [usdtBalance, btcValueInUsdt],
                labels: ['USDT', 'BTC (Value)'],
                type: 'pie',
                hole: .6,
                marker: {
                    colors: ['#10B981', '#F59E0B']
                },
                textinfo: 'percent',
                hoverinfo: 'label+value'
            }];
            
            const layout = {
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                margin: {t: 10, b: 10, l: 10, r: 10},
                showlegend: false,
                font: {color: '#E2E8F0'}
            };
            
            Plotly.newPlot('portfolio-chart', data, layout, {displayModeBar: false});
        }
"""

# Modify checkBinanceBalance to draw the donut chart
balance_update_regex = re.compile(r"document\.getElementById\('usdt-balance'\)\.textContent = usdtBalance\.toFixed\(2\);\s*document\.getElementById\('btc-balance'\)\.textContent = btcBalance\.toFixed\(5\);")

new_balance_logic = """
                    document.getElementById('usdt-balance').textContent = usdtBalance.toFixed(2);
                    document.getElementById('btc-balance').textContent = btcBalance.toFixed(5);
                    
                    // Try to get current BTC price to draw chart
                    let currentBtcPrice = 60000; // fallback
                    const priceText = document.getElementById('ticker-price').textContent;
                    if (priceText && priceText !== '--') {
                        currentBtcPrice = parseFloat(priceText.replace('$', '').replace(/,/g, ''));
                    }
                    drawPortfolioChart(usdtBalance, btcBalance, currentBtcPrice);
"""

if 'drawPortfolioChart' not in content:
    content = content.replace('// Common variables', js_additions + '\n        // Common variables')
    content = balance_update_regex.sub(new_balance_logic, content)


with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("index.html updated successfully with live integration.")
