// Run: node --test tests/std2-tools.test.cjs
// ชุดกลาง STD2 อยู่ใน tools/std2 — บล็อกใน app.css/app.js ต้องตรงต้นฉบับ
const assert = require('node:assert/strict');
const { test } = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.resolve(__dirname, '..');
const py = process.platform === 'win32' ? 'python' : 'python3';
const rd = f => fs.readFileSync(path.join(ROOT, f), 'utf8');

test('STD2 blocks match tools/std2 sources', t => {
  try { execFileSync(py, ['--version'], { stdio: 'ignore' }); } catch { return t.skip('no python'); }
  execFileSync(py, ['tools/std2/tools/integrate.py', '--check'],
    { cwd: ROOT, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, stdio: 'pipe' });
});

test('blocks.json points std2 blocks at tools/std2', () => {
  const reg = JSON.parse(rd('src/blocks.json'));
  assert.equal(reg.blocks['std2-css'].source, 'tools/std2/std2.css');
  assert.equal(reg.blocks['std2-js'].source, 'tools/std2/js/');
  for (const k of ['std2-css', 'std2-js'])
    assert.equal(reg.blocks[k].build, 'python tools/std2/tools/integrate.py');
});

test('STD2 markers name tools/std2', () => {
  const marks = (f, re) => rd(f).split('\n').filter(l => re.test(l));
  assert.ok(rd('app.css').includes('ต้นฉบับ tools/std2/std2.css'));
  assert.ok(rd('app.js').includes('ต้นฉบับ tools/std2/js/'));
  for (const l of [...marks('app.css', /STD2 CSS BEGIN/), ...marks('app.js', /STD2 JS BEGIN/)])
    assert.ok(!l.includes('_work/std2'), l);
});
