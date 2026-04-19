with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# The duplicate block starts with this marker and ends just before the final DOMContentLoaded
start_marker = "\n        // ===== LIVE CLOCK (already defined above) =====\n        // function startLiveClock() {"
end_marker = "\n        document.addEventListener('DOMContentLoaded', () => {\n            checkBinanceConfig();\n            fetchLiveTicker();\n            setInterval(fetchLiveTicker, 10000); // Update every 10s\n        });"

start_idx = content.find(start_marker)
end_idx   = content.find(end_marker)

if start_idx > 0 and end_idx > start_idx:
    # Remove from start_marker to just before end_marker
    content = content[:start_idx] + content[end_idx:]
    print(f"Removed {end_idx - start_idx} chars of duplicate code.")
else:
    print(f"start_idx={start_idx}, end_idx={end_idx} — pattern not found as expected, skipping.")

# Also ensure the final DCL has startLiveClock + fetchMarketOverview
old_final_dcl = """        document.addEventListener('DOMContentLoaded', () => {
            checkBinanceConfig();
            fetchLiveTicker();
            setInterval(fetchLiveTicker, 10000); // Update every 10s
        });"""
new_final_dcl = """        document.addEventListener('DOMContentLoaded', () => {
            startLiveClock();
            fetchLiveTicker();
            setInterval(fetchLiveTicker, 10000);
            fetchMarketOverview();
            setInterval(fetchMarketOverview, 30000);
            checkBinanceConfig();
        });"""
if old_final_dcl in content:
    content = content.replace(old_final_dcl, new_final_dcl)
    print("Final DOMContentLoaded updated.")

# Also remove the duplicate DOMContentLoaded from phase1_js that injected startLiveClock inside the original DCL
# Check how many DOMContentLoaded listeners we have now
count = content.count("document.addEventListener('DOMContentLoaded'")
print(f"DOMContentLoaded count after fix: {count}")

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print(f"Done. Total lines: {content.count(chr(10))}")
