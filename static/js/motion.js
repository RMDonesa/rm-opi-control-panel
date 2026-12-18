// Interaction motion: tap signal ring, live value ticks, switch flashes.
// UI only: never calls app functions, only listens to clicks and DOM changes.
(function () {
  const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
  // Lite mode (lite_mode.js) counts as reduced motion.
  const reduce = { get matches() { return mq.matches || !!(window.liteMode && window.liteMode.on); } };
  const TAPPABLE = 'button, .btn, .tab-link, .dial, .hl-cat, .chip, [role="switch"], a, label[for], input[type="checkbox"]';
  // Live readings that tick when their text changes.
  const LIVE = '.station__val > span, [id^="mem-solar-live"], [id^="solar-live"], .dial__num';

  // Pick a colour for the ring: the element's line colour, else its text colour.
  function tint(el) {
    const cs = getComputedStyle(el);
    const c = cs.getPropertyValue('--c').trim();
    if (c) return c;
    const col = cs.color;
    return col && col !== 'rgba(0, 0, 0, 0)' ? col : '';
  }

  function ring(x, y, color) {
    const r = document.createElement('span');
    r.className = 'tap-ring';
    r.style.translate = `${x}px ${y}px`;
    if (color) r.style.setProperty('--tap-c', color);
    r.addEventListener('animationend', () => r.remove(), { once: true });
    document.body.appendChild(r);
  }

  document.addEventListener('pointerdown', (e) => {
    if (reduce.matches || e.button > 0) return;
    const el = e.target.closest(TAPPABLE);
    if (!el || el.disabled) return;
    ring(e.clientX, e.clientY, tint(el));
  }, { passive: true });

  // ---- Value ticks ----
  const last = new WeakMap();
  const num = (t) => parseFloat(String(t).replace(/,/g, ''));

  function tick(el) {
    const text = el.textContent.trim();
    const prev = last.get(el);
    last.set(el, text);
    if (prev === undefined || prev === text || text === '–' || text === '' || reduce.matches) return;
    const a = num(prev), b = num(text);
    el.dataset.trend = isNaN(a) || isNaN(b) || a === b ? '' : (b > a ? 'up' : 'down');
    el.classList.remove('val-tick');
    void el.offsetWidth; // restart the animation
    el.classList.add('val-tick');
  }

  // ---- Switch flashes (relays, toggles) ----
  function flash(el) {
    if (reduce.matches) return;
    el.classList.remove('flip-flash');
    void el.offsetWidth;
    el.classList.add('flip-flash');
  }

  document.addEventListener('animationend', (e) => {
    if (e.animationName === 'val-tick') e.target.classList.remove('val-tick');
    if (e.animationName === 'flip-flash') e.target.classList.remove('flip-flash');
  });

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll(LIVE).forEach((el) => last.set(el, el.textContent.trim()));

    new MutationObserver((muts) => {
      const seen = new Set();
      for (const m of muts) {
        if (m.type === 'attributes') {
          const t = m.target;
          if (m.attributeName === 'class') {
            // Relay / fan status dots: flash only when ON<->OFF flips.
            if (/^(relay-status-|fan-led)/.test(t.id || '')) {
              const on = (c) => /bg-green/.test(c || '');
              if (m.oldValue !== null && on(m.oldValue) !== on(t.className)) {
                t.style.setProperty('--tap-c', on(t.className) ? 'var(--ok)' : '#ff8a78');
                flash(t);
              }
            }
          } else flash(t);
          continue;
        }
        const node = m.target.nodeType === 1 ? m.target : m.target.parentElement;
        const el = node && node.closest(LIVE);
        if (el && !seen.has(el)) { seen.add(el); tick(el); }
      }
    }).observe(document.body, {
      subtree: true, childList: true, characterData: true,
      attributes: true, attributeOldValue: true, attributeFilter: ['aria-checked', 'aria-pressed', 'class'],
    });
  });
})();
