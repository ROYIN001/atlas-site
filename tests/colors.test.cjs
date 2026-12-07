// Run: node --test tests/colors.test.cjs
// ภาษาสีมาตรฐาน «หนึ่งสี = หนึ่งความหมาย» ของ .std2 — วัดสีจริงในเบราว์เซอร์ด้วย tools/std2/tools/rolecheck.py
const assert = require('node:assert/strict');
const { test } = require('node:test');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.resolve(__dirname, '..');
const py = process.platform === 'win32' ? 'python' : 'python3';
const DISTINCT = ['core', 'src', 'deep', 'prac', 'trap', 'ed', 'ok', 'subj'];   // แก่น · ต้นทาง · เจาะลึก · ฝึก · กับดัก · ผู้เรียบเรียง · ถูก · เฉพาะวิชา

let cache;
function roles(t) {
  if (cache) return cache;
  try { execFileSync(py, ['--version'], { stdio: 'ignore' }); } catch { t.skip('no python'); return null; }
  let raw;
  try {
    raw = execFileSync(py, [path.join('tools', 'std2', 'tools', 'rolecheck.py')], {
      cwd: ROOT, encoding: 'utf8', timeout: 180000, maxBuffer: 1 << 24, env: { ...process.env, PYTHONIOENCODING: 'utf-8' },
    });
  } catch (e) { if (e.code === 'ENOENT') { t.skip('no python'); return null; } throw e; }
  const j = JSON.parse(raw.trim().split('\n').pop());
  if (j.skip) { t.skip(j.skip); return null; }
  cache = j;
  return cache;
}

const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
const sat = c => { const [r, g, b] = c.map(v => v / 255); const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2; return mx === mn ? 0 : (mx - mn) / (1 - Math.abs(2 * l - 1)); };

test('eight coloured roles are distinct in light and dark', t => {
  const r = roles(t); if (!r) return;
  for (const mode of ['light', 'dark'])
    for (let i = 0; i < DISTINCT.length; i++) for (let j = i + 1; j < DISTINCT.length; j++) {
      const [a, b] = [DISTINCT[i], DISTINCT[j]];
      const d = dist(r[mode][a].color, r[mode][b].color);
      assert.ok(d > 40, `${mode}: ${a} vs ${b} RGB distance ${d.toFixed(1)} <= 40`);
    }
});

test('explain label is neutral', t => {
  const r = roles(t); if (!r) return;
  for (const mode of ['light', 'dark']) {
    const e = r[mode].exp.color;
    assert.ok(sat(e) < 0.15, `${mode}: explain label saturation ${sat(e).toFixed(2)} >= 0.15`);
    assert.ok(dist(e, r[mode].src.color) > 40, `${mode}: explain label too close to source blue`);
  }
});

test('role labels meet 4.5:1 on their own background', t => {
  const r = roles(t); if (!r) return;
  for (const mode of ['light', 'dark'])
    for (const [k, v] of Object.entries(r[mode])) {
      if (k[0] === '_') continue;
      const c = ratio(v.text, v.bg);
      assert.ok(c >= 4.5, `${mode}: ${k} label contrast ${c.toFixed(2)} < 4.5`);
    }
});

test('editor boxes are dashed', t => {
  const r = roles(t); if (!r) return;
  assert.equal(r.light.ed.border, 'dashed');
  assert.equal(r.dark.ed.border, 'dashed');
});

test('chart colour token --s2-exp stays blue for demo consumers', t => {
  const r = roles(t); if (!r) return;
  assert.deepEqual(r.light._exp_token, [0x2E, 0x62, 0xA8]);
  assert.deepEqual(r.dark._exp_token, [0x8B, 0xB2, 0xEC]);
});
