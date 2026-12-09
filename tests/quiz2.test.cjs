// Run: node --test tests/quiz2.test.cjs
// quiz2 ชนิดใหม่ «เรียงลำดับ» (order) และ «จับคู่» (match): ส่วนบริสุทธิ์ใน vm + เบราว์เซอร์จริง (Playwright ของ Python — ข้ามเมื่อไม่มี)
const assert = require('node:assert/strict');
const { test } = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(ROOT, 'tools', 'std2', 'js', 'quiz.js');
const win = { STD2DEMOS: {}, matchMedia: () => ({ matches: false }) };
vm.runInNewContext(fs.readFileSync(SRC, 'utf8'), { window: win });
const mount = win.STD2DEMOS.quiz2;

test('shuffle: permutation of 0…n−1, stable per seed, never the identity', () => {
  assert.equal(typeof mount.shuffle, 'function');
  for (let n = 2; n <= 8; n++) for (let s = 0; s < 20; s++) {
    const p = Array.from(mount.shuffle(n, 'seed-' + s));
    assert.deepEqual(p.slice().sort((a, b) => a - b), Array.from({ length: n }, (_, i) => i), `n=${n} s=${s}`);
    assert.deepEqual(Array.from(mount.shuffle(n, 'seed-' + s)), p, 'same seed → same result');
    assert.notDeepEqual(p, Array.from({ length: n }, (_, i) => i), `identity n=${n} s=${s}`);
  }
});

test('gradeOrder / gradeMatch', () => {
  assert.deepEqual({ ...mount.gradeOrder([0, 1, 2]) }, { ok: true, right: 3 });
  assert.deepEqual({ ...mount.gradeOrder([1, 0, 2]) }, { ok: false, right: 1 });
  assert.deepEqual({ ...mount.gradeMatch([0, 1, 2]) }, { ok: true, right: 3 });
  assert.deepEqual({ ...mount.gradeMatch([0, -1, 2]) }, { ok: false, right: 2 });
});

