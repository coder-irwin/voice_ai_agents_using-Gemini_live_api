/**
 * frontend/settings.js
 * --------------------
 * Controls the settings panel overlay:
 *   - Voice Personality radio buttons (Feature 2)
 *   - Voice Speed dropdown (Feature 3)
 *
 * Reads and writes preferences via window.VoicePreferences (voicePreferences.js).
 * Dispatches custom events so index.html can react to changes in real-time.
 */

(function () {
    'use strict';

    // Guard: wait for DOM + VoicePreferences to be ready
    document.addEventListener('DOMContentLoaded', initSettings);

    function initSettings() {
        const VP = window.VoicePreferences;
        if (!VP) {
            console.error('[settings.js] VoicePreferences not loaded.');
            return;
        }

        // -----------------------------------------------------------------
        // Inject settings panel HTML into the document
        // -----------------------------------------------------------------
        const panel = document.createElement('div');
        panel.id = 'settingsPanel';
        panel.innerHTML = buildPanelHTML(VP);
        document.body.appendChild(panel);

        // Gear icon trigger (already in index.html — we wire the click here)
        const gearBtn = document.getElementById('settingsGearBtn');
        const closeBtn = document.getElementById('settingsCloseBtn');

        if (gearBtn) gearBtn.addEventListener('click', openPanel);
        if (closeBtn) closeBtn.addEventListener('click', closePanel);

        // Close on overlay backdrop click
        panel.addEventListener('click', (e) => {
            if (e.target === panel) closePanel();
        });

        // -----------------------------------------------------------------
        // Personality radio buttons
        // -----------------------------------------------------------------
        const radios = panel.querySelectorAll('input[name="personality"]');
        radios.forEach(radio => {
            radio.addEventListener('change', () => {
                VP.setPersonality(radio.value);
                updatePersonalityHighlight(panel, radio.value);
                dispatchPreferenceChange('personality', radio.value);
            });
        });

        // -----------------------------------------------------------------
        // Speed dropdown
        // -----------------------------------------------------------------
        const speedSelect = document.getElementById('speedSelect');
        if (speedSelect) {
            speedSelect.addEventListener('change', () => {
                const rate = parseFloat(speedSelect.value);
                VP.setSpeed(rate);
                dispatchPreferenceChange('speed', rate);
            });
        }

        // -----------------------------------------------------------------
        // Restore saved values on load
        // -----------------------------------------------------------------
        restoreSettings(panel, VP);
    }

    // -----------------------------------------------------------------------
    // HTML builder
    // -----------------------------------------------------------------------

    function buildPanelHTML(VP) {
        const personalities = VP.PERSONALITIES;
        const currentPersonality = VP.getPersonality();
        const currentSpeed = VP.getSpeed();

        const radioItems = Object.entries(personalities).map(([key, { label, emoji }]) => {
            const checked = key === currentPersonality ? 'checked' : '';
            return `
            <label class="personality-option ${checked ? 'selected' : ''}" for="p-${key}">
                <input type="radio" id="p-${key}" name="personality" value="${key}" ${checked}>
                <span class="personality-icon">${emoji}</span>
                <span class="personality-label">${label}</span>
                <span class="personality-check">✓</span>
            </label>`;
        }).join('');

        const speedOptions = VP.SPEED_OPTIONS.map(({ value, label }) => {
            const selected = value === currentSpeed ? 'selected' : '';
            return `<option value="${value}" ${selected}>${label}</option>`;
        }).join('');

        return `
        <div class="settings-overlay" id="settingsOverlay">
            <div class="settings-drawer" id="settingsDrawer" role="dialog" aria-label="Settings">
                <div class="settings-header">
                    <div class="settings-title">
                        <span class="settings-title-icon">⚙️</span>
                        <span>Settings</span>
                    </div>
                    <button id="settingsCloseBtn" class="settings-close-btn" aria-label="Close settings">✕</button>
                </div>

                <div class="settings-body">

                    <!-- ── Voice Personality ── -->
                    <section class="settings-section" aria-labelledby="personality-heading">
                        <h3 id="personality-heading" class="settings-section-title">
                            <span>🎭</span> Voice Personality
                        </h3>
                        <p class="settings-section-desc">Shapes how the assistant communicates with you.</p>
                        <div class="personality-grid" role="radiogroup" aria-labelledby="personality-heading">
                            ${radioItems}
                        </div>
                    </section>

                    <div class="settings-divider"></div>

                    <!-- ── Voice Speed ── -->
                    <section class="settings-section" aria-labelledby="speed-heading">
                        <h3 id="speed-heading" class="settings-section-title">
                            <span>🎚️</span> Voice Speed
                        </h3>
                        <p class="settings-section-desc">Controls how fast the assistant speaks.</p>
                        <div class="speed-control">
                            <label for="speedSelect" class="speed-label">Playback Rate</label>
                            <select id="speedSelect" class="speed-select" aria-label="Voice speed">
                                ${speedOptions}
                            </select>
                        </div>
                    </section>

                    <div class="settings-divider"></div>

                    <!-- ── Info note ── -->
                    <p class="settings-note">
                        🔒 Preferences are saved in your browser and restored automatically on reload.
                        Changes take effect on the next session.
                    </p>
                </div>
            </div>
        </div>`;
    }

    // -----------------------------------------------------------------------
    // Helpers
    // -----------------------------------------------------------------------

    function openPanel() {
        const overlay = document.getElementById('settingsOverlay');
        if (overlay) {
            overlay.classList.add('open');
            document.body.style.overflow = 'hidden';
        }
    }

    function closePanel() {
        const overlay = document.getElementById('settingsOverlay');
        if (overlay) {
            overlay.classList.remove('open');
            document.body.style.overflow = '';
        }
    }

    function restoreSettings(panel, VP) {
        // Personality
        const savedPersonality = VP.getPersonality();
        const radio = panel.querySelector(`input[value="${savedPersonality}"]`);
        if (radio) {
            radio.checked = true;
            updatePersonalityHighlight(panel, savedPersonality);
        }

        // Speed
        const speedSelect = document.getElementById('speedSelect');
        if (speedSelect) {
            speedSelect.value = String(VP.getSpeed());
        }
    }

    function updatePersonalityHighlight(panel, selectedKey) {
        panel.querySelectorAll('.personality-option').forEach(label => {
            label.classList.toggle('selected', label.htmlFor === `p-${selectedKey}`);
        });
    }

    /** Dispatch a CustomEvent so index.html can listen for live updates. */
    function dispatchPreferenceChange(type, value) {
        document.dispatchEvent(new CustomEvent('novavoice:preferenceChanged', {
            detail: { type, value },
        }));
    }

    // Expose open/close for external callers
    window.SettingsPanel = { open: openPanel, close: closePanel };

})();
