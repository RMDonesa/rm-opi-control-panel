/* Background raindrops: spawns a few ripples at random spots, never more
   than MAX at once, and spaced apart so their rings rarely cross.
   Paused while the tab is hidden; off for reduced motion. */
(function () {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const MAX = 9;          // ripples alive at once
  const EVERY = 450;      // ms between drops (jittered)
  const LIFE = 4200;      // ms a drop lives (last ring delay + duration)
  const live = [];        // {x, y, r} of drops still ringing

  const box = document.createElement('div');
  box.id = 'bg-rain';
  box.setAttribute('aria-hidden', 'true');
  document.body.prepend(box);

  function spot(r) {
    const w = window.innerWidth, h = window.innerHeight;
    for (let t = 0; t < 14; t++) {
      const x = Math.random() * w, y = Math.random() * h;
      const clear = live.every(d => Math.hypot(d.x - x, d.y - y) > (d.r + r) * 0.8);
      if (clear) return { x, y };
    }
    return null;          // too crowded: skip this drop
  }

  function drop() {
    if (live.length >= MAX) return;
    const size = 160 + Math.random() * 220;        // ring diameter, px
    const p = spot(size / 2);
    if (!p) return;
    const el = document.createElement('span');
    el.className = 'bg-drop';
    el.style.cssText = `left:${p.x}px;top:${p.y}px;--d:${size}px`;
    el.innerHTML = '<b></b><i></i><i></i><i></i>';
    box.appendChild(el);
    const rec = { x: p.x, y: p.y, r: size / 2 };
    live.push(rec);
    setTimeout(() => { el.remove(); live.splice(live.indexOf(rec), 1); }, LIFE);
  }

  let timer = null;
  function tick() {
    drop();
    timer = setTimeout(tick, EVERY * (0.5 + Math.random()));
  }
  function start() { if (!timer) tick(); }
  function stop() { clearTimeout(timer); timer = null; }

  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
  start();
})();
