import re

html_file = 'd:/Coding/Kronos/webui/templates/index.html'

with open(html_file, 'r', encoding='utf-8') as f:
    content = f.read()

new_css = """<link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/axios/dist/axios.min.js"></script>
    <style>
        :root {
            --bg-color: #0B0E14;
            --surface-color: #151A22;
            --surface-hover: #1E2532;
            --border-color: #2B3342;
            --text-primary: #E2E8F0;
            --text-secondary: #94A3B8;
            --accent-glow: rgba(99, 102, 241, 0.5);
            --neon-green: #10B981;
            --neon-red: #EF4444;
            --neon-purple: #8B5CF6;
            --neon-blue: #3B82F6;
            --neon-orange: #F59E0B;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Inter', sans-serif;
        }

        body {
            background-color: var(--bg-color);
            color: var(--text-primary);
            min-height: 100vh;
        }

        .container {
            max-width: 1500px;
            margin: 0 auto;
            padding: 30px 20px;
        }

        .header {
            text-align: center;
            margin-bottom: 40px;
        }

        .header h1 {
            font-size: 2.8rem;
            font-weight: 700;
            background: linear-gradient(to right, #60A5FA, #A78BFA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
            letter-spacing: -0.02em;
        }

        .header p {
            font-size: 1.1rem;
            color: var(--text-secondary);
        }

        .main-content {
            display: grid;
            grid-template-columns: 380px 1fr;
            gap: 25px;
            margin-bottom: 30px;
        }

        .control-panel, .chart-container {
            background: var(--surface-color);
            border-radius: 16px;
            padding: 25px;
            border: 1px solid var(--border-color);
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .control-panel:hover, .chart-container:hover {
            box-shadow: 0 10px 40px rgba(0,0,0,0.6), 0 0 15px rgba(59, 130, 246, 0.05);
        }

        h2 {
            color: var(--text-primary);
            margin-bottom: 20px;
            font-size: 1.3rem;
            font-weight: 600;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 15px;
        }

        h3 {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 12px;
            color: var(--text-primary);
        }

        .form-group {
            margin-bottom: 20px;
        }

        .form-group label {
            display: block;
            margin-bottom: 8px;
            font-size: 0.9rem;
            font-weight: 500;
            color: var(--text-secondary);
        }

        .form-group select,
        .form-group input {
            width: 100%;
            padding: 12px 15px;
            background: #0B0E14;
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            border-radius: 8px;
            font-size: 14px;
            transition: all 0.3s ease;
        }

        .form-group select:focus,
        .form-group input:focus {
            outline: none;
            border-color: var(--neon-blue);
            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
        }

        input[type=range] {
            -webkit-appearance: none;
            width: 70%;
            background: transparent;
        }
        input[type=range]::-webkit-slider-thumb {
            -webkit-appearance: none;
            height: 16px;
            width: 16px;
            border-radius: 50%;
            background: var(--neon-purple);
            cursor: pointer;
            margin-top: -6px;
            box-shadow: 0 0 10px var(--neon-purple);
        }
        input[type=range]::-webkit-slider-runnable-track {
            width: 100%;
            height: 4px;
            cursor: pointer;
            background: var(--border-color);
            border-radius: 2px;
        }

        .form-group span {
            display: inline-block;
            min-width: 40px;
            font-weight: 600;
            color: var(--neon-purple);
            text-align: right;
        }

        .form-text {
            font-size: 0.8rem;
            color: var(--text-secondary);
            margin-top: 6px;
            display: block;
        }

        .btn {
            background: var(--surface-hover);
            color: var(--text-primary);
            border: 1px solid var(--border-color);
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            margin-bottom: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }

        .btn:hover {
            transform: translateY(-2px);
            background: #232D3F;
            border-color: var(--text-secondary);
        }

        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none !important;
            box-shadow: none !important;
        }

        .btn-success {
            background: rgba(16, 185, 129, 0.1);
            color: var(--neon-green);
            border-color: rgba(16, 185, 129, 0.3);
        }
        .btn-success:hover {
            background: rgba(16, 185, 129, 0.2);
            border-color: var(--neon-green);
            box-shadow: 0 0 15px rgba(16, 185, 129, 0.3);
        }

        .btn-warning {
            background: rgba(245, 158, 11, 0.1);
            color: var(--neon-orange);
            border-color: rgba(245, 158, 11, 0.3);
        }
        .btn-warning:hover {
            background: rgba(245, 158, 11, 0.2);
            border-color: var(--neon-orange);
            box-shadow: 0 0 15px rgba(245, 158, 11, 0.3);
        }

        .btn-primary {
            background: rgba(59, 130, 246, 0.1);
            color: var(--neon-blue);
            border-color: rgba(59, 130, 246, 0.3);
        }
        .btn-primary:hover {
            background: rgba(59, 130, 246, 0.2);
            border-color: var(--neon-blue);
            box-shadow: 0 0 15px rgba(59, 130, 246, 0.3);
        }

        .btn-purple {
            background: rgba(139, 92, 246, 0.1);
            color: var(--neon-purple);
            border-color: rgba(139, 92, 246, 0.3);
        }
        .btn-purple:hover {
            background: rgba(139, 92, 246, 0.2);
            border-color: var(--neon-purple);
            box-shadow: 0 0 15px rgba(139, 92, 246, 0.3);
        }

        .status {
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 0.9rem;
            font-weight: 500;
        }
        .status.success { background: rgba(16, 185, 129, 0.1); color: var(--neon-green); border: 1px solid rgba(16, 185, 129, 0.2); }
        .status.error { background: rgba(239, 68, 68, 0.1); color: var(--neon-red); border: 1px solid rgba(239, 68, 68, 0.2); }
        .status.info { background: rgba(59, 130, 246, 0.1); color: var(--neon-blue); border: 1px solid rgba(59, 130, 246, 0.2); }
        .status.warning { background: rgba(245, 158, 11, 0.1); color: var(--neon-orange); border: 1px solid rgba(245, 158, 11, 0.2); }

        .time-window-container {
            background: rgba(0,0,0,0.2);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .time-window-info { display: flex; justify-content: space-between; margin-bottom: 15px; font-size: 12px; color: var(--text-secondary); }
        .slider-track { height: 4px; background: var(--border-color); border-radius: 2px; position: relative; margin: 15px 0; }
        .slider-selection { position: absolute; height: 100%; background: var(--neon-blue); border-radius: 2px; }
        .slider-handle { 
            position: absolute; top: -6px; width: 16px; height: 16px; 
            background: white; border-radius: 50%; cursor: pointer; 
            box-shadow: 0 0 10px rgba(59, 130, 246, 0.5); border: 2px solid var(--neon-blue);
        }
        .slider-labels { display: flex; justify-content: space-between; font-size: 11px; color: var(--text-secondary); margin-top: 5px; }

        .data-info, .model-info {
            background: rgba(0,0,0,0.2);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 20px;
        }

        .data-info p, .model-info p { color: var(--text-secondary); font-size: 0.9rem; margin-bottom: 4px; }
        .data-info strong, .model-info strong { color: var(--text-primary); font-weight: 600; }

        .glass-panel {
            background: rgba(255, 255, 255, 0.02);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
        }

        .balance-box {
            background: #0B0E14;
            border: 1px solid var(--border-color);
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }
        .balance-box div:first-child { color: var(--text-secondary); font-size: 0.85rem; margin-bottom: 5px; }
        .balance-box div:last-child { color: var(--text-primary); font-size: 1.2rem; font-weight: 600; }

        .recommendation-box {
            background: rgba(16, 185, 129, 0.05);
            border-left: 4px solid var(--neon-green);
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 20px;
            font-size: 0.95rem;
        }

        .comparison-section { background: rgba(0,0,0,0.2); border: 1px solid var(--border-color); border-radius: 8px; padding: 20px; margin-top: 20px; }
        .comparison-info { background: #0B0E14; border: 1px solid var(--border-color); border-radius: 6px; padding: 15px; margin-bottom: 15px; }
        .comparison-info p { color: var(--text-secondary); margin-bottom: 5px; }
        .comparison-info strong { color: var(--text-primary); }

        .error-stats { display: flex; gap: 15px; margin: 20px 0; }
        .error-stat {
            flex: 1;
            background: #0B0E14;
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 15px;
            text-align: center;
        }
        .error-stat h4 { font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 8px; }
        .error-stat .value { font-size: 1.5rem; font-weight: 700; color: var(--neon-blue); }
        .error-stat .unit { font-size: 0.75rem; color: var(--text-secondary); }

        table.comparison-table { width: 100%; border-collapse: collapse; margin-top: 15px; font-size: 0.85rem; }
        table.comparison-table th { background: #0B0E14; padding: 10px; border: 1px solid var(--border-color); color: var(--text-secondary); font-weight: 500; }
        table.comparison-table td { padding: 10px; border: 1px solid var(--border-color); color: var(--text-primary); text-align: center; }

        .spinner {
            border: 3px solid rgba(255,255,255,0.1);
            border-top: 3px solid var(--neon-purple);
            border-radius: 50%;
            width: 30px;
            height: 30px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .loading { display: none; text-align: center; padding: 20px; color: var(--text-secondary); font-size: 0.9rem; }
        .loading.show { display: block; }
        
        #chart {
            width: 100%;
            height: 600px;
        }
        
        @media (max-width: 1024px) {
            .main-content { grid-template-columns: 1fr; }
            .error-stats, .flex-gap { flex-direction: column; }
        }
    </style>"""

