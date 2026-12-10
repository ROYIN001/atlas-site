// sw.js ใน node:vm — asset() ตอบทันทีและเก็บเบื้องหลัง · fresh() เก็บเสร็จก่อนตอบ · prune · page() (ใบงาน T08)
// ไม่เปิดเบราว์เซอร์ · setTimeout ใน vm เป็นตัวจำลอง (เทสต์สั่งให้ครบเวลาเอง) · SW_FILE=<พาธ> ทดสอบไฟล์อื่นแทน sw.js
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const SRC = fs.readFileSync(process.env.SW_FILE || path.join(__dirname, "..", "sw.js"), "utf8");
const ORIGIN = "https://example.test";
const SCOPE = ORIGIN + "/atlas-site/";

const quota = () => Object.assign(new Error("quota"), { name: "QuotaExceededError" });
const strip = u => u.split("?")[0];
const never = () => new Promise(() => {});
const flush = async (n = 20) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };
// ผลของ promise ณ ตอนนี้ — "pending" ถ้ายังไม่เสร็จหลังให้ microtask/IO เดินจนสงบ
async function peek(p) {
  let st = "pending", val;
  p.then(v => { st = "done"; val = v; }, er => { st = "rejected"; val = er; });
  await flush();
  return { st, val };
}

// Response ของ Node มี type "default" — sw.js เก็บเฉพาะ "basic" จึงตั้งให้เหมือนเบราว์เซอร์ (รวมตัวที่ clone)
function basic(r) {
  Object.defineProperty(r, "type", { value: "basic" });
  const clone = r.clone.bind(r);
  r.clone = () => basic(clone());
  return r;
}
const okRes = (body, status = 200) => basic(new Response(body, { status }));

function makeEnv(opts = {}) {
  const store = new Map();
  const log = { put: [], fetch: [], keys: [] };
  const urlOf = r => (typeof r === "string" ? new URL(r, SCOPE).href : r.url);
  function openSync(name) {
    if (!store.has(name)) store.set(name, new Map());
    const m = store.get(name);
    return {
      async match(r, o = {}) {
        const u = urlOf(r);
        if (m.has(u)) return m.get(u).clone();
        if (o.ignoreSearch) for (const [k, v] of m) if (strip(k) === strip(u)) return v.clone();
        return undefined;
      },
      put(r, res) {
        const u = urlOf(r);
        log.put.push(u);
        const apply = () => m.set(u, res);
        if (opts.put) return opts.put(u, apply);
        apply();
        return Promise.resolve();
      },
      async keys(r, o = {}) {
        log.keys.push(r === undefined ? "*" : urlOf(r));
        const all = [...m.keys()];
        const sel = r === undefined ? all : all.filter(k => (o.ignoreSearch ? strip(k) === strip(urlOf(r)) : k === urlOf(r)));
        return sel.map(u => new Request(u));
      },
      async delete(r) { return m.delete(urlOf(r)); },
    };
  }
  const caches = {
    async open(n) { return openSync(n); },
    async keys() { return [...store.keys()]; },
    async delete(n) { return store.delete(n); },
  };
  const handlers = {};
  const self = {
    registration: { scope: SCOPE },
    location: { origin: ORIGIN },
    addEventListener(t, f) { handlers[t] = f; },
    skipWaiting() {},
    clients: { claim: async () => {} },
  };
  const timers = [];
  const fakeSetTimeout = (fn, ms, ...args) => { timers.push({ fn, ms, args }); return timers.length; };
  async function fetchFn(req) {
    log.fetch.push(req.url);
    if (opts.fetch) return opts.fetch(req);
    return okRes("net:" + req.url);
  }
  const ctx = vm.createContext({ self, caches, fetch: fetchFn, Response, Request, URL, setTimeout: fakeSetTimeout, clearTimeout() {}, console });
  vm.runInContext(SRC, ctx, { filename: "sw.js" });
  const cache = () => store.get("atlas-v1") || new Map();
  const seed = (u, body = "cache:" + u) => { openSync("atlas-v1"); cache().set(new URL(u, SCOPE).href, okRes(body)); };
  function dispatch(r) {
    let responded = null;
    const waits = [];
    handlers.fetch({
      request: r,
      respondWith(p) { responded = Promise.resolve(p); },
      waitUntil(p) { waits.push(Promise.resolve(p)); },
    });
    return { responded, waits, settle: () => Promise.allSettled(waits) };
  }
  const elapse = () => { for (const t of timers.splice(0)) t.fn(...t.args); };   // ทุก timer ครบเวลา
  return { dispatch, seed, store, log, cache, timers, elapse };
}

