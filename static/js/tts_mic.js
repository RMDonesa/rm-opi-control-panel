/* Speak (TTS) tab: talk instead of typing. The browser turns speech into text in #tts-input,
   then the chosen voice reads it: after you tap Speak, or by itself with "Speak right away".
   Without speech recognition (Firefox, some iPhone home-screen apps) only a hint is shown. */
(function () {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    const $ = (id) => document.getElementById(id);
    const HINT = 'Tap the mic and talk. Your words appear in the box above.';
    const ERRORS = {
        'not-allowed': 'Microphone is blocked. Allow it for this site in your browser settings.',
        'service-not-allowed': 'Voice input is not available here. Use the mic on your keyboard instead.',
        'language-not-supported': 'This browser cannot listen in that language. Try the other one.',
        'no-speech': "Didn't catch that. Tap the mic and try again.",
        'audio-capture': 'No microphone found.',
        network: 'Voice input needs an internet connection.',
    };

    document.addEventListener('DOMContentLoaded', () => {
        const mic = $('tts-mic'), input = $('tts-input'), lang = $('tts-mic-lang');
        const auto = $('tts-mic-auto'), status = $('tts-mic-status'), label = $('tts-mic-label');
        if (!mic || !input) return;

        function say(text, kind) {
            status.textContent = text;
            status.dataset.kind = kind || '';
        }

        if (!SR) {
            say('Voice input is not available in this browser. Use the mic on your keyboard instead.');
            return;
        }
        $('tts-mic-row').hidden = false;
        $('tts-mic-auto-row').hidden = false;
        say(HINT);

        lang.value = localStorage.getItem('ttsMicLang') === 'fil-PH' ? 'fil-PH' : 'en-PH';
        auto.checked = localStorage.getItem('ttsMicAuto') === '1';
        lang.addEventListener('change', () => { cancel(); localStorage.setItem('ttsMicLang', lang.value); });
        auto.addEventListener('change', () => localStorage.setItem('ttsMicAuto', auto.checked ? '1' : '0'));

        let rec = null;

        function setListening(on) {
            mic.setAttribute('aria-pressed', on ? 'true' : 'false');
            label.textContent = on ? 'Stop listening' : 'Talk';
        }

        // Drop the current recording. Late events from it are ignored (they check rec !== r).
        function cancel() {
            if (!rec) return;
            const r = rec;
            rec = null;
            setListening(false);
            say(HINT);
            try { r.abort(); } catch (e) { /* already stopped */ }
        }

        function start() {
            const r = new SR();
            const before = input.value.trim();      // keep what is already in the box
            let heard = '', failed = false;
            r.lang = lang.value;
            r.interimResults = true;                // words appear while you speak
            r.continuous = false;                   // stops by itself after a pause

            r.onstart = () => { if (rec === r) say('Listening… start talking', 'busy'); };
            r.onresult = (e) => {
                if (rec !== r) return;
                let text = '';
                for (let i = 0; i < e.results.length; i++) text += e.results[i][0].transcript;
                heard = text.trim();
                input.value = before && heard ? before + ' ' + heard : before || heard;
            };
            r.onerror = (e) => {
                if (rec !== r) return;
                failed = true;
                say(ERRORS[e.error] || 'Voice input failed. Try again or type it.', 'error');
            };
            r.onend = () => {
                if (rec !== r) return;
                rec = null;
                setListening(false);
                if (failed) return;                 // never speak a half-heard sentence
                if (!heard) say(ERRORS['no-speech'], 'error');
                else if (auto.checked && !$('btn-main-tts').disabled) {
                    say('Heard you. Sending it to the voice.');
                    window.dispatchTtsAnnouncement();
                } else say('Check the text, then tap the speak button.');
            };

            const player = $('phone-audio-player');
            if (player) player.pause();             // or the mic hears this device talking
            rec = r;
            setListening(true);
            say('Starting the microphone…', 'busy');
            try { r.start(); } catch (e) { cancel(); say('Voice input failed. Try again or type it.', 'error'); }
        }

        mic.addEventListener('click', () => {
            if (rec) rec.stop();                    // second tap: finish and use what was heard
            else start();
        });
        // Typing, Speak, Stop or leaving the page ends listening, so late words cannot refill the box.
        input.addEventListener('input', cancel);
        document.querySelectorAll('#tts-tab .speak-actions button')
            .forEach((b) => b.addEventListener('click', cancel, true));
        document.addEventListener('visibilitychange', () => { if (document.hidden) cancel(); });
        new MutationObserver(() => { if ($('tts-tab').classList.contains('hidden')) cancel(); })
            .observe($('tts-tab'), { attributes: true, attributeFilter: ['class'] });
    });
})();
