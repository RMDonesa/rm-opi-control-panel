const test = require('node:test');
const assert = require('node:assert/strict');
const m = require('../static/js/printer_videos_model.js');

const f = (name, size = 1000, type = 'file') => ({ name, type, size });

test('parseName reads time, title, tags and duration', () => {
  const v = m.parseName('20261218-033337_G-Clamp-deeper_PETG_2h14m.mp4');
  assert.equal(v.when, '18 Dec 2026, 03:33');
  assert.equal(v.title, 'G-Clamp deeper');
  assert.deepEqual(v.tags, ['PETG']);
  assert.equal(v.duration, '2h14m');
  assert.equal(m.parseName('20261218-033337_x.jpg'), null);
  assert.equal(m.parseName('../20261218-033337_x.mp4'), null);
  assert.equal(m.parseName('20261318-033337_x.mp4'), null, 'month 13');
});

test('a name without a duration keeps every part', () => {
  assert.deepEqual(m.splitTitle('calibration'), { title: 'calibration', tags: [], duration: '' });
  assert.deepEqual(m.splitTitle('ECC2_0.4_speed_0.24_17m10s'), { title: 'ECC2 0.4 speed 0.24', tags: [], duration: '17m10s' });
  assert.equal(m.splitTitle('Neat-Esboo_PETG_1h29m').title, 'Neat Esboo');
});

test('parseListing pairs thumbnails and sorts newest first', () => {
  const list = m.parseListing([
    f('20260921-125201_Neat-Esboo_PETG_1h29m.mp4', 1102808),
    f('20261218-033337_G-Clamp-deeper_PETG_2h14m.mp4', 15480374),
    f('20261218-033337_G-Clamp-deeper_PETG_2h14m.jpg'),
    f('.20261219-000000_part.mp4.part'),
    f('sub', 0, 'directory'),
  ]);
  assert.deepEqual(list.map(v => v.file), [
    '20261218-033337_G-Clamp-deeper_PETG_2h14m.mp4', '20260921-125201_Neat-Esboo_PETG_1h29m.mp4']);
  assert.equal(list[0].thumb, '20261218-033337_G-Clamp-deeper_PETG_2h14m.jpg');
  assert.equal(list[1].thumb, '');
  assert.deepEqual(m.parseListing(null), []);
});

test('urls and formatting', () => {
  assert.equal(m.fileUrl('elegoo_cc2', 'a+b (1).mp4'), '/cctv/clips/printers/elegoo_cc2/a%2Bb%20(1).mp4');
  assert.equal(m.fmtSize(15480374), '15.5 MB');
  assert.equal(m.fmtSize(296117), '296 KB');
  assert.equal(m.fmtAgo(1000, 1000 * 1000 + 5 * 60000), '5 min ago');
  assert.equal(m.fmtAgo(0), 'not yet');
});

test('syncLine', () => {
  const st = { enabled: true, running: false, printers: { snapmaker_u1: { last_run: 1000, result: '3 on printer, 1 new' } } };
  assert.equal(m.syncLine(st, 'snapmaker_u1', 1000 * 1000 + 120000), 'Last check 2 min ago: 3 on printer, 1 new');
  assert.equal(m.syncLine({ ...st, running: true }, 'snapmaker_u1'), 'Checking the printers for new videos…');
  assert.equal(m.syncLine(null, 'snapmaker_u1'), '');
  assert.match(m.syncLine({ enabled: true, printers: { elegoo_cc2: { last_run: 0 } } }, 'elegoo_cc2'), /^Not checked yet/);
});
