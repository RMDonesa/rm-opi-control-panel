/* Sends TV browsers (LG webOS and similar) to the light /tv page once signed in.
   /?full=1 keeps this device on the full dashboard (cookie tv_mode=off);
   /?tv=1 forces TV mode on any device and clears that cookie. */
(function (root) {
  const TV_UA = /Web0S|webOS|SmartTV|SMART-TV|Tizen|HbbTV|BRAVIA|NetCast|\bAFT[A-Z]/i;

  function isTvAgent(ua) {
    return TV_UA.test(ua || '');
  }

  function decide(ua, search, cookie) {
    const q = new URLSearchParams(search || '');
    if (q.get('tv') === '1') return { go: true, setCookie: 'clear' };
    if (q.get('full') === '1') return { go: false, setCookie: 'off' };
    const optedOut = /(?:^|;\s*)tv_mode=off(?:;|$)/.test(cookie || '');
    return { go: isTvAgent(ua) && !optedOut, setCookie: null };
  }

  function maybeGo() {
    const d = decide(navigator.userAgent, location.search, document.cookie);
    if (d.setCookie === 'off') document.cookie = 'tv_mode=off; path=/; max-age=31536000; SameSite=Lax';
    if (d.setCookie === 'clear') document.cookie = 'tv_mode=; path=/; max-age=0; SameSite=Lax';
    if (d.go) location.replace('/tv');
    return d.go;
  }

  const api = { isTvAgent, decide, maybeGo };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.tvRedirect = api;
})(typeof window !== 'undefined' ? window : globalThis);
