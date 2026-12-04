/* Spotify search box: speak a song instead of typing (browser speech-to-text).
   Hidden where the browser has no speech recognition (Firefox, some iPhone home-screen apps). */
(function () {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const $ = (id) => document.getElementById(id);
  const status = (t, k) => window.spSetStatus && window.spSetStatus(t, k);
  const ERRORS = {
    'not-allowed': 'Microphone is blocked. Allow it for this site in your browser settings.',
    'service-not-allowed': 'Voice input is not available here. Use the keyboard mic instead.',
    'no-speech': "Didn't catch that. Tap the mic and try again.",
    'audio-capture': 'No microphone found.',
    network: 'Voice input needs an internet connection.',
  };

  document.addEventListener('DOMContentLoaded', () => {
    const mic = $('sp-mic'), input = $('sp-query'), field = $('sp-field');
    if (!SR || !mic || !input) return;
    mic.hidden = false;
    field.classList.add('has-mic');

    let rec = null, heard = '', failed = false;

    function setListening(on) {
      mic.setAttribute('aria-pressed', on ? 'true' : 'false');
      mic.setAttribute('aria-label', on ? 'Stop listening' : 'Say a song, artist or playlist');
    }

    function start() {
      rec = new SR();
      rec.lang = 'en-PH';            // copes better with Filipino names
      rec.interimResults = true;     // words appear while you speak
      rec.continuous = false;        // stops by itself after a pause
      heard = ''; failed = false;

      rec.onstart = () => { setListening(true); status('Listening… say a song, artist or playlist', 'busy'); };
      rec.onresult = (e) => {
        let text = '';
        for (let i = 0; i < e.results.length; i++) text += e.results[i][0].transcript;
        input.value = heard = text.trim();   // also kept if you tap the mic again to stop early
      };
      rec.onerror = (e) => {
        failed = true;
        if (e.error !== 'aborted') status(ERRORS[e.error] || 'Voice input failed. Try again or type it.', 'error');
      };
      rec.onend = () => {
        setListening(false);
        rec = null;
        if (heard && window.spotifyPlay) window.spotifyPlay();     // same as pressing Play
        else if (!failed) status("Didn't catch that. Tap the mic and try again.", 'error');
      };
      try { rec.start(); } catch (e) { setListening(false); rec = null; }
    }

    mic.addEventListener('click', () => {
      if (rec) { rec.stop(); return; }   // second tap: stop and use what was heard
      start();
    });
  });
})();
