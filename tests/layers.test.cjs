// Run: node --test tests/layers.test.cjs
// S10: ตัวกรองการอ่าน (อ่านเต็ม · เฉพาะแนวสอบ · เฉพาะจุดเสี่ยง) ใช้กับทุกวิชา STD2 — เบราว์เซอร์จริง (Playwright ของ Python) ข้ามเมื่อไม่มี
const assert = require('node:assert/strict');
const { test } = require('node:test');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');

const BROWSER_PY = String.raw`
import json, sys, threading, http.server, functools
sys.stdout.reconfigure(encoding="utf-8")
out = {}
try:
    from playwright.sync_api import sync_playwright
except Exception as e:
    print(json.dumps({"skip": "ไม่มี playwright ของ Python: " + str(e)})); sys.exit(0)
ROOT = sys.argv[1]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d/" % srv.server_address[1]
errors = []
with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception as e:
        print(json.dumps({"skip": "เปิด chromium ไม่ได้: " + str(e).splitlines()[0]})); sys.exit(0)
    ctx = b.new_context(viewport={"width": 412, "height": 900})
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.goto(BASE + "#/tau/tau-3")
    pg.wait_for_selector(".std2.lay-on > .lay-bar", timeout=120000)
    out["tauLeg"] = pg.evaluate('({ i: document.querySelectorAll(".std2.lay-on .lay-leg .k-i").length, f: (document.querySelector(".std2.lay-on .lay-leg .k-f") || {parentNode: {textContent: ""}}).parentNode.textContent, all: document.querySelector(".std2.lay-on .lay-leg").textContent })')
    pg.evaluate('document.querySelector(".std2.lay-on [data-lay=exam]").click()')
    out["exam"] = pg.evaluate('''() => {
      const box = document.querySelector(".std2.lay-on"), d = box.querySelector("details.deep"), t = box.querySelector(".k-trap");
      return { deep: d.getClientRects().length, trap: t.getClientRects().length, note: box.querySelector(".lay-note").textContent.trim(),
        ls: localStorage.getItem("atlas-layer-v1") };
    }''')
    pg.reload()
    pg.wait_for_selector(".std2.lay-on > .lay-bar", timeout=120000)
    out["reload"] = pg.evaluate('document.documentElement.dataset.layer')
    # เลือก id ในกล่องของ tau-3 เท่านั้น — เดิมเลือกจาก .std2 ตัวแรกของทั้งหน้า: ถ้ากล่อง tau-1/tau-2 (อยู่เหนือ tau-3) เติมเสร็จก่อนบรรทัดนี้
    # จะได้ id ของหัวข้ออื่น แล้ว #/tau/tau-3/<id นั้น> ไม่มีปลายทาง ตัวกรองจึงไม่เปลี่ยนและเทสต์รอจนหมดเวลา (ตกเป็นพัก ๆ ตามจังหวะโหลด · แก้ 10 ธ.ค. 2026)
    tid = pg.evaluate('''() => { const d = document.querySelector("#tau-3 .std2.lay-on details.deep[id], #tau-3 .std2.lay-on details.deep [id]"); return d && d.id; }''')
    out["tid"] = tid
    if tid:
        pg.evaluate("i => { location.hash = '#/tau/tau-3/' + i; }", tid)
        pg.wait_for_function('document.documentElement.dataset.layer === "all"', timeout=30000)
        out["reveal"] = pg.evaluate('document.documentElement.dataset.layer')
    pg.evaluate('localStorage.removeItem("atlas-layer-v1")')
    pg.goto(BASE + "#/vhist/vhist-l12")
    VB = '(document.getElementById("vhist-l12") || document.createElement("i")).querySelector(".std2.lay-on > .lay-bar")'
    pg.wait_for_function(VB, timeout=120000)    # แถบของกล่อง vhist-l12 เอง ไม่ใช่แถบแรกที่เจอในหน้า
    out["vh"] = pg.evaluate('(() => { const l = ' + VB + '.querySelector(".lay-leg"); return { i: l.querySelectorAll(".k-i").length, f: l.textContent }; })()')
    pg.evaluate('(() => { ' + VB + '.querySelector("[data-lay=exam]").click(); })()')
    out["vhNote"] = pg.evaluate('(() => ' + VB + '.querySelector(".lay-note").textContent)()')
    pg.goto(BASE + "#/elob/elob-1")
    pg.wait_for_selector("#view .topic-head, #view .tbody, #view h2", timeout=120000)
    pg.wait_for_timeout(2500)
    out["elob"] = pg.evaluate('document.querySelectorAll(".lay-bar").length')
    b.close()
out["errors"] = errors
print(json.dumps(out, ensure_ascii=False))
`;

test('browser: filter bar on every STD2 subject · persists · reveals link targets · subject-accent legend only on history', { timeout: 600000 }, t => {
  const { execFileSync } = require('node:child_process');
  const py = process.platform === 'win32' ? 'python' : 'python3';
  let raw;
  try {
    raw = execFileSync(py, ['-', ROOT], { input: BROWSER_PY, encoding: 'utf8', timeout: 580000, maxBuffer: 1 << 24 });
  } catch (e) {
    if (e.code === 'ENOENT') { t.skip('ไม่มี ' + py); return; }
    throw new Error('browser script failed: ' + (e.stderr || e.message));
  }
  const r = JSON.parse(raw.trim().split('\n').pop());
  if (r.skip) { t.skip(r.skip); return; }
  assert.deepEqual(r.errors, [], 'no page errors');
  assert.equal(r.tauLeg.i, 0, 'tau legend has no «มุมมองสากล» swatch');
  assert.ok(!/ผู้เรียบเรียง/.test(r.tauLeg.all), 'legend never says «ผู้เรียบเรียง»');
  assert.match(r.tauLeg.f, /ความรู้เสริม/);
  assert.equal(r.exam.deep, 0, 'exam hides details.deep');
  assert.ok(r.exam.trap > 0, 'exam keeps .k-trap');
  assert.match(r.exam.note, /ความรู้เสริม/, 'non-history exam note says «ความรู้เสริม»');
  assert.equal(r.exam.ls, 'exam');
  assert.equal(r.reload, 'exam', 'filter survives reload');
  assert.ok(r.tid, 'tau-3 has an id on or inside details.deep');
  assert.equal(r.reveal, 'all', 'link into hidden part resets filter');
  assert.equal(r.vh.i, 1, 'vhist-l12 legend has «มุมมองสากล»');
  assert.match(r.vh.f, /เกร็ด/);
  assert.doesNotMatch(r.vh.f, /ความรู้เสริม|ผู้เรียบเรียง/);
  assert.match(r.vhNote, /มุมมองสากล/, 'history exam note mentions «มุมมองสากล»');
  assert.equal(r.elob, 0, 'legacy-format topic has no bar');
});
