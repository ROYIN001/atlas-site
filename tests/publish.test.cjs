// Run: node --test tests/publish.test.cjs
// T02 (ธ.ค. 2026): เว็บจริงเผยแพร่จากงาน deploy ใน .github/workflows/check.yml — หลังงาน tests ผ่านเท่านั้น และเฉพาะไฟล์ของเว็บ
// เทสต์นี้กันสองเรื่อง: (1) เพิ่มไฟล์/โฟลเดอร์ระดับบนสุดแล้วไม่ได้ตัดสินว่าเผยแพร่หรือไม่ (2) งาน deploy ถูกแก้จนไม่รอเทสต์
const assert = require('node:assert/strict');
const { test } = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.resolve(__dirname, '..');
const yml = fs.readFileSync(path.join(ROOT, '.github', 'workflows', 'check.yml'), 'utf8').replace(/\r\n/g, '\n');

// ไฟล์และโฟลเดอร์ภายใน — ต้องไม่ขึ้นเว็บจริง (เพิ่มรายการที่นี่เมื่อเพิ่มของภายในระดับบนสุด)
const INTERNAL = ['.agents', '.claude', '.gitattributes', '.githooks', '.github', '.gitignore', '.nojekyll',
  'AGENTS.md', 'CLAUDE.md', 'README.md', 'claude', 'preview.bat', 'preview.ps1', 'requirements.txt', 'src', 'tests', 'tools'];

function jobBlock(name) {                       // ข้อความของงานหนึ่งงาน: จาก «  <name>:» ถึงก่อนงานถัดไป (เยื้อง 2 ช่อง)
  const m = new RegExp('^  ' + name + ':\\n([\\s\\S]*?)(?=^  [A-Za-z][\\w-]*:\\n|(?![\\s\\S]))', 'm').exec(yml);
  assert.ok(m, 'พบงาน ' + name + ' ใน check.yml');
  return m[1];
}
function publishList() {                        // รายการในบรรทัด «cp -r … _site/» ของขั้นคัดไฟล์
  const m = /^\s*cp -r (.+) _site\/\s*$/m.exec(jobBlock('deploy'));
  assert.ok(m, 'พบบรรทัด «cp -r … _site/» ในงาน deploy');
  return m[1].trim().split(/\s+/);
}
function topLevel() {                           // ชื่อระดับบนสุดที่ git ติดตาม (ไม่มี git ใช้รายการบนดิสก์)
  try {
    const out = execFileSync('git', ['-c', 'core.quotepath=false', 'ls-files', '-z'], { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 26 });
    return [...new Set(out.split('\0').filter(Boolean).map(f => f.split('/')[0]))].sort();
  } catch (e) {
    return fs.readdirSync(ROOT).filter(n => !['.git', '_work', 'node_modules', '__pycache__'].includes(n)).sort();
  }
}

test('ทุกรายการที่เผยแพร่มีอยู่จริง และไม่มีของภายในปนขึ้นเว็บ', () => {
  const pub = publishList();
  assert.equal(new Set(pub).size, pub.length, 'รายการเผยแพร่ไม่ซ้ำ');
  for (const p of pub) assert.ok(fs.existsSync(path.join(ROOT, p)), 'มีอยู่จริง: ' + p);
  const leaked = pub.filter(p => INTERNAL.includes(p) || p.startsWith('.'));
  assert.deepEqual(leaked, [], 'ของภายในหรือไฟล์ขึ้นต้นด้วยจุดอยู่ในรายการเผยแพร่');
});

test('ทุกชื่อระดับบนสุดของ repo ถูกตัดสินแล้ว: เผยแพร่ หรือ ภายใน (เพิ่มของใหม่ต้องเลือก)', () => {
  const pub = publishList();
  const undecided = topLevel().filter(n => !pub.includes(n) && !INTERNAL.includes(n));
  assert.deepEqual(undecided, [], 'ยังไม่ได้ตัดสิน — ถ้าเป็นไฟล์ของเว็บ เพิ่มในบรรทัด «cp -r» ของงาน deploy (check.yml) · ถ้าเป็นของภายใน เพิ่มใน INTERNAL ของเทสต์นี้');
  const gone = INTERNAL.filter(n => !fs.existsSync(path.join(ROOT, n)));
  assert.deepEqual(gone, [], 'รายการใน INTERNAL ที่ไม่มีอยู่แล้ว — ลบออกจากเทสต์');
});

