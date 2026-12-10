const test = require('node:test');
const assert = require('node:assert/strict');
const mse = require('../static/js/cctv-mse.js');

test('extractStreamName parses stream id from MediaMTX HLS path', () => {
  assert.equal(mse.extractStreamName('/cctv/cam_49_low/index.m3u8'), 'cam_49_low');
  assert.equal(mse.extractStreamName('/cctv/cam_79_high/index.m3u8'), 'cam_79_high');
  assert.equal(mse.extractStreamName('/other/path.m3u8'), '');
  assert.equal(mse.extractStreamName(''), '');
});

test('buildSupportedCodecs restricts _low to H.264 and allows HEVC on _high', () => {
  const fakeMS = { isTypeSupported: () => true };
  const low = mse.buildSupportedCodecs(fakeMS, 'cam_54_low');
  assert.ok(low.length > 0);
  assert.ok(low.every((c) => c.startsWith('avc1.')), 'low should only advertise H.264');

  const high = mse.buildSupportedCodecs(fakeMS, 'cam_54_high');
  assert.ok(high.some((c) => c.startsWith('hvc1.')), 'high should include HEVC when supported');

  const h264OnlyMS = { isTypeSupported: (m) => m.includes('avc1.640029') };
  assert.deepEqual(mse.buildSupportedCodecs(h264OnlyMS, 'cam_54_high'), ['avc1.640029']);
});

test('buildWsUrl selects wss for https and ws for http', () => {
  assert.equal(
    mse.buildWsUrl('cam_49_low', { protocol: 'https:', host: 'opi.rmdonesa.com' }),
    'wss://opi.rmdonesa.com/cctv-ws?src=cam_49_low'
  );
  assert.equal(
    mse.buildWsUrl('cam_91_high', { protocol: 'http:', host: '10.0.100.40:5000' }),
    'ws://10.0.100.40:5000/cctv-ws?src=cam_91_high'
  );
});

test('isSupported returns false when only ManagedMediaSource exists (iPhone Safari uses native HLS)', () => {
  const prevMS = globalThis.MediaSource;
  const prevMMS = globalThis.ManagedMediaSource;
  try {
    delete globalThis.MediaSource;
    globalThis.ManagedMediaSource = { isTypeSupported: () => true };
    assert.equal(mse.isSupported(), false);
  } finally {
    if (prevMS !== undefined) globalThis.MediaSource = prevMS;
    if (prevMMS !== undefined) globalThis.ManagedMediaSource = prevMMS;
    else delete globalThis.ManagedMediaSource;
  }
});
