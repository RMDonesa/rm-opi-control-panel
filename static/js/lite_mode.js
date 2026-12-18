/* Lite mode for older or low-end devices. Loaded early in <head> (not deferred)
   so <html class="lite"> is set before the page paints.
   - Auto: on when the device has <= 2 GB memory or <= 2 cores, or a phone/tablet with <= 4 cores.
   - /?lite=1 turns it on for this device, /?lite=0 turns it off (cookie lite_mode, 1 year).
   - Browsers too old for the dashboard's JavaScript get a plain notice instead of a dead page.
   Written in old-style JavaScript on purpose: it must run on the browsers it warns about. */
(function (root) {
  var MOBILE_UA = /Android|iPhone|iPad|iPod|Mobile/i;

  function autoLite(dev) {
    if (dev.memory && dev.memory <= 2) return true;
    if (dev.cores && dev.cores <= 2) return true;
    if (dev.cores && dev.cores <= 4 && MOBILE_UA.test(dev.ua || '')) return true;
    return false;
  }

  // dev: { search, cookie, ua, memory, cores } -> { lite, setCookie: 'on' | 'off' | null }
  function decide(dev) {
    var m = /[?&]lite=([01])(?:&|$)/.exec(dev.search || '');
    if (m) return { lite: m[1] === '1', setCookie: m[1] === '1' ? 'on' : 'off' };
    var c = /(?:^|;\s*)lite_mode=(on|off)(?:;|$)/.exec(dev.cookie || '');
    if (c) return { lite: c[1] === 'on', setCookie: null };
    return { lite: autoLite(dev), setCookie: null };
  }

  // True when the browser can read the dashboard's newer syntax (?. and ??).
  function modernSyntax() {
    try { new Function('var a = {}; return a?.b ?? 1;')(); return true; } catch (e) { return false; }
  }

  function showTooOld(doc) {
    var box = doc.createElement('div');
    box.id = 'old-browser-notice';
    box.setAttribute('role', 'alert');
    box.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;padding:14px 16px;' +
      'border-radius:12px;background:#1b2027;color:#f2f4f7;border:1px solid #3a4250;font:15px/1.4 sans-serif';
    box.innerHTML = '<strong>This browser is too old for the full dashboard.</strong><br>' +
      'Update the browser (or Android System WebView), or open the simple view: ' +
      '<a href="/tv" style="color:#7cc4ff">Simple view</a>';
    doc.body.appendChild(box);
  }

  function apply(win) {
    var nav = win.navigator || {};
    var d = decide({
      search: win.location.search, cookie: win.document.cookie, ua: nav.userAgent,
      memory: nav.deviceMemory, cores: nav.hardwareConcurrency
    });
    if (d.setCookie) win.document.cookie = 'lite_mode=' + d.setCookie + '; path=/; max-age=31536000; SameSite=Lax';
    if (d.lite) win.document.documentElement.className += ' lite';
    if (!modernSyntax()) {
      win.document.addEventListener('DOMContentLoaded', function () { showTooOld(win.document); });
    }
    return d.lite;
  }

  var api = { decide: decide, autoLite: autoLite, modernSyntax: modernSyntax, on: false };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }
  api.on = apply(root);
  root.liteMode = api;
})(typeof window !== 'undefined' ? window : this);
