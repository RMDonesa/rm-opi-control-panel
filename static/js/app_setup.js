// "Set up the apps" window on Home: one Download button per app, linked for the device in use.
// The device is detected when the window opens; the picker at the top overrides it
// (for example to read the steps on a computer while setting up a phone).
(function () {
  'use strict';

  const LINKS = {
    immich: {
      ios: ['Download', 'https://apps.apple.com/app/immich/id1613945652', 'From the App Store'],
      android: ['Download', 'https://play.google.com/store/apps/details?id=app.alextran.immich', 'From Google Play'],
      // Immich has no computer app: its web version is the app there.
      computer: ['Open', 'https://photos.rmdonesa.com', 'Runs in your browser, nothing to install'],
    },
    jellyfin: {
      ios: ['Download', 'https://apps.apple.com/app/jellyfin-mobile/id1480192618', 'From the App Store'],
      android: ['Download', 'https://play.google.com/store/apps/details?id=org.jellyfin.mobile', 'From Google Play'],
      computer: ['Download', 'https://jellyfin.org/downloads/clients/', 'Windows, Mac and Linux, from jellyfin.org'],
    },
  };

  function detectDevice(nav) {
    const ua = nav.userAgent || '';
    if (/iPhone|iPad|iPod/i.test(ua)) return 'ios';
    // iPads say they are a Mac; only the touch screen gives them away.
    if (/Macintosh/i.test(ua) && nav.maxTouchPoints > 1) return 'ios';
    if (/Android/i.test(ua)) return 'android';
    return 'computer';
  }

  function showDevice(dialog, device) {
    dialog.dataset.device = device;
    dialog.querySelectorAll('[data-app]').forEach((card) => {
      const [label, href, source] = LINKS[card.dataset.app][device];
      const link = card.querySelector('[data-download]');
      link.textContent = label;
      link.href = href;
      link.setAttribute('aria-label', `${label} ${card.dataset.name}`);
      card.querySelector('[data-source]').textContent = source;
    });
  }

  function openAppSetup() {
    const dialog = document.getElementById('app-setup');
    if (!dialog || dialog.open) return;
    const device = detectDevice(navigator);
    dialog.querySelector(`input[value="${device}"]`).checked = true;
    showDevice(dialog, device);
    dialog.showModal();
  }

  async function copyAddress(btn) {
    const address = btn.parentElement.querySelector('[data-address]');
    let label = 'Copied';
    try {
      await navigator.clipboard.writeText(address.textContent.trim());
    } catch (e) {
      // Clipboard blocked (plain http or no permission): select the text so it can be copied by hand.
      getSelection().selectAllChildren(address);
      label = 'Selected';
    }
    btn.textContent = label;
    clearTimeout(btn._reset);
    btn._reset = setTimeout(() => { btn.textContent = 'Copy'; }, 1800);
  }

  function init() {
    const dialog = document.getElementById('app-setup');
    if (!dialog) return;
    dialog.addEventListener('change', (e) => {
      if (e.target.name === 'app-setup-device') showDevice(dialog, e.target.value);
    });
    dialog.addEventListener('click', (e) => {
      const copy = e.target.closest('[data-copy]');
      if (copy) copyAddress(copy);
      else if (e.target === dialog || e.target.closest('[data-close]')) dialog.close();
    });
    // Swipes and arrow keys in here must not switch the dashboard tab behind it.
    ['touchstart', 'keydown'].forEach((type) => {
      dialog.addEventListener(type, (e) => e.stopPropagation(), { passive: true });
    });
  }

  window.openAppSetup = openAppSetup;
  window.AppSetup = { detectDevice, LINKS };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
