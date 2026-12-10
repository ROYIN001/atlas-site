// Run: node --test tests/syntax-floor.test.cjs
// ด่านไวยากรณ์ขั้นต่ำของไฟล์ที่ส่งให้ผู้อ่าน: regex แบบ lookbehind และแฟล็ก d / v พังตอน «อ่านไฟล์» บน Safari/iOS รุ่นเก่า
// (ไม่ใช่ตอนรัน) — ทั้งไฟล์ไม่ทำงาน ผู้อ่านเห็น «กำลังโหลด…» ค้าง · ใบงาน T09 (ธ.ค. 2026) ถอดสองจุดใน app.js ออกแล้ว
// เทสต์นี้กันย้อนกลับ และพิสูจน์ว่าโค้ดใหม่ (saySplit · s7LecScan) ให้ผลเท่าฉบับเดิมที่ใช้ lookbehind / m.indices
const assert = require('node:assert/strict');
const { test } = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ROOT = path.resolve(__dirname, '..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const SHIPPED = ['app.js', 'sw.js',
  ...fs.readdirSync(path.join(ROOT, 'js', 'subj')).filter(x => x.endsWith('.js')).map(x => 'js/subj/' + x),
  ...fs.readdirSync(path.join(ROOT, 'tools', 'std2', 'js')).filter(x => x.endsWith('.js')).map(x => 'tools/std2/js/' + x)];
const app = read('app.js');
const lineOf = (src, at) => src.slice(0, at).split('\n').length;

