// Seasonal decorations (Dec 1 to Jan 6): snow, flying Santa, lights, greeting.
// UI only: never calls app APIs. Reads #emergency-text to get out of the way of alarms.
(function () {
  const inSeason = (d) => d.getMonth() === 11 || (d.getMonth() === 0 && d.getDate() <= 6);
  const flakeCount = (width) => (width < 640 ? 35 : 80);
  const isAlarmText = (text) => /^\s*ACTIVE/i.test(text);

  if (typeof module !== 'undefined') module.exports = { inSeason, flakeCount, isAlarmText };
  if (typeof document === 'undefined' || !inSeason(new Date())) return;

  const SANTA_EVERY = 45000, SANTA_FLIGHT = 8000, SANTA_FIRST = 3000;
  const root = document.documentElement;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  let off = false;
  try { off = localStorage.getItem('xmasOff') === '1'; } catch (e) { /* storage blocked */ }

  // ---- Art ----
  const deer = (x, y, nose) => `
    <g transform="translate(${x} ${y})">
      <path d="M8 22 L3 34 M13 23 L12 35 M27 23 L31 35 M32 21 L40 31" stroke="#8a5a34" stroke-width="3" stroke-linecap="round"/>
      <ellipse cx="20" cy="19" rx="15" ry="8" fill="#a56d3f"/>
      <path d="M30 17 L37 5" stroke="#a56d3f" stroke-width="7" stroke-linecap="round"/>
      <ellipse cx="40" cy="5" rx="7" ry="5" fill="#a56d3f"/>
      <path d="M37 1 L33 -10 M35 -5 L29 -7 M40 0 L43 -11 M42 -6 L48 -9" stroke="#d9b98c" stroke-width="2" fill="none" stroke-linecap="round"/>
      <circle cx="${nose ? 47 : 46}" cy="6" r="${nose ? 3 : 2}" fill="${nose ? '#ff3b2f' : '#3a2415'}"/>
    </g>`;

  const SLEIGH = `
    <svg viewBox="0 -14 250 84" aria-hidden="true">
      <path d="M62 38 Q110 52 132 28 T196 22" stroke="#f2c14e" stroke-width="1.5" fill="none"/>
      <path d="M4 58 H70 Q84 58 82 46" stroke="#f2c14e" stroke-width="3" fill="none" stroke-linecap="round"/>
      <path d="M18 50 V58 M58 50 V58" stroke="#f2c14e" stroke-width="3"/>
      <circle cx="16" cy="24" r="13" fill="#7a4a2a"/>
      <path d="M32 36 Q32 14 45 14 Q58 14 58 36 Z" fill="#d7263d"/>
      <circle cx="46" cy="13" r="8" fill="#f6c9a8"/>
      <path d="M40 15 Q46 30 55 15 Q48 19 40 15 Z" fill="#fff"/>
      <path d="M38 9 Q42 -7 54 7 Z" fill="#d7263d"/>
      <path d="M38 9 H54" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
      <circle cx="37" cy="0" r="3.5" fill="#fff"/>
      <path d="M6 28 Q10 52 34 50 H62 Q74 48 74 32 Q66 40 58 32 H24 Q10 40 6 28 Z" fill="#b3121f" stroke="#f2c14e" stroke-width="2"/>
      ${deer(100, 14, false)}${deer(150, 8, false)}${deer(198, 2, true)}
    </svg>`;

  // ---- DOM ----
  const layer = document.createElement('div');
  layer.id = 'xmas';
  layer.setAttribute('aria-hidden', 'true');
  layer.innerHTML = '<canvas class="xmas-snow"></canvas><div class="xmas-lights"></div>'
    + `<div class="xmas-santa">${SLEIGH}</div>`;
  document.body.appendChild(layer);
  const canvas = layer.querySelector('canvas');
  const santa = layer.querySelector('.xmas-santa');
  const ctx = canvas.getContext('2d');

  // ---- Snow ----
  let flakes = [], w = 0, h = 0, frame = 0, prev = 0;
  const rand = (a, b) => a + Math.random() * (b - a);
  const flake = (y) => ({ x: rand(0, w), y, r: rand(1, 3.2), v: rand(18, 48), p: rand(0, 6.3) });

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = window.innerWidth; h = window.innerHeight;
    canvas.width = w * dpr; canvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    flakes = Array.from({ length: flakeCount(w) }, () => flake(rand(0, h)));
  }

  function draw(now) {
    const dt = Math.min((now - prev) / 1000, 0.05);
    prev = now;
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = 'rgba(235, 244, 255, .75)';
    for (const f of flakes) {
      f.y += f.v * dt;
      f.p += dt;
      f.x += Math.sin(f.p) * 12 * dt;
      if (f.y > h + 4) Object.assign(f, flake(-4));
      ctx.beginPath();
      ctx.arc(f.x, f.y, f.r, 0, 6.2832);
      ctx.fill();
    }
    frame = requestAnimationFrame(draw);
  }

  // ---- Santa: one diagonal pass, left to right, drifting down ----
  let first = 0, repeat = 0, flight = null;
  function fly() {
    const sw = santa.offsetWidth;
    const from = { x: -sw - 20, y: h * rand(0.08, 0.3) };
    const to = { x: w + 20, y: from.y + h * rand(0.25, 0.45) };
    const tilt = Math.min(Math.atan2(to.y - from.y, to.x - from.x) * 180 / Math.PI, 20);
    const at = (p) => `translate(${p.x}px, ${p.y}px) rotate(${tilt}deg)`;
    flight = santa.animate(
      [{ transform: at(from), visibility: 'visible' }, { transform: at(to), visibility: 'visible' }],
      { duration: SANTA_FLIGHT, easing: 'linear' });
  }

  function stop() {
    cancelAnimationFrame(frame);
    clearTimeout(first); clearInterval(repeat);
    if (flight) flight.cancel();
    frame = 0; flight = null;
    ctx.clearRect(0, 0, w, h);
  }

  let alarm = false;
  function sync() {
    root.classList.toggle('xmas', !off);
    root.classList.toggle('xmas-alarm', alarm);
    stop();
    if (off || alarm || reduce.matches || document.hidden) return;
    resize();
    prev = performance.now();
    frame = requestAnimationFrame(draw);
    first = setTimeout(fly, SANTA_FIRST);
    repeat = setInterval(fly, SANTA_EVERY);
  }

  // ---- Greeting and on/off button ----
  const home = document.querySelector('#member-panel-tab .alarm-stop');
  if (home) {
    home.insertAdjacentHTML('afterend',
      '<p class="xmas-greet"><b>Merry Christmas!</b> Wishing the whole house a happy holiday.</p>');
  }

  const clock = document.getElementById('topbar-clock');
  if (clock) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'xmas-toggle';
    btn.textContent = '❄';
    const label = () => {
      btn.setAttribute('aria-pressed', String(!off));
      btn.title = btn.ariaLabel = off ? 'Turn Christmas decorations on' : 'Turn Christmas decorations off';
    };
    btn.addEventListener('click', () => {
      off = !off;
      try { localStorage.setItem('xmasOff', off ? '1' : '0'); } catch (e) { /* session only */ }
      label(); sync();
    });
    label();
    clock.after(btn);
  }

  // The app already polls alarm status every second and writes it here.
  const status = document.getElementById('emergency-text');
  if (status) {
    new MutationObserver(() => {
      const now = isAlarmText(status.textContent);
      if (now !== alarm) { alarm = now; sync(); }
    }).observe(status, { childList: true, characterData: true, subtree: true });
  }

  let timer = 0;
  window.addEventListener('resize', () => {
    clearTimeout(timer);
    timer = setTimeout(() => { if (frame) resize(); }, 150);
  });
  document.addEventListener('visibilitychange', sync);
  reduce.addEventListener('change', sync);
  sync();
})();
