import re

with open('d:/Coding/Kronos/webui/templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

css_addition = """
        /* Modern Time Picker */
        .modern-date-input {
            background: rgba(11, 14, 20, 0.8);
            border: 1px solid rgba(59, 130, 246, 0.3);
            color: var(--text-primary);
            padding: 10px 15px;
            border-radius: 8px;
            width: 100%;
            font-family: 'Inter', sans-serif;
            transition: all 0.3s ease;
            cursor: pointer;
            box-sizing: border-box;
        }
        .modern-date-input:focus {
            border-color: var(--neon-blue);
            box-shadow: 0 0 10px rgba(59, 130, 246, 0.2);
            outline: none;
        }
        .modern-date-input::-webkit-calendar-picker-indicator {
            filter: invert(1);
            cursor: pointer;
        }
        .timeline-visual {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-top: 10px;
        }
        .timeline-point {
            text-align: center;
            min-width: 100px;
        }
        .point-label {
            font-size: 0.75rem;
            text-transform: uppercase;
            color: var(--text-secondary);
            letter-spacing: 1px;
            margin-bottom: 6px;
        }
        .point-value {
            font-size: 1rem;
            font-weight: 600;
            color: var(--text-primary);
        }
        .timeline-line {
            flex: 1;
            height: 2px;
            background: linear-gradient(90deg, rgba(59, 130, 246, 0.8), rgba(168, 85, 247, 0.8));
            margin: 0 15px;
            position: relative;
            top: 2px;
            box-shadow: 0 0 8px rgba(168, 85, 247, 0.4);
        }
        .timeline-duration {
            position: absolute;
            top: -24px;
            left: 50%;
            transform: translateX(-50%);
            background: var(--bg-dark);
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 0.75rem;
            color: #A855F7;
            border: 1px solid rgba(168, 85, 247, 0.3);
            white-space: nowrap;
            font-weight: 500;
        }
"""
if '.modern-date-input' not in content:
    content = content.replace('/* Custom scrollbar */', css_addition + '\n        /* Custom scrollbar */')


old_html = """                    <div class="time-window-info" style="display: flex; gap: 15px; align-items: center; margin-bottom: 15px; background: rgba(0,0,0,0.2); padding: 10px; border-radius: 6px;">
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

new_html = """                    <div class="modern-time-picker" style="margin-bottom: 25px; background: rgba(21, 26, 34, 0.6); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 15px;">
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
                    </div>"""

if 'modern-time-picker' not in content:
    content = content.replace(old_html, new_html)


old_js_update = """            // Update display information
            document.getElementById('window-start').textContent = `Start: ${startDate.toLocaleString()}`;
            document.getElementById('window-end').textContent = `End: ${endDate.toLocaleString()}`;
            
            // Sync Date picker"""

new_js_update = """            // Update display information
            document.getElementById('window-start').textContent = startDate.toLocaleDateString();
            document.getElementById('window-end').textContent = endDate.toLocaleDateString();
            
            // Sync Date picker"""

if old_js_update in content:
    content = content.replace(old_js_update, new_js_update)

with open('d:/Coding/Kronos/webui/templates/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Modern time picker UI implemented.")
