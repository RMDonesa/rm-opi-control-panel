const test = require('node:test');
const assert = require('node:assert');
const { decide, autoLite, modernSyntax } = require('../static/js/lite_mode.js');

const ANDROID = 'Mozilla/5.0 (Linux; Android 9; SM-J600) AppleWebKit/537.36 Chrome/90 Mobile Safari/537.36';
const DESKTOP = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36';

test('low memory or few cores turn lite on', () => {
  assert.equal(autoLite({ memory: 2, cores: 8, ua: DESKTOP }), true);
  assert.equal(autoLite({ cores: 2, ua: DESKTOP }), true);
  assert.equal(autoLite({ cores: 4, ua: ANDROID }), true);
});

test('capable devices and unknown hardware stay full', () => {
  assert.equal(autoLite({ memory: 8, cores: 8, ua: ANDROID }), false);
  assert.equal(autoLite({ cores: 4, ua: DESKTOP }), false);
  assert.equal(autoLite({ ua: ANDROID }), false);
});

test('?lite= overrides and sets the cookie', () => {
  assert.deepEqual(decide({ search: '?lite=1', memory: 8, cores: 8 }), { lite: true, setCookie: 'on' });
  assert.deepEqual(decide({ search: '?x=1&lite=0', memory: 1 }), { lite: false, setCookie: 'off' });
});

test('cookie beats auto detection', () => {
  assert.deepEqual(decide({ cookie: 'a=b; lite_mode=off', memory: 1 }), { lite: false, setCookie: null });
  assert.deepEqual(decide({ cookie: 'lite_mode=on', memory: 8, cores: 8 }), { lite: true, setCookie: null });
});

test('modern syntax check passes on this Node', () => {
  assert.equal(modernSyntax(), true);
});
