// Tab bar motion: one "train" glides to the active tab, and the page slides
// in from the direction of travel. UI only; reads the classes showTab() sets.
(function () {
  let lastIndex = -1;

  function links() {
    return Array.from(document.querySelectorAll('#control-panel .tab-link'))
      .filter((b) => b.offsetParent !== null);
  }

  function place(train) {
    const all = links();
    const btn = all.find((b) => b.classList.contains('active'));
    if (!btn) { train.hidden = true; return; }
    train.hidden = false;
    const bar = train.parentElement.getBoundingClientRect();
    const r = btn.getBoundingClientRect();
    const x = r.left - bar.left + train.parentElement.scrollLeft;
    train.style.width = r.width + 'px';
    train.style.transform = `translateX(${x}px)`;

    const i = all.indexOf(btn);
    if (i !== lastIndex) {
      document.body.dataset.dir = lastIndex !== -1 && i < lastIndex ? 'back' : 'fwd';
      lastIndex = i;
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    const nav = document.querySelector('#control-panel .lines');
    if (!nav) return;
    const train = document.createElement('span');
    train.className = 'lines__train';
    train.setAttribute('aria-hidden', 'true');
    train.hidden = true;
    nav.prepend(train);

    let raf = 0;
    const schedule = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => place(train)); };
    new MutationObserver(schedule).observe(nav, { subtree: true, attributes: true, attributeFilter: ['class', 'style'] });
    // The panel starts hidden until login; re-measure when it appears.
    const panel = document.getElementById('control-panel');
    if (panel) new MutationObserver(schedule).observe(panel, { attributes: true, attributeFilter: ['class'] });
    window.addEventListener('resize', schedule);
    if (document.fonts) document.fonts.ready.then(schedule);
    schedule();
  });
})();
