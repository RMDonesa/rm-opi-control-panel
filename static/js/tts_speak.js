// Speak (TTS) tab: collapsible "Adjust voice" panel.
// The default voice/speed for everyone is the one saved on the Alerts tab (POST /api/alerts).
// Picking a voice or speed here only changes this page until "Use default" or a reload.
(function () {
    const $ = (id) => document.getElementById(id);
    let picked = false; // user changed voice/speed on this page

    const isAdmin = () => localStorage.getItem('userRole') === 'admin';

    function rateText(v) {
        const n = parseInt(v, 10) || 0;
        if (n === 0) return 'Normal';
        return n > 0 ? `+${n}%` : `${n}%`;
    }

    function voiceName() {
        const sel = $('tts-voice');
        const opt = sel && sel.selectedOptions[0];
        return opt ? opt.textContent.split('—')[0].trim() : '--';
    }

    function updateSummary() {
        const el = $('speak-voice-summary');
        if (!el) return;
        const vol = $('tts-volume') ? $('tts-volume').value : 100;
        el.textContent = `${voiceName()}, ${rateText($('tts-rate') && $('tts-rate').value).toLowerCase()} speed, ${vol}% volume`;
        const badge = $('speak-voice-custom');
        if (badge) badge.classList.toggle('hidden', !picked);
    }

    function setRate(v) {
        const n = parseRateNum(v);
        if ($('tts-rate')) $('tts-rate').value = n;
        updateRateLabel('tts-rate-display', n);
    }

    function applyRole() {
        const admin = isAdmin();
        document.querySelectorAll('[data-speak-admin]').forEach(el => el.classList.toggle('hidden', !admin));
        if ($('tts-volume')) $('tts-volume').disabled = !admin;
        if ($('tts-volume-lock')) $('tts-volume-lock').classList.toggle('hidden', admin);
    }

    function applyDefaults(d) {
        if (!picked) {
            if (d.tts_voice && $('tts-voice')) $('tts-voice').value = d.tts_voice;
            if (d.tts_rate !== undefined) setRate(d.tts_rate);
        }
        if (d.tts_volume !== undefined && $('tts-volume')) {
            $('tts-volume').value = d.tts_volume;
            if ($('tts-vol-display')) $('tts-vol-display').textContent = d.tts_volume + '%';
        }
        updateSummary();
    }

    // Called each time the Speak tab opens (scripts.js tab hooks).
    window.loadSpeakDefaults = function () {
        applyRole();
        fetch('/api/alerts')
            .then(r => (r.ok ? r.json() : Promise.reject(r.status)))
            .then(applyDefaults)
            .catch(() => {
                updateSummary();
                const el = $('speak-voice-summary');
                if (el && !picked) el.textContent = `${voiceName()} (default not loaded)`;
            });
    };

    window.onSpeakVoicePick = function () { picked = true; updateSummary(); };
    window.onSpeakRatePick = function (v) { picked = true; setRate(v); updateSummary(); };
    window.resetSpeakVoice = function () { picked = false; window.loadSpeakDefaults(); };
    window.updateSpeakSummary = updateSummary;

    // Admin "Set as default" here = same as Save Voice on the Alerts tab.
    window.saveSpeakAsDefault = function () { saveVoiceSetting('tts-voice'); };
    window.onSpeakDefaultSaved = function () { picked = false; updateSummary(); };

    // Safari only lets a player make sound if it was first started by a tap. Speech arrives seconds
    // after the tap (or after you stop talking), so the first tap on this tab plays a silent clip.
    function silentClip() {
        const n = 800, le = (v, b) => Array.from({ length: b }, (_, i) => String.fromCharCode((v >> (8 * i)) & 255)).join('');
        return 'data:audio/wav;base64,' + btoa('RIFF' + le(36 + n, 4) + 'WAVEfmt ' + le(16, 4) + le(1, 2) + le(1, 2) +
            le(8000, 4) + le(8000, 4) + le(1, 2) + le(8, 2) + 'data' + le(n, 4) + String.fromCharCode(128).repeat(n));
    }

    function unlockSound() {
        const player = $('phone-audio-player');
        if (!player || player.src) return;      // already started by a tap once
        player.src = silentClip();
        const started = player.play();
        if (started) started.catch(() => {});   // replaced by real audio, or still blocked
    }

    document.addEventListener('DOMContentLoaded', () => {
        if ($('tts-tab')) $('tts-tab').addEventListener('click', unlockSound, true);
        if ($('tts-input')) $('tts-input').addEventListener('input', () => {
            if (!$('btn-main-tts').disabled) renderSpeakButton();   // edited text drops "Tap to play"
        });
        const panel = $('speak-voice-panel');
        if (!panel) return;
        panel.open = localStorage.getItem('speakPanelOpen') === '1';
        panel.addEventListener('toggle', () => localStorage.setItem('speakPanelOpen', panel.open ? '1' : '0'));
        updateSummary();
    });
})();
