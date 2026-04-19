import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update CSS to include input[type="date"]
content = content.replace('input[type="number"], select {', 'input[type="number"], select, input[type="date"] {')

# 2. Add the exact start date input to the HTML
old_info_html = """                    <div class="time-window-info">
                        <span id="window-start">Start: --</span>
                        <span id="window-end">End: --</span>
                        <span id="window-size">Window Size: 400+120=520 data points</span>
                    </div>"""

new_info_html = """                    <div class="time-window-info" style="display: flex; gap: 15px; align-items: center; margin-bottom: 15px; background: rgba(0,0,0,0.2); padding: 10px; border-radius: 6px;">
                        <div style="flex: 1;">
                            <label for="exact-start-date" style="display: block; font-size: 0.9rem; margin-bottom: 5px; color: var(--neon-blue);">🗓️ Exact Start Date:</label>
                            <input type="date" id="exact-start-date" onchange="updateSliderFromDate()" title="Pick the start date. The end date is automatically +21 days (520 hours).">
                        </div>
                        <div style="flex: 1; display: flex; flex-direction: column; gap: 4px;">
                            <span id="window-start" style="font-weight: bold;">Start: --</span>
                            <span id="window-end" style="color: var(--text-secondary);">End: --</span>
                            <span id="window-size" style="color: var(--neon-purple); font-size: 0.85rem;">Window Fixed: 520 points (~21 days)</span>
                        </div>
                    </div>"""

if old_info_html in content:
    content = content.replace(old_info_html, new_info_html)

# 3. Add updateSliderFromDate function and modify updateSliderFromHandles to sync the date picker
js_additions = """
        // Update slider based on Exact Date input
        function updateSliderFromDate() {
            if (!sliderData) return;
            const dateStr = document.getElementById('exact-start-date').value;
            if (!dateStr) return;
            
            // Adjust for local time to match date string strictly
            const targetDate = new Date(dateStr + 'T00:00:00');
            const totalTime = sliderData.endDate.getTime() - sliderData.startDate.getTime();
            const timeDiff = targetDate.getTime() - sliderData.startDate.getTime();
            
            let percentage = timeDiff / totalTime;
            
            // Calculate window percentage
            const windowSize = 520;
            const totalRows = sliderData.totalRows || 1000;
            const windowPercentage = windowSize / totalRows;
            
            // Clamp
            if (percentage < 0) percentage = 0;
            if (percentage + windowPercentage > 1) percentage = 1 - windowPercentage;
            
            updateStartHandle(percentage);
            // End handle is automatically updated inside updateStartHandle, but let's be explicit
            updateSliderFromHandles();
        }
"""

if 'updateSliderFromDate()' not in content:
    content = content.replace('// Update slider based on input fields', js_additions + '\n        // Update slider based on input fields')

# Sync date picker inside updateSliderFromHandles
old_sync = """            // Update display information
            document.getElementById('window-start').textContent = `Start: ${startDate.toLocaleDateString()}`;
            document.getElementById('window-end').textContent = `End: ${endDate.toLocaleDateString()}`;"""

new_sync = """            // Update display information
            document.getElementById('window-start').textContent = `Start: ${startDate.toLocaleString()}`;
            document.getElementById('window-end').textContent = `End: ${endDate.toLocaleString()}`;
            
            // Sync Date picker
            const dateInput = document.getElementById('exact-start-date');
            if (dateInput && document.activeElement !== dateInput) {
                const yyyy = startDate.getFullYear();
                const mm = String(startDate.getMonth() + 1).padStart(2, '0');
                const dd = String(startDate.getDate()).padStart(2, '0');
                dateInput.value = `${yyyy}-${mm}-${dd}`;
            }"""

if old_sync in content:
    content = content.replace(old_sync, new_sync)

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Date picker added to index.html successfully.")
