const test = require('node:test');
const assert = require('node:assert');
const { isTvAgent, decide } = require('../static/js/tv_redirect.js');

const LG = 'Mozilla/5.0 (Web0S; Linux/SmartTV) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 WebAppManager';
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1';
const ANDROID = 'Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36';
const DESKTOP = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36';

test('TV agents are detected, phones and desktops are not', () => {
  assert.equal(isTvAgent(LG), true);
  assert.equal(isTvAgent('Mozilla/5.0 (SMART-TV; Linux; Tizen 8.0) Samsung'), true);
  assert.equal(isTvAgent('Mozilla/5.0 (Linux; Android 11; AFTKA) Silk/120'), true);
  assert.equal(isTvAgent(IPHONE), false);
  assert.equal(isTvAgent(ANDROID), false);
  assert.equal(isTvAgent(DESKTOP), false);
  assert.equal(isTvAgent(''), false);
});

test('TV goes to /tv unless the user chose the full dashboard', () => {
  assert.deepEqual(decide(LG, '', ''), { go: true, setCookie: null });
  assert.deepEqual(decide(LG, '', 'a=1; tv_mode=off'), { go: false, setCookie: null });
  assert.deepEqual(decide(LG, '?full=1', ''), { go: false, setCookie: 'off' });
});

test('?tv=1 forces TV mode on any device and clears the opt-out', () => {
  assert.deepEqual(decide(DESKTOP, '?tv=1', 'tv_mode=off'), { go: true, setCookie: 'clear' });
  assert.deepEqual(decide(DESKTOP, '', ''), { go: false, setCookie: null });
  assert.deepEqual(decide(IPHONE, '', ''), { go: false, setCookie: null });
});