// ---- ตัวอ่านโค้ดขนาดเล็ก: หา regex literal (body + flags) · ข้ามสตริง เทมเพลต คอมเมนต์ · แยก / หาร กับ /regex/ ----
// (แนวเดียวกับ jsStrings ใน tests/content-rules.test.cjs)
function regexLits(src) {
  const out = [];
  const KW = new Set(['return', 'typeof', 'case', 'in', 'of', 'void', 'delete', 'new', 'else', 'do', 'throw', 'yield', 'await', 'instanceof']);
  let i = 0, prev = '';                 // prev = ตัวสำคัญก่อนหน้า
  const n = src.length, braces = [];    // braces = ความลึก { } ภายใน ${ … } ของเทมเพลต
  const skipString = q => { let j = i + 1; while (j < n && src[j] !== q) j += src[j] === '\\' ? 2 : 1; i = j + 1; prev = 'str'; };
  const skipTemplate = () => {
    let j = i + 1;
    while (j < n && src[j] !== '`' && !(src[j] === '$' && src[j + 1] === '{')) j += src[j] === '\\' ? 2 : 1;
    if (src[j] === '`') { i = j + 1; prev = 'str'; } else { braces.push(0); i = j + 2; prev = '('; }
  };
  while (i < n) {
    const c = src[i], d = src[i + 1];
    if (c === '/' && d === '/') { i = src.indexOf('\n', i); if (i < 0) break; continue; }
    if (c === '/' && d === '*') { i = src.indexOf('*/', i + 2); if (i < 0) break; i += 2; continue; }
    if (c === '"' || c === "'") { skipString(c); continue; }
    if (c === '`') { skipTemplate(); continue; }
    if (c === '/') {
      const isRegex = prev === '' || /[(,=:[!&|?{};+\-*%<>~^]$/.test(prev) || KW.has(prev);
      if (isRegex) {
        let j = i + 1, cls = false;
        while (j < n && (cls || src[j] !== '/')) {
          if (src[j] === '\\') j++;
          else if (src[j] === '[') cls = true;
          else if (src[j] === ']') cls = false;
          else if (src[j] === '\n') break;
          j++;
        }
        let k = j + 1;
        while (/[a-z]/i.test(src[k] || '')) k++;
        out.push({ at: i, body: src.slice(i + 1, j), flags: src.slice(j + 1, k) });
        i = k; prev = 'regex'; continue;
      }
      i++; prev = '/'; continue;
    }
    if (braces.length) {
      if (c === '{') braces[braces.length - 1]++;
      else if (c === '}') {
        if (braces[braces.length - 1] === 0) { braces.pop(); skipTemplate(); continue; }
        braces[braces.length - 1]--;
      }
    }
    if (/\s/.test(c)) { i++; continue; }
    if (/[A-Za-z_$0-9\u0080-￿]/.test(c)) {
      let j = i;
      while (j < n && /[A-Za-z_$0-9\u0080-￿]/.test(src[j])) j++;
      prev = src.slice(i, j); i = j; continue;
    }
    prev = c; i++;
  }
  return out;
}

// สร้างข้อความ lookbehind ด้วยการต่อสตริง — ไฟล์นี้เองจะได้ไม่มีข้อความที่ด่านค้นหา
const LB_EQ = '(?' + '<=', LB_NE = '(?' + '<!';

test('ไฟล์ที่ส่งให้ผู้อ่านไม่มี regex lookbehind (Safari/iOS ก่อน 16.4 อ่านไม่ได้)', () => {
  for (const f of SHIPPED) {
    const src = read(f);
    for (const lb of [LB_EQ, LB_NE]) {
      const at = src.indexOf(lb);
      assert.equal(at, -1, `${f} บรรทัด ${lineOf(src, at)} มี «${lb}» (lookbehind) — Safari และทุกเบราว์เซอร์บน iOS ก่อน 16.4 อ่านไวยากรณ์นี้ไม่ได้ ทั้งไฟล์จะไม่ทำงาน`);
    }
  }
});

test('ไฟล์ที่ส่งให้ผู้อ่านไม่มี regex literal แฟล็ก d (Safari ก่อน 15) หรือ v (Safari ก่อน 17)', () => {
  const bad = [];
  for (const f of SHIPPED) {
    const src = read(f);
    for (const r of regexLits(src)) {
      if (r.flags.includes('d')) bad.push(`${f} บรรทัด ${lineOf(src, r.at)}: /…/${r.flags} — แฟล็ก d (hasIndices) Safari ก่อน 15 อ่านไม่ได้`);
      if (r.flags.includes('v')) bad.push(`${f} บรรทัด ${lineOf(src, r.at)}: /…/${r.flags} — แฟล็ก v (unicodeSets) Safari ก่อน 17 อ่านไม่ได้`);
    }
  }
  assert.deepEqual(bad, [], 'ทั้งไฟล์จะไม่ทำงานบนเบราว์เซอร์รุ่นนั้น:\n' + bad.join('\n'));
});

test('app.js ไม่อ่าน .indices (ไม่มีเหตุให้ใส่แฟล็ก d กลับ)', () => {
  const at = app.indexOf('.indices');
  assert.equal(at, -1, `app.js บรรทัด ${lineOf(app, at)} อ่าน .indices — ต้องใช้แฟล็ก d ซึ่ง Safari ก่อน 15 อ่านไม่ได้ · คำนวณตำแหน่งเองแทน`);
});

test('ตัวอ่าน regex literal ของเทสต์นี้อ่านถูก', () => {
  const got = regexLits('a = /a/dg; b = x / y / d; c = "a/b/dir"; e = `${a}/v/`;\n// /x/d\n/* /y/v */ f = 1;');
  assert.deepEqual(got.map(r => [r.body, r.flags]), [['a', 'dg']]);
  const lits = regexLits(app);
  assert.ok(lits.length >= 150, `app.js: ตัวอ่านพบ regex literal แค่ ${lits.length} ตัว (ควร ≥ 150) — ตัวอ่านน่าจะพัง`);
  const misread = lits.filter(r => { try { new RegExp(r.body, r.flags); return false; } catch (e) { return true; } })
    .map(r => `บรรทัด ${lineOf(app, r.at)}: /${r.body.slice(0, 60)}/${r.flags}`);
  assert.deepEqual(misread, [], 'ตัวอ่านแยก regex literal ใน app.js ผิด (สร้าง new RegExp ไม่ได้)');
});

// ---- จุด ก.: saySplit (ฟังก์ชันใน window.SAY) = text.split(lookbehind เดิม) ----
function fnSource(src, head) {
  const start = src.indexOf(head);
  assert.ok(start >= 0, `หา «${head}» ใน app.js ไม่เจอ`);
  assert.equal(src.indexOf(head, start + 1), -1, `«${head}» มีมากกว่าหนึ่งที่`);
  let depth = 0;
  for (let k = src.indexOf('{', start); k < src.length; k++) {
    if (src[k] === '{') depth++;
    else if (src[k] === '}' && --depth === 0) return src.slice(start, k + 1);
  }
  throw new Error('ฟังก์ชันไม่ปิด: ' + head);
}

test('saySplit แบ่งประโยคเท่ากับ split ด้วย lookbehind เดิม', () => {
  const saySplit = vm.runInNewContext('(' + fnSource(app, 'function saySplit(text) {') + ')');
  const ref = new RegExp(LB_EQ + '[.!?…;])\\s+');
  const cases = [
    '', 'Без знаков', 'Одно предложение.', '3.5 м/с. Далее', 'т.е. так', 'Что?! Да.', 'Раз.   Два!    Три?',
    'Строка.\nНовая строка;\tтаб', 'Конец с пробелом. ', ' Начало с пробела. А', 'Многоточие… Дальше', 'a.b. c..  d',
    'Точка;Без пробела; с пробелом', '. Начинается с точки', 'Знак!\n\n\nпосле строк', 'x. y. z. ',
    'Л. 5 и т. д. дальше', '…', 'А? Б! В… Г; Д.',
  ];
  assert.ok(cases.length >= 12);
  for (const t of cases) assert.deepEqual([...saySplit(t)], t.split(ref), JSON.stringify(t));
});

// ---- จุด ข. ค. ง.: s7LecScan ใหม่ = ฉบับเดิม (lookbehind + แฟล็ก d + m.indices) ----
const APP_MARKER = '/* ================= APP ================= */';
const pureStart = app.indexOf('/* ---- S7 PURE BEGIN ---- */'), pureEnd = app.indexOf('/* ---- S7 PURE END ---- */', pureStart);
assert.ok(pureStart >= 0 && pureEnd > pureStart, 'หาส่วน S7 PURE ใน app.js ไม่เจอ');

// ฉบับเดิมก่อน T09 (คัดจาก commit 1aa9cb2) — regex สร้างจากสตริงเพื่อไม่ให้ด่านข้างบนจับไฟล์นี้
const OLD_SCAN = `(function () {
  const RX = new RegExp("(บรรยายที่|" + ${JSON.stringify(LB_NE)} + "[А-Яа-яЁёA-Za-z0-9])(?:Лекци[яи]|Л\\\\.|Т\\\\.))\\\\s?№?\\\\s?(\\\\d{1,2})(?!\\\\d)(?:\\\\s?[–-]\\\\s?(\\\\d{1,2})(?!\\\\d))?", "dgu");
  return function oldScan(text, sid, idx) {
    const X = idx[sid], out = [];
    if (!X) return out;
    RX.lastIndex = 0;
    let m;
    while ((m = RX.exec(text))) {
      const end = m.index + m[0].length, rest = text.slice(end, end + 90);
      const kind = m[1] === "Т." ? "T" : "L";
      const near = rest.slice(0, 30).split(/บรรยายที่|Лекци|Л\\.|Т\\./)[0];
      const map = kind === "L" && S7_SERIES2.test(near) ? X.L2 : X[kind];
      let a = (map[+m[2]] || []).slice();
      if (!a.length) continue;
      const tm = S7_TITLE.exec(rest);
      if (tm) {
        const w = s7Stems(tm[1]);
        const sc = a.map(tid => { const t = s7Stems(X.titles[tid]); return w.filter(x => t.includes(x)).length; });
        const best = Math.max(...sc);
        if (best > 0) a = a.filter((_, k) => sc[k] === best);
        else if (X.strict) continue;
      }
      out.push({ i: m.index, j: m.indices[2][1], n: +m[2], tids: a });
      const b = m[3] && +m[3] > +m[2] ? map[+m[3]] || [] : [];
      if (b.some(tid => !a.includes(tid))) out.push({ i: m.indices[3][0], j: m.indices[3][1], n: +m[3], tids: b.slice() });
    }
    return out;
  };
})()`;

test('s7LecScan ให้ผลเท่าฉบับเดิม (lookbehind + m.indices) ทุกรายการ', () => {
  const ctx = vm.createContext({ window: { matchMedia: () => ({ matches: false }) } });
  const S = vm.runInContext(app.slice(0, app.indexOf(APP_MARKER)) + '\n' + app.slice(pureStart, pureEnd) +
    '\n({ DEEP, S7_LECFIX, s7LecIndex, s7LecScan, oldScan: ' + OLD_SCAN + ' })', ctx, { timeout: 10000 });
  assert.match(String(S.oldScan), /m\.indices\[3\]\[0\]/, 'ตัวอ้างอิงต้องเป็นฉบับเดิม');
  assert.ok(fnSource(app, 'function s7LecScan(').includes('split(/บรรยายที่|Лекци|Л\\.|Т\\./)[0]'),
    'บรรทัด near ของ s7LecScan เปลี่ยน — ปรับตัวอ้างอิงให้ตรง');

  // วิชาสมมุติ: ทุกเลขบรรยาย/หัวข้อไปคนละหัวข้อ → ช่วง «N–M» ได้ลิงก์ที่สองเสมอ
  const topics = [];
  for (let k = 1; k <= 30; k++) topics.push({ id: 'x-' + k, ru: 'Лекция ' + k + '. Тема номер ' + k });
  for (let k = 1; k <= 12; k++) topics.push({ id: 'x-t' + k, ru: 'Раздел ' + k });
  const IDX = Object.assign(S.s7LecIndex(S.DEEP, S.S7_LECFIX), S.s7LecIndex({ x: { topics } }, {}));

  const texts = [
    '', 'Лекция 5', 'Лекции 5', 'Л. 12–13', 'Л. 12 – 13', 'Л.№ 7', 'Лекции № 3-4', 'бал. 3', 'См.Л. 3', 'АЛ. 5 и Л. 6',
    'บรรยายที่ 7', 'ดูบรรยายที่ 12–14', 'Т. 9', 'СТ. 9', 'Л. 123', 'Л. 2 в начале', 'Л. 2, Л. 3', 'Л.2Л.3', '5Л. 4', 'Л. 4–3',
    'Лекция 7 — Системы управления', 'Лекции 10-11. Номер темы', 'ЛЛ. 5 Л. 5', 'Т.6–Т.8', 'Т. 6–8 и бал.Т. 7', 'zЛекция 3 Лекция 4',
    '(Л. 9)', '«Лекция 14»', 'ёЛ. 2 яЛ. 3 ЁЛ. 4 9Л. 5 _Л. 6 -Л. 7', 'Л.  5', 'Лекция №12–№13', 'บรรยายที่ 2-3 และ Т.11',
    'ชุดที่สอง Л. 8 · Л. 9 (ชุดที่สอง)', 'Лекция 20–25', 'Лекция 99',
  ];
  assert.ok(texts.length >= 16);
  const sids = ['x', 'asu', 'tau', 'teh_el', 'suka', 'ppo', 'intel', 'surn'];
  let hits = 0;
  for (const sid of sids) for (const t of texts) {
    const want = JSON.parse(JSON.stringify(S.oldScan(t, sid, IDX)));
    const got = JSON.parse(JSON.stringify(S.s7LecScan(t, sid, IDX)));
    assert.deepEqual(got, want, `${sid}: ${JSON.stringify(t)}`);
    hits += got.length;
  }
  assert.ok(hits > 40, `ชุดทดสอบจับคำอ้างได้น้อยผิดปกติ (${hits}) — ตัวอย่างไม่ได้ทดสอบอะไร`);

  // ค่าที่คาดไว้ตรงตัวบนวิชาสมมุติ (กันตัวอ้างอิงกับของใหม่ผิดเหมือนกัน)
  const spans = t => [...S.s7LecScan(t, 'x', IDX)].map(h => t.slice(h.i, h.j));
  assert.deepEqual(spans('бал. 3'), []);
  assert.deepEqual(spans('См.Л. 3'), ['Л. 3']);
  assert.deepEqual(spans('АЛ. 5 и Л. 6'), ['Л. 6']);
  assert.deepEqual(spans('Л. 12–13'), ['Л. 12', '13']);
  assert.deepEqual(spans('Лекции № 3-4'), ['Лекции № 3', '4']);
  assert.deepEqual(spans('СТ. 9'), []);
  assert.deepEqual(spans('Л. 123'), []);
  assert.deepEqual(spans('Л. 2, Л. 3'), ['Л. 2', 'Л. 3']);
});