test('ทุกอย่างที่หน้าเว็บอ้างถึงอยู่ในรายการเผยแพร่', () => {
  const pub = publishList();
  const need = new Set(['index.html', 'sw.js', 'robots.txt']);
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
  for (const m of html.matchAll(/(?:href|src)="([^"#:?]+)/g)) need.add(m[1].split('/')[0]);
  const man = JSON.parse(fs.readFileSync(path.join(ROOT, 'manifest.webmanifest'), 'utf8'));
  for (const i of man.icons || []) need.add(String(i.src).split('/')[0]);
  // โฟลเดอร์ระดับบนสุดที่โค้ดซึ่งส่งให้ผู้อ่านเรียกเป็นสตริง "<โฟลเดอร์>/…" (data figs fonts js models …)
  const dirs = topLevel().filter(n => { try { return fs.statSync(path.join(ROOT, n)).isDirectory(); } catch (e) { return false; } });
  const shipped = ['app.js', 'sw.js', ...fs.readdirSync(path.join(ROOT, 'js', 'subj')).filter(f => /\.(js|css)$/.test(f)).map(f => 'js/subj/' + f)];
  const used = {};
  for (const f of shipped) {
    const src = fs.readFileSync(path.join(ROOT, f), 'utf8');
    for (const d of dirs) if (!INTERNAL.includes(d) && new RegExp('["\'`(]' + d.replace(/[.]/g, '\\.') + '/').test(src)) { need.add(d); used[d] = f; }
  }
  for (const d of ['data', 'figs', 'fonts', 'js', 'models']) assert.ok(used[d], 'ตัวสแกนเห็นการอ้าง ' + d + '/ ในโค้ด (กันตัวสแกนเงียบ)');
  const missing = [...need].filter(n => !pub.includes(n)).sort();
  assert.deepEqual(missing, [], 'หน้าเว็บอ้างถึงแต่ไม่อยู่ในรายการเผยแพร่ของงาน deploy');
});

test('งาน deploy รอเทสต์ เผยแพร่เฉพาะ main และมีสิทธิ์เท่าที่ต้องใช้', () => {
  const d = jobBlock('deploy');
  assert.match(d, /^    needs: tests$/m, 'deploy รองาน tests (เทสต์ล้วน + counts) — ไม่ผ่าน = ไม่เผยแพร่');
  assert.match(d, /^    if: .*github\.ref == 'refs\/heads\/main'/m, 'เผยแพร่เฉพาะ main');
  assert.doesNotMatch(d, /pull_request/, 'ไม่เผยแพร่จาก pull request');
  // ข้อตรวจกลุ่มนี้เพิ่มหลังตรวจทาน: การแก้ check.yml แบบอันตราย 7 แบบเคยผ่านเทสต์ชุดแรก (always() · path: . · cp บรรทัดที่สอง · continue-on-error · || true · if true)
  assert.doesNotMatch(d, /^    if: .*\b(always|failure|cancelled)\(/m, 'deploy ต้องไม่รันเมื่อ tests ตก');
  assert.doesNotMatch(d, /continue-on-error/, 'deploy ตกต้องเห็นเป็นตก');
  assert.match(d, /^          path: _site$/m, 'อัปโหลดเฉพาะ _site');
  assert.equal((d.match(/^\s*(cp|rsync|mv|ln|tar)\s/gm) || []).length, 1, 'คัดไฟล์ด้วยบรรทัด cp เดียว (บรรทัดอื่นเทสต์ไม่เห็น)');
  assert.match(d, /if \[ "\$tip" = "\$GITHUB_SHA" \]; then\n\s*echo "ok=true"/, 'ok=true เฉพาะเมื่อเป็นปลายของ main');
  assert.match(d, /^      pages: write$/m);
  assert.match(d, /^      id-token: write$/m);
  assert.match(d, /^      contents: read$/m);
  assert.doesNotMatch(d, /contents: write|issues: write/, 'งาน deploy ไม่มีสิทธิ์เขียน repo');
  assert.match(d, /cancel-in-progress: false/, 'ไม่ยกเลิกการเผยแพร่ที่กำลังทำ');
  assert.match(d, /git ls-remote origin refs\/heads\/main/, 'ตรวจว่า commit ยังเป็นปลายของ main ก่อนเผยแพร่ (กัน run เก่าทับ run ใหม่)');
  // ทุกขั้นหลังการตรวจปลายของ main ต้องมีเงื่อนไขเดียวกัน — ไม่งั้น run เก่าเผยแพร่ทับได้
  const steps = d.split(/\n(?=      - )/).slice(1);
  const after = steps.slice(steps.findIndex(s => /id: tip/.test(s)) + 1);
  assert.ok(after.length >= 4, 'มีขั้นคัดไฟล์ · configure · upload · deploy');
  for (const s of after) assert.match(s, /if: steps\.tip\.outputs\.ok == 'true'/, 'ขั้นนี้ต้องข้ามเมื่อ commit ไม่ใช่ปลายของ main:\n' + s.split('\n')[0]);
  const t = jobBlock('tests');
  assert.match(t, /^        shell: bash\n        run: python src\/counts\.py \| tee counts\.log$/m, 'งาน tests ยังมีด่าน counts ที่ตกจริง (shell: bash = pipefail · ห้าม || true)');
  assert.match(t, /^\s*node --test --test-reporter=spec tests\/\*\.test\.cjs 2>&1 \| tee tests\.log$/m, 'ขั้นเทสต์ตกจริง');
  assert.doesNotMatch(t, /continue-on-error/, 'งาน tests ตกต้องหยุดการเผยแพร่');
  assert.match(jobBlock('alert'), /^    needs: \[[^\]]*\bdeploy\b[^\]]*\]$/m, 'งาน alert รู้เมื่อ deploy ตก');
  assert.match(yml, /^permissions:\n  contents: read$/m, 'สิทธิ์ระดับบนสุดยังเป็น contents: read');
});
