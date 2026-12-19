// Settings sub-tabs: the bar under the Settings title (#settings-subnav)
// shows one group of settings at a time. Each section carries
// data-sub="<name>" (several names allowed, space separated); others get
// class "sub-off" (settings_subtabs.css). Nested tabs (#alerts-tab,
// #fan-settings) keep their own ids, so their loaders still run.
// Old links: #alerts-tab opens Alerts, #fan-settings opens Fans,
// #cctv-alarm-settings opens Camera alarm.
(function () {
  var KEY = 'settingsSub';
  var FOR_TAB = { 'alerts-tab': 'alerts', 'fan-settings': 'fans', 'cctv-alarm-settings': 'alarm' };

  function root() { return document.getElementById('settings-tab'); }

  function select(name) {
    var tab = root();
    if (!tab) return;
    var btns = tab.querySelectorAll('[data-sub-btn]');
    if (!name || !tab.querySelector('[data-sub-btn="' + name + '"]')) name = 'general';
    btns.forEach(function (b) {
      var on = b.getAttribute('data-sub-btn') === name;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-selected', on ? 'true' : 'false');
      // Keep the chosen chip visible in the sideways-scrolling bar (phones)
      if (on && b.parentNode) {
        var bar = b.parentNode;
        var left = b.offsetLeft - bar.offsetLeft;
        if (left < bar.scrollLeft || left + b.offsetWidth > bar.scrollLeft + bar.clientWidth) {
          bar.scrollLeft = Math.max(0, left - 12);
        }
      }
    });
    tab.querySelectorAll('[data-sub]').forEach(function (el) {
      var names = el.getAttribute('data-sub').split(/\s+/);
      el.classList.toggle('sub-off', names.indexOf(name) === -1);
    });
    try { sessionStorage.setItem(KEY, name); } catch (e) {}
  }

  // Called by showTab() with the id that was asked for.
  function onShow(requestedId) {
    var saved = null;
    try { saved = sessionStorage.getItem(KEY); } catch (e) {}
    select(FOR_TAB[requestedId] || saved || 'general');
  }

  document.addEventListener('DOMContentLoaded', function () {
    var nav = document.getElementById('settings-subnav');
    if (!nav) return;
    nav.addEventListener('click', function (e) {
      var b = e.target.closest('[data-sub-btn]');
      if (!b) return;
      select(b.getAttribute('data-sub-btn'));
      var tab = root();
      if (tab && tab.getBoundingClientRect().top < 0) tab.scrollIntoView({ block: 'start' });
    });
    select('general');
  });

  window.SettingsSubs = { select: select, onShow: onShow };
})();