const BROWSER_PY = String.raw`
import json, sys, threading, http.server, functools, os
sys.stdout.reconfigure(encoding="utf-8")
try:
    from playwright.sync_api import sync_playwright
except Exception as e:
    print(json.dumps({"skip": "ไม่มี playwright ของ Python: " + str(e)})); sys.exit(0)
ROOT = sys.argv[1]
FIX = os.path.join(ROOT, "_work", "quiz2-fixture")
os.makedirs(FIX, exist_ok=True)
items = [
  {"type": "mc", "q": "ข้อเลือกตอบ", "options": ["ก", "ข", "ค"], "answer": 1, "explain": "เฉลย mc", "why": ["ผิด", "", "ผิด"]},
  {"type": "num", "q": "คำนวณ 5 + 5", "answer": 10, "tol": 0.01, "explain": "เฉลย num"},
  {"type": "order", "q": "เรียงขั้นตอนต่อไปนี้", "items": ["ขั้นที่ 1 ตั้งค่า", "ขั้นที่ 2 วัดค่า", "ขั้นที่ 3 คำนวณ", "ขั้นที่ 4 รายงาน"], "explain": "เฉลย order", "wrong": "ลำดับยังไม่ตรง"},
  {"type": "match", "q": "จับคู่ศัพท์กับความหมาย", "explain": "เฉลย match", "pairs": [
    ["ศัพท์ <b>A</b>", "ความหมายยาวมากของศัพท์แรก ระบบควบคุมการบินของอากาศยาน (система управления) หมายเลข 1"],
    ["ศัพท์ B", "ความหมายยาวมากของศัพท์สอง ระบบนำทางด้วยแรงเฉื่อย (инерциальная навигация) หมายเลข 2"],
    ["ศัพท์ C", "ความหมายยาวมากของศัพท์สาม ระบบรักษาเสถียรภาพ (система стабилизации) หมายเลข 3"],
    ["ศัพท์ D", "ความหมายยาวมากของศัพท์สี่ ระบบวัดพารามิเตอร์ (система измерений) หมายเลข 4"]]},
]
with open(os.path.join(FIX, "index.html"), "w", encoding="utf-8") as f:
    f.write('<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<link rel="stylesheet" href="/app.css"></head><body><div class="std2"><div data-demo="quiz2" id="h"><script type="application/json">'
            + json.dumps(items, ensure_ascii=False) + '</script></div></div><script src="/tools/std2/js/quiz.js"></script>'
            '<script>window.LAST=null;document.addEventListener("std2:quiz",e=>{window.LAST=e.detail});'
            'STD2DEMOS.quiz2(document.getElementById("h"));</script></body></html>')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/_work/quiz2-fixture/index.html" % srv.server_address[1]
out, errors = {}, []
with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception as e:
        print(json.dumps({"skip": "เปิด chromium ไม่ได้: " + str(e).splitlines()[0]})); sys.exit(0)
    pg = b.new_context(viewport={"width": 360, "height": 800}).new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(URL); pg.wait_for_selector(".q")
    qs = pg.locator(".q")
    out["types"] = pg.eval_on_selector_all(".q", "els => els.map(e => e.dataset.type)")
    last = lambda: pg.evaluate("window.LAST")
    # mc: ผิดก่อน (ข้อ 1 นับผิด) แล้วถูก
    qs.nth(0).locator("button").nth(0).click()
    qs.nth(0).locator("button").nth(1).click()
    out["mc"] = qs.nth(0).locator(".q-fb").get_attribute("class")
    # num ถูก
    qs.nth(1).locator("input").fill("10"); qs.nth(1).locator(".q-check").click()
    out["num"] = qs.nth(1).locator(".q-fb").get_attribute("class")
    # order: ตรวจทั้งที่ยังสลับอยู่ → ผิด
    o = qs.nth(2)
    texts = lambda: o.locator("li .o-t").all_inner_texts()
    out["order_init"] = texts()
    out["order_ends_disabled"] = [o.locator("li").first.locator("button").nth(0).is_disabled(), o.locator("li").last.locator("button").nth(1).is_disabled()]
    out["order_misplaced"] = sum(1 for i, x in enumerate(out["order_init"]) if int(x.split()[1]) != i + 1)
    o.locator(".q-check").click()
    out["order_wrong_fb"] = o.locator(".q-fb").get_attribute("class")
    out["order_wrong_rows"] = o.locator("li.wrong").count()
    out["order_wrong_sr"] = o.locator("li.wrong .sr").count()
    out["order_wrong_mark"] = o.locator("li.wrong").first.evaluate("e => getComputedStyle(e, '::before').content")
    out["order_wrong_msg"] = o.locator(".q-fb").inner_text()
    # โฟกัสหลังเลื่อนถึงหัว/ท้ายรายการ: ปุ่มทิศเดิมปิด → ต้องไปอยู่ปุ่มอีกปุ่มของแถวเดียวกัน
    where = 'document.activeElement.classList.contains("q-mv") ? [...document.activeElement.closest("ol").children].indexOf(document.activeElement.closest("li")) + ":" + document.activeElement.textContent : "none"'
    o.locator("li").nth(1).locator("button").nth(0).click()
    out["focus_top"] = pg.evaluate(where)
    o.locator("li").nth(2).locator("button").nth(1).click()
    out["focus_bottom"] = pg.evaluate(where)
    # เรียงด้วยปุ่ม (bubble sort ตามเลขในข้อความ)
    for _ in range(30):
        t = texts(); idx = [int(x.split()[1]) for x in t]
        if idx == sorted(idx): break
        for i in range(len(idx) - 1):
            if idx[i] > idx[i + 1]:
                o.locator("li").nth(i).locator("button").nth(1).click(); break
    out["order_sorted"] = texts()
    out["btn_h"] = o.locator("li").first.locator("button").nth(1).bounding_box()["height"]
    o.locator(".q-check").click()
    out["order_ok_fb"] = o.locator(".q-fb").get_attribute("class")
    out["order_locked"] = o.locator("li button:not(:disabled)").count()
    out["order_chk_disabled"] = o.locator(".q-check").is_disabled()
    # match: ผิดครั้งแรก (เลือกสลับ) → ถ่ายภาพ → ตั้งใหม่ให้ถูก
    m = qs.nth(3)
    sels = m.locator("select")
    out["sel_h"] = sels.first.bounding_box()["height"]
    out["sel_font"] = sels.first.evaluate("e => getComputedStyle(e).fontSize")
    out["opt_count"] = sels.first.locator("option").count()
    labels = sels.first.locator("option").all_inner_texts()
    def pick(i, k): sels.nth(i).select_option(label=[x for x in labels if ("หมายเลข %d" % (k + 1)) in x][0])
    # ตรวจโดยยังไม่เลือกครบ → บอกให้เลือกให้ครบ ไม่นับเป็นคำตอบแรก
    m.locator(".q-check").click()
    out["match_empty_msg"] = m.locator(".q-fb").inner_text()
    out["match_empty_rows"] = m.locator(".q-mrow.wrong").count()
    out["match_empty_last"] = last()
    pick(0, 0); pick(1, 2); pick(2, 3); pick(3, 1)
    m.locator(".q-check").click()
    out["match_wrong_fb"] = m.locator(".q-fb").get_attribute("class")
    out["match_wrong_rows"] = m.locator(".q-mrow.wrong").count()
    out["match_invalid"] = m.locator('select[aria-invalid="true"]').count()
    out["match_mark"] = m.locator(".q-mrow.wrong .q-ml").first.evaluate("e => getComputedStyle(e, '::before').content")
    out["after_wrong_enabled"] = sels.first.is_enabled()
    out["sw"] = pg.evaluate("document.documentElement.scrollWidth")
    pg.screenshot(path=os.path.join(FIX, "quiz2-360.png"), full_page=True)
    pick(1, 1)
    out["match_invalid_after_change"] = m.locator('select[aria-invalid="true"]').count()
    for k in range(4): pick(k, k)
    m.locator(".q-check").click()
    out["match_ok_fb"] = m.locator(".q-fb").get_attribute("class")
    out["match_locked"] = sels.first.is_disabled()
    out["match_chk_disabled"] = m.locator(".q-check").is_disabled()
    out["last"] = last()
    out["sw2"] = pg.evaluate("document.documentElement.scrollWidth")
    # ลองใหม่
    pg.locator(".q-reset").click()
    out["reset_order"] = o.locator("li .o-t").all_inner_texts()
    out["reset_sel"] = [sels.nth(i).input_value() for i in range(4)]
    out["reset_sel_enabled"] = sels.first.is_enabled()
    out["reset_mc"] = qs.nth(0).locator("button:disabled").count()
    out["reset_num"] = [qs.nth(1).locator("input").input_value(), qs.nth(1).locator("input").is_disabled()]
    out["reset_fb_hidden"] = pg.locator(".q-fb:visible").count()
    out["last_reset"] = last()
    # หลังลองใหม่: ตรวจจับคู่ตอนยังว่างไม่กินคำตอบแรก → ตอบถูกครั้งถัดไปนับเป็นถูก
    m.locator(".q-check").click()
    out["last_empty_after_reset"] = last()
    for k in range(4): pick(k, k)
    m.locator(".q-check").click()
    out["last_after_correct"] = last()
    out["errors"] = errors
print(json.dumps(out, ensure_ascii=False))
`;

