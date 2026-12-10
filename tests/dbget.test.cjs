// dbGet: ผลที่ล้มไม่ถูกจำ · figDimsSoon: ไฟล์ขนาดรูปค้างต้องไม่ถือคิวเติมเนื้อหา (ใบงาน T11)
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");

const SRC = fs.readFileSync(path.join(__dirname, "..", "app.js"), "utf8");

function slice(from, to) {
  const a = SRC.indexOf(from);
  assert.ok(a >= 0, "ไม่พบจุดเริ่ม: " + from);
  const b = SRC.indexOf(to, a);
  assert.ok(b > a, "ไม่พบจุดจบ: " + to);
  return SRC.slice(a, b);
}

const tick = () => new Promise(r => setImmediate(r));
const json = v => JSON.parse(JSON.stringify(v));

function makeDb(fetchImpl) {
  const calls = [];
  const ctx = vm.createContext({
    DATA_VERSION: "x",
    fetch: (...a) => { calls.push(a); return fetchImpl(calls.length, ...a); },
  });
  vm.runInContext(slice("const DBCACHE = new Map();", "async function topicHtml"), ctx);
  return { ctx, calls, get: (c, n) => ctx.dbGet(c, n), run: s => vm.runInContext(s, ctx) };
}

const okRes = d => Promise.resolve({ ok: true, json: () => Promise.resolve(d) });

test("dbGet: fetch ล้มครั้งแรก ให้ null แล้วเรียกซ้ำส่งคำขอใหม่", async () => {
  const db = makeDb(n => n === 1 ? Promise.reject(new Error("net")) : okRes({ html: "A" }));
  assert.equal(await db.get("t", "a__b"), null);
  await tick();
  assert.equal(db.calls.length, 1);
  assert.deepEqual(json(await db.get("t", "a__b")), { html: "A" });
  assert.equal(db.calls.length, 2);
});

test("dbGet: โหลดสำเร็จแล้วเรียกซ้ำ ไม่ส่งคำขอเพิ่ม", async () => {
  const db = makeDb(() => okRes({ html: "A" }));
  await db.get("t", "a__b");
  await tick();
  assert.deepEqual(json(await db.get("t", "a__b")), { html: "A" });
  assert.equal(db.calls.length, 1);
});

test("dbGet: ตอบ ok:false ให้ null และเรียกซ้ำส่งคำขอใหม่", async () => {
  const db = makeDb(n => n === 1 ? Promise.resolve({ ok: false, json: () => Promise.resolve({}) }) : okRes({ html: "B" }));
  assert.equal(await db.get("t", "a__b"), null);
  await tick();
  assert.deepEqual(json(await db.get("t", "a__b")), { html: "B" });
  assert.equal(db.calls.length, 2);
});

test("dbGet: เรียกสองครั้งขณะคำขอแรกค้าง ได้ promise ตัวเดียวกันและ fetch ครั้งเดียว", async () => {
  let release;
  const db = makeDb(() => new Promise(r => { release = () => r({ ok: true, json: () => Promise.resolve({ html: "A" }) }); }));
  const p1 = db.get("t", "a__b");
  const p2 = db.get("t", "a__b");
  assert.equal(p1, p2);
  await tick();
  assert.equal(db.calls.length, 1);
  release();
  assert.deepEqual(json(await p1), { html: "A" });
});

test("dbGet: ผลที่ล้มของคำขอเก่าไม่ลบรายการใหม่", async () => {
  let failA;
  const db = makeDb(n => n === 1
    ? new Promise((_, rej) => { failA = () => rej(new Error("late")); })
    : okRes({ html: "B" }));
  const pa = db.get("t", "a__b");
  await tick();
  db.run('DBCACHE.delete("t/a__b")');              // เลียนปุ่ม «ลองใหม่»
  assert.deepEqual(json(await db.get("t", "a__b")), { html: "B" });
  await tick();
  assert.equal(db.calls.length, 2);
  failA();
  assert.equal(await pa, null);
  await tick();
  assert.deepEqual(json(await db.get("t", "a__b")), { html: "B" });
  assert.equal(db.calls.length, 2);
});

test("dbGet: JSON เสีย ให้ null และเรียกซ้ำส่งคำขอใหม่", async () => {
  const db = makeDb(n => n === 1
    ? Promise.resolve({ ok: true, json: () => Promise.reject(new SyntaxError("bad")) })
    : okRes({ html: "C" }));
  assert.equal(await db.get("t", "a__b"), null);
  await tick();
  assert.deepEqual(json(await db.get("t", "a__b")), { html: "C" });
  assert.equal(db.calls.length, 2);
});

function makeFig(fetchImpl) {
  const timers = [], delays = [];
  const ctx = vm.createContext({
    DATA_VERSION: "x",
    fetch: fetchImpl,
    setTimeout: (cb, ms) => { timers.push(cb); delays.push(ms); return timers.length; },
  });
  vm.runInContext(slice("let FIGDIM = null, FIGDIM_P = null;", "function figSize(fg) {"), ctx);
  return { ctx, timers, delays, run: s => vm.runInContext(s, ctx) };
}

test("figDimsSoon: fetch ไม่จบ ยังไม่จบก่อนครบเวลา และจบเมื่อครบเวลา", async () => {
  const f = makeFig(() => new Promise(() => {}));
  let done = false;
  const p = f.ctx.figDimsSoon().then(() => { done = true; });
  await tick(); await tick();
  assert.equal(done, false);
  assert.equal(f.timers.length, 1);
  assert.equal(f.delays[0], 1500);                     // เพดานรอ 1,5 วินาที — 0 = รูปไม่มีวันได้ขนาด · นานเกิน = คิวเติมเนื้อหาช้า (เพิ่มหลังตรวจทาน: ตัวจับเวลา 0 ms เคยผ่านเทสต์)
  f.timers[0]();
  await p;
  assert.equal(done, true);
  assert.equal(f.run("FIGDIM"), null);
});

test("figDimsSoon: fetch จบเร็ว จบโดยไม่ต้องครบเวลา และ FIGDIM มีข้อมูล", async () => {
  const f = makeFig(() => okRes({ "x-1": [10, 20] }));
  await f.ctx.figDimsSoon();
  assert.deepEqual(json(f.run("FIGDIM")), { "x-1": [10, 20] });
});

test("app.js: figDimsSoon ถูกใช้จริง ไม่มี await figDims() เหลือ", () => {
  const n = SRC.split("figDimsSoon()").length - 1;
  assert.ok(n >= 4, "figDimsSoon() พบ " + n + " ครั้ง ต้องอย่างน้อย 4");
  assert.equal(SRC.split("await figDims()").length - 1, 0);
});