function req(u, o = {}) {
  return { url: new URL(u, SCOPE).href, method: "GET", mode: o.mode || "cors", cache: o.cache || "default", headers: new Map() };
}

test("1 asset(): put โยน QuotaExceededError → ยังได้คำตอบจากเน็ต 200", async () => {
  const env = makeEnv({ put: () => Promise.reject(quota()) });
  const d = env.dispatch(req("data/t/a.json?v=1"));
  const res = await d.responded;
  assert.strictEqual(res.status, 200);
  assert.strictEqual(await res.text(), "net:" + SCOPE + "data/t/a.json?v=1");
  assert.deepStrictEqual(env.log.put, [SCOPE + "data/t/a.json?v=1"]);
  const r = await d.settle();
  assert.ok(r.every(x => x.status === "fulfilled"), "งานเบื้องหลังต้องกลืน error");
});

test("2a fresh(): put โยน QuotaExceededError และไม่มีสำเนา → Response.error()", async () => {
  const env = makeEnv({ put: () => Promise.reject(quota()) });
  const res = await env.dispatch(req("app.js?v=2", { cache: "reload" })).responded;
  assert.strictEqual(res.type, "error");
});

test("2b fresh(): put สำเร็จ → สำเนาอยู่ในแคชแล้วตอนได้คำตอบ (ไม่รอ waitUntil)", async () => {
  const env = makeEnv();
  const d = env.dispatch(req("app.js?v=2", { cache: "reload" }));
  const res = await d.responded;
  assert.strictEqual(res.status, 200);
  assert.ok(env.cache().has(SCOPE + "app.js?v=2"));
});

test("3a asset(): คำตอบส่งก่อน put เสร็จ · การเก็บอยู่ใน waitUntil", async () => {
  let finish;
  const env = makeEnv({ put: (u, apply) => new Promise(r => { finish = () => { apply(); r(); }; }) });
  const d = env.dispatch(req("js/subj/tau.js?v=3"));
  const p = await peek(d.responded);
  assert.strictEqual(p.st, "done", "respondWith ต้องได้คำตอบโดยไม่รอ put");
  assert.strictEqual(p.val.status, 200);
  assert.ok(finish, "put ถูกเรียกแล้ว");
  assert.ok(d.waits.length >= 1);
  assert.strictEqual((await peek(Promise.all(d.waits))).st, "pending", "waitUntil รอ put อยู่");
  finish();
  await d.settle();
  assert.ok(env.cache().has(SCOPE + "js/subj/tau.js?v=3"));
});

test("3b fresh(): respondWith ยังไม่ได้คำตอบจนกว่า put จะเสร็จ", async () => {
  let finish;
  const env = makeEnv({ put: (u, apply) => new Promise(r => { finish = () => { apply(); r(); }; }) });
  const d = env.dispatch(req("app.js?v=4", { cache: "reload" }));
  assert.strictEqual((await peek(d.responded)).st, "pending");
  assert.ok(finish, "put ถูกเรียกแล้ว");
  finish();
  const p = await peek(d.responded);
  assert.strictEqual(p.st, "done");
  assert.strictEqual(p.val.status, 200);
});

test("4 prune: เก็บ app.js?v=2 → app.js?v=1 ถูกลบ ไฟล์อื่นอยู่ครบ · ขอ keys เฉพาะไฟล์เดียวกัน", async () => {
  for (const o of [{ cache: "reload" }, {}]) {
    const env = makeEnv();
    env.seed("app.js?v=1"); env.seed("app.css?v=1"); env.seed("data/t/x.json?v=1");
    const d = env.dispatch(req("app.js?v=2", o));
    await d.responded; await d.settle(); await flush();
    const keys = [...env.cache().keys()].map(k => k.slice(SCOPE.length)).sort();
    assert.deepStrictEqual(keys, ["app.css?v=1", "app.js?v=2", "data/t/x.json?v=1"]);
    assert.deepStrictEqual(env.log.keys, [SCOPE + "app.js?v=2"]);
  }
});

test("4b prune: href ไม่มี query → ไม่ลบรุ่นอื่น", async () => {
  const env = makeEnv();
  env.seed("figs/a.webp?v=1");
  const d = env.dispatch(req("figs/a.webp", { cache: "reload" }));
  await d.responded; await d.settle();
  assert.ok(env.cache().has(SCOPE + "figs/a.webp?v=1"));
  assert.ok(env.cache().has(SCOPE + "figs/a.webp"));
});