# Replace everything from <script src="https://cdn.plot.ly/plotly-latest.min.js"> up to </style>
pattern = re.compile(r'<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>.*?</style>', re.DOTALL)
new_content = pattern.sub(new_css, content)

# Next, clean up the inline styles that were hardcoded earlier (like backgrounds, borders, colors) that override our dark theme.
# Remove inline styles for Binance API Setup
new_content = new_content.replace('style="background: #fff8f1; padding: 15px; border-radius: 8px; border: 1px solid #fbd38d; margin-bottom: 20px;"', 'class="glass-panel"')
new_content = new_content.replace('style="margin-top: 0; color: #dd6b20;"', 'style="color: var(--neon-orange);"')
new_content = new_content.replace('style="background: #fed7d7; color: #c53030; padding: 3px 8px; border-radius: 4px; font-size: 0.8rem; font-weight: bold;"', 'style="background: rgba(239, 68, 68, 0.1); color: var(--neon-red); padding: 3px 8px; border-radius: 4px; font-size: 0.8rem; font-weight: bold;"')
new_content = new_content.replace('style="margin-top: 10px; width: 100%; background: #ed8936; border-color: #ed8936; color: white;"', '')

# Trading section inline styles
new_content = new_content.replace('style="display: none; background: #ebf8ff; border: 1px solid #90cdf4; border-radius: 8px; padding: 20px; margin-top: 20px; margin-bottom: 20px;"', 'style="display: none;" class="glass-panel"')
new_content = new_content.replace('style="color: #2b6cb0; margin-top: 0;"', 'style="color: var(--neon-blue); margin-top: 0;"')
new_content = new_content.replace('style="display: flex; gap: 20px; margin-bottom: 15px;"', 'class="flex-gap" style="display: flex; gap: 20px; margin-bottom: 15px;"')
new_content = new_content.replace('style="background: white; padding: 10px; border-radius: 4px; flex: 1;"', 'class="balance-box"')
new_content = new_content.replace('style="background: #e6fffa; border-left: 4px solid #38b2ac; padding: 10px; margin-bottom: 15px;"', 'class="recommendation-box"')
new_content = new_content.replace('style="width: 100%; padding: 8px; border-radius: 4px;"', '')
new_content = new_content.replace('style="width: 100%; font-size: 1.2rem; padding: 12px; margin-top: 10px; background: #2b6cb0; border-color: #2b6cb0; color: white;"', 'style="font-size: 1.1rem; padding: 12px; margin-top: 10px;"')