test('browser: order + match flows, first-answer scoring, reset, 360 px layout', { timeout: 120000 }, t => {
  const { execFileSync } = require('node:child_process');
  const py = process.platform === 'win32' ? 'python' : 'python3';
  let raw;
  try {
    raw = execFileSync(py, ['-', ROOT], { input: BROWSER_PY, encoding: 'utf8', timeout: 110000, maxBuffer: 1 << 24 });
  } catch (e) {
    if (e.code === 'ENOENT') { t.skip('ไม่มี ' + py); return; }
    throw new Error('browser script failed: ' + (e.stderr || e.message));
  }
  const r = JSON.parse(raw.trim().split('\n').pop());
  if (r.skip) { t.skip(r.skip); return; }
  assert.deepEqual(r.errors, []);
  assert.deepEqual(r.types, ['mc', 'num', 'order', 'match']);
  assert.match(r.mc, /ok/); assert.match(r.num, /ok/);
  assert.notDeepEqual(r.order_init, ['ขั้นที่ 1 ตั้งค่า', 'ขั้นที่ 2 วัดค่า', 'ขั้นที่ 3 คำนวณ', 'ขั้นที่ 4 รายงาน']);
  assert.deepEqual(r.order_ends_disabled, [true, true]);
  assert.match(r.order_wrong_fb, /no/);
  assert.equal(r.order_wrong_rows, r.order_misplaced, 'only misplaced rows are marked');
  assert.equal(r.order_wrong_sr, r.order_wrong_rows, 'each wrong row carries screen-reader text');
  assert.match(r.order_wrong_mark, /✗/, 'wrong rows show a glyph, not colour only');
  assert.match(r.order_wrong_msg, /ถูกตำแหน่ง \d จาก 4/); assert.match(r.order_wrong_msg, /ลำดับยังไม่ตรง/);
  assert.equal(r.focus_top, '0:▼', 'focus stays on the row that reached the top');
  assert.equal(r.focus_bottom, '3:▲', 'focus stays on the row that reached the bottom');
  assert.deepEqual(r.order_sorted.map(x => x.split(' ')[1]), ['1', '2', '3', '4']);
  assert.ok(r.btn_h >= 44, 'move button ' + r.btn_h);
  assert.match(r.order_ok_fb, /ok/); assert.equal(r.order_locked, 0); assert.equal(r.order_chk_disabled, true);
  assert.ok(r.sel_h >= 44, 'select ' + r.sel_h); assert.equal(r.sel_font, '16px'); assert.equal(r.opt_count, 5);
  assert.match(r.match_empty_msg, /เลือกคู่ให้ครบ/); assert.equal(r.match_empty_rows, 0);
  assert.deepEqual(r.match_empty_last, { done: 3, ok: 1, total: 4 }, 'empty check is not an answer');
  assert.match(r.match_wrong_fb, /no/); assert.equal(r.match_wrong_rows, 3, 'only wrong pairs are marked');
  assert.equal(r.match_invalid, 3); assert.match(r.match_mark, /✗/); assert.equal(r.match_invalid_after_change, 2);
  assert.equal(r.after_wrong_enabled, true);
  assert.ok(r.sw <= 360, 'overflow ' + r.sw); assert.ok(r.sw2 <= 360);
  assert.match(r.match_ok_fb, /ok/); assert.equal(r.match_locked, true); assert.equal(r.match_chk_disabled, true);
  // ครั้งแรก: mc ผิด · num ถูก · order ผิด · match ผิด → ถูก 1 จาก 4
  assert.deepEqual(r.last, { done: 4, ok: 1, total: 4 });
  assert.deepEqual(r.reset_order, r.order_init);
  assert.deepEqual(r.reset_sel, ['-1', '-1', '-1', '-1']); assert.equal(r.reset_sel_enabled, true);
  assert.equal(r.reset_mc, 0); assert.deepEqual(r.reset_num, ['', false]); assert.equal(r.reset_fb_hidden, 0);
  assert.deepEqual(r.last_reset, { done: 0, ok: 0, total: 4 });
  assert.deepEqual(r.last_empty_after_reset, { done: 0, ok: 0, total: 4 });
  assert.deepEqual(r.last_after_correct, { done: 1, ok: 1, total: 4 });
});
