const test = require('node:test');
const assert = require('node:assert/strict');
const m = require('../static/js/cctv_clips_model.js');

const f = (name, type = 'file') => ({ name, type, size: 1000 });

test('parseClipName reads camera, time, kind and the _sd flag', () => {
  assert.deepEqual(m.parseClipName('2026-12-17', 'cam_49_101500_human.mp4'),
    { day: '2026-12-17', name: 'cam_49_101500_human.mp4', cam: 'cam_49', time: '10:15:00', secs: 36900, kind: 'human', sd: false });
  assert.equal(m.parseClipName('2026-12-17', 'cam_49_101500_human_sd.mp4').sd, true);
  assert.equal(m.parseClipName('2026-12-17', 'cam_49_101600_human.part'), null);
  assert.equal(m.parseClipName('2026-12-17', '../x.mp4'), null);
  assert.equal(m.parseClipName('bad', 'cam_49_101500_human.mp4'), null);
});

test('parseListing skips folders, partial files and junk', () => {
  const clips = m.parseListing('2026-12-17', [
    f('.locks', 'directory'), f('cam_49_101500_human.mp4'), f('cam_49_101600_human.part'), f('notes.txt'),
  ]);
  assert.deepEqual(clips.map((c) => c.name), ['cam_49_101500_human.mp4']);
  assert.deepEqual(m.parseListing('2026-12-17', null), []);
});

test('mergeDays joins SSD and HDD day folders newest first, either side may be missing', () => {
  const ssd = [f('.locks', 'directory'), f('2026-12-17', 'directory'), f('2026-12-16', 'directory')];
  const hdd = [f('2026-12-16', 'directory'), f('2026-12-10', 'directory'), f('junk', 'directory')];
  assert.deepEqual(m.mergeDays(ssd, hdd), ['2026-12-17', '2026-12-16', '2026-12-10']);
  assert.deepEqual(m.mergeDays(ssd, null), ['2026-12-17', '2026-12-16']);
  assert.deepEqual(m.mergeDays(null, null), []);
});

test('buildIndex groups cameras of one alarm into an event, newest first', () => {
  const clips = [
    'cam_49_101500_human.mp4', 'cam_49_101500_human_sd.mp4', 'cam_54_101530_human.mp4',
    'cam_49_120000_fire.mp4', 'cam_54_120000_fire.mp4', 'cam_79_120000_fire_sd.mp4',
    'cam_91_101900_human.mp4', 'cam_49_101510_motion.mp4',
  ].map((n) => m.parseClipName('2026-12-17', n));
  const ev = m.buildIndex(clips);
  assert.deepEqual(ev.map((e) => [e.time, e.kind, e.cams.map((c) => c.cam)]), [
    ['12:00:00', 'fire', ['cam_49', 'cam_54', 'cam_79']],
    ['10:19:00', 'human', ['cam_91']],
    ['10:15:10', 'motion', ['cam_49']],
    ['10:15:00', 'human', ['cam_49', 'cam_54']],
  ]);
  const fire = ev[0].cams;
  assert.deepEqual(fire.map((c) => [c.full, c.sd]), [[true, false], [true, false], [false, true]]);
  assert.equal(ev[3].cams[0].name, 'cam_49_101500_human.mp4');
  assert.equal(ev[3].cams[0].sd, true);
});

test('filterEvents: fire chip also shows fire tests', () => {
  const ev = [{ kind: 'fire' }, { kind: 'firetest' }, { kind: 'human' }, { kind: 'earthquake' }];
  assert.equal(m.filterEvents(ev, 'all').length, 4);
  assert.deepEqual(m.filterEvents(ev, 'fire').map((e) => e.kind), ['fire', 'firetest']);
  assert.deepEqual(m.filterEvents(ev, 'human').map((e) => e.kind), ['human']);
});

test('parseClipParam accepts only a real clip path', () => {
  assert.deepEqual(m.parseClipParam('2026-12-17/cam_49_101500_human.mp4'),
    { day: '2026-12-17', name: 'cam_49_101500_human.mp4' });
  assert.equal(m.parseClipParam('../../etc/passwd'), null);
  assert.equal(m.parseClipParam('2026-12-17/../cam_49_101500_human.mp4'), null);
  assert.equal(m.parseClipParam(''), null);
  assert.equal(m.parseClipParam(null), null);
});

test('urls and names', () => {
  assert.equal(m.clipUrl('2026-12-17', 'cam_49_101500_human.mp4'), '/cctv/clips/f/2026-12-17/cam_49_101500_human.mp4');
  assert.equal(m.sdName('cam_49_101500_human.mp4'), 'cam_49_101500_human_sd.mp4');
  assert.equal(m.listUrl('hdd', '2026-12-17'), '/cctv/clips/hdd/2026-12-17/');
  assert.equal(m.listUrl('ssd'), '/cctv/clips/ssd/');
  assert.equal(m.kindLabel('firetest'), 'Fire test');
});

test('buildIndex: two manual recordings of one camera stay apart, two cameras still group', () => {
  const ev = m.buildIndex(['cam_49_101500_manual.mp4', 'cam_54_101510_manual.mp4', 'cam_49_101530_manual.mp4']
    .map((n) => m.parseClipName('2026-12-24', n)));
  assert.deepEqual(ev.map((e) => [e.time, e.cams.map((c) => c.cam)]),
    [['10:15:30', ['cam_49']], ['10:15:00', ['cam_49', 'cam_54']]]);
  assert.equal(m.kindLabel('manual'), 'Manual');
});

test('camera label: its name, or the number when the panel does not know it', () => {
  assert.equal(m.camLabel('cam_93', 'Garden'), 'Garden');
  assert.equal(m.camLabel('cam_93', ''), 'Camera 93');
  assert.equal(m.camLabel('cam_93'), 'Camera 93');
});