test("5 asset(): เน็ตล้มและไม่มีสำเนาตรงตัว → ได้สำเนารุ่นอื่น · ไม่มีเลย → Response.error()", async () => {
  const env = makeEnv({ fetch: () => Promise.reject(new TypeError("offline")) });
  env.seed("data/t/a.json?v=1", "old");
  assert.strictEqual(await (await env.dispatch(req("data/t/a.json?v=2")).responded).text(), "old");
  assert.strictEqual((await env.dispatch(req("data/t/zz.json?v=2")).responded).type, "error");
});

test("5b fresh(): เน็ตล้ม → ถอยไปสำเนาแบบเดิม", async () => {
  const env = makeEnv({ fetch: () => Promise.reject(new TypeError("offline")) });
  env.seed("app.js?v=1", "old");
  assert.strictEqual(await (await env.dispatch(req("app.js?v=2", { cache: "reload" })).responded).text(), "old");
});

test("6 asset(): มีสำเนาอยู่แล้ว → ได้สำเนาทันที และ fetch เบื้องหลัง 1 ครั้ง", async () => {
  const env = makeEnv();
  env.seed("figs/b.webp?v=1", "cached");
  const d = env.dispatch(req("figs/b.webp?v=1"));
  assert.strictEqual(await (await d.responded).text(), "cached");
  await d.settle(); await flush();
  assert.strictEqual(env.log.fetch.length, 1);
  assert.strictEqual(await env.cache().get(SCOPE + "figs/b.webp?v=1").clone().text(), "net:" + SCOPE + "figs/b.webp?v=1");
});

test("6b asset(): คำตอบไม่ ok ไม่ถูกเก็บ", async () => {
  const env = makeEnv({ fetch: () => okRes("nf", 404) });
  const d = env.dispatch(req("data/t/q.json?v=1"));
  assert.strictEqual((await d.responded).status, 404);
  await d.settle();
  assert.strictEqual(env.log.put.length, 0);
});

test("7 page(): เน็ตตอบ 503 และมีสำเนา SHELL → ได้สำเนา · ไม่มีสำเนา → คำตอบจากเน็ต", async () => {
  let env = makeEnv({ fetch: () => okRes("down", 503) });
  env.seed(SCOPE, "shell");
  assert.strictEqual(await (await env.dispatch(req("", { mode: "navigate" })).responded).text(), "shell");
  env = makeEnv({ fetch: () => okRes("down", 503) });
  const res = await env.dispatch(req("index.html", { mode: "navigate" })).responded;
  assert.strictEqual(res.status, 503);
  assert.strictEqual(await res.text(), "down");
});

test("7b page(): เน็ตตอบ 200 → ได้จากเน็ตและเก็บเป็น SHELL", async () => {
  const env = makeEnv({ fetch: () => okRes("new") });
  env.seed(SCOPE, "shell");
  assert.strictEqual(await (await env.dispatch(req("", { mode: "navigate" })).responded).text(), "new");
  await flush();
  assert.strictEqual(await env.cache().get(SCOPE).clone().text(), "new");
});

test("8 page(): ครบ 4 วินาทีและมีสำเนา → ได้สำเนาขณะ fetch ยังค้าง · ไม่มีสำเนา → รอเน็ต", async () => {
  let env = makeEnv({ fetch: never });
  env.seed(SCOPE, "shell");
  let d = env.dispatch(req("", { mode: "navigate" }));
  assert.strictEqual((await peek(d.responded)).st, "pending", "ยังไม่ครบ 4 วินาที");
  assert.ok(env.timers.some(t => t.ms === 4000));
  env.elapse();
  let p = await peek(d.responded);
  assert.strictEqual(p.st, "done", "ต้องได้สำเนาโดยไม่รอเน็ต");
  assert.strictEqual(await p.val.text(), "shell");

  let answer;
  env = makeEnv({ fetch: () => new Promise(r => { answer = r; }) });
  d = env.dispatch(req("", { mode: "navigate" }));
  await flush();
  env.elapse();
  assert.strictEqual((await peek(d.responded)).st, "pending", "ไม่มีสำเนา — รอเน็ต");
  answer(okRes("late"));
  p = await peek(d.responded);
  assert.strictEqual(p.st, "done");
  assert.strictEqual(await p.val.text(), "late");
});

test("9 asset(): res.clone() โยน → ยังได้คำตอบจากเน็ต", async () => {
  const env = makeEnv({ fetch: () => { const r = okRes("net"); r.clone = () => { throw new TypeError("body used"); }; return r; } });
  const d = env.dispatch(req("data/t/c.json?v=1"));
  const res = await d.responded;
  assert.strictEqual(res.status, 200);
  assert.strictEqual(await res.text(), "net");
  assert.strictEqual(env.log.put.length, 0);
});