# PnL Simulator inline styles
new_content = new_content.replace('style="background: #e6fffa; border: 1px solid #81e6d9; border-radius: 8px; padding: 20px; margin-top: 20px; margin-bottom: 20px;"', 'class="glass-panel"')
new_content = new_content.replace('style="margin-top: 0; color: #234e52;"', 'style="margin-top: 0; color: var(--neon-green);"')
new_content = new_content.replace('style="color: #2c7a7b; margin-bottom: 15px;"', 'style="color: var(--text-secondary); margin-bottom: 15px;"')
new_content = new_content.replace('style="flex: 1; background: white; padding: 15px; border-radius: 6px; text-align: center;"', 'class="balance-box"')
new_content = new_content.replace('style="font-size: 0.9rem; color: #718096; margin-bottom: 5px;"', 'style="font-size: 0.9rem; color: var(--text-secondary); margin-bottom: 5px;"')
new_content = new_content.replace('style="font-size: 1.2rem; font-weight: bold; color: #2d3748;"', 'style="font-size: 1.2rem; font-weight: bold; color: var(--text-primary);"')
new_content = new_content.replace('style="flex: 1; background: white; padding: 15px; border-radius: 6px; text-align: center; border: 2px solid #cbd5e0;"', 'class="balance-box" style="border: 2px solid var(--border-color);"')

# General Button class updates to use new colors
new_content = new_content.replace('class="btn btn-secondary"', 'class="btn btn-purple"')
new_content = new_content.replace('class="btn btn-success"', 'class="btn btn-success"')

with open(html_file, 'w', encoding='utf-8') as f:
    f.write(new_content)
print("CSS Replaced successfully.")
