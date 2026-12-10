"use strict";
// T13 — ผลควิซที่ทำครบแล้วต้องไม่ถูกทับด้วยรอบที่ทำค้าง
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const SRC = fs.readFileSync(path.join(__dirname, "..", "app.js"), "utf8");

function cut(startMarker) {
  const s = SRC.indexOf(startMarker);
  assert.ok(s >= 0, "ไม่พบ " + startMarker);
  const open = SRC.indexOf("{", s);
  let depth = 0, i = open;
  for (; i < SRC.length; i++) {
    const c = SRC[i];
    if (c === "{") depth++;
    else if (c === "}") { depth--; if (depth === 0) break; }
  }
  return { text: SRC.slice(s, i + 1), start: s, end: i + 1 };
}

const KEEP = cut("function quizKeep(");
const quizKeep = vm.runInNewContext("(" + KEEP.text + ")", { Date });

const D_PART = { done: 1, ok: 1, total: 5 };
const D_FULL = { done: 5, ok: 3, total: 5 };

test("ไม่มีระเบียนเดิม → ระเบียนใหม่", () => {
  for (const prev of [undefined, null]) {
    const r = quizKeep(prev, D_PART);
    assert.equal(r.done, 1); assert.equal(r.ok, 1); assert.equal(r.n, 5);
  }
});

test("ระเบียนเดิมยังไม่ครบ → ระเบียนใหม่", () => {
  const r = quizKeep({ done: 2, ok: 2, n: 5, t: 1 }, D_PART);
  assert.equal(r.done, 1);
});

test("n เป็น 0 ถือว่ายังไม่ครบ", () => {
  const r = quizKeep({ done: 0, ok: 0, n: 0, t: 1 }, D_PART);
  assert.equal(r.done, 1);
});

test("ครบ และจำนวนข้อตรงกัน แต่รอบใหม่ยังไม่ครบ → คืนอ็อบเจกต์เดิม", () => {
  const prev = { done: 5, ok: 5, n: 5, t: 1 };
  assert.equal(quizKeep(prev, D_PART), prev);
});

test("ครบ แต่จำนวนข้อไม่ตรง → ระเบียนใหม่", () => {
  const prev = { done: 4, ok: 4, n: 4, t: 1 };
  const r = quizKeep(prev, D_PART);
  assert.notEqual(r, prev);
  assert.equal(r.n, 5);
});

test("ครบ → ครบ ได้ผลรอบล่าสุด (แม้คะแนนต่ำลง)", () => {
  const prev = { done: 5, ok: 5, n: 5, t: 1 };
  const r = quizKeep(prev, D_FULL);
  assert.notEqual(r, prev);
  assert.equal(r.ok, 3);
});

test("ระเบียนเดิมไม่ใช่อ็อบเจกต์ → ระเบียนใหม่", () => {
  for (const prev of [7, "x", true]) {
    const r = quizKeep(prev, D_PART);
    assert.equal(r.done, 1);
  }
});

test("ระเบียนใหม่มีฟิลด์ done ok n t เท่านั้น", () => {
  const r = quizKeep(undefined, D_FULL);
  assert.deepEqual(Object.keys(r).sort(), ["done", "n", "ok", "t"]);
  assert.equal(typeof r.t, "number");
});

test("quizKeep ถูกใช้จริง 2 จุด และไม่มีการสร้างระเบียนตรง ๆ นอกฟังก์ชัน", () => {
  assert.equal(SRC.split("= quizKeep(").length - 1, 2);
  const outside = SRC.slice(0, KEEP.start) + SRC.slice(KEEP.end);
  const lit = "= { done: d.done, ok: d.ok, n: d.total, t: Date.now() };";
  assert.equal(outside.split(lit).length - 1, 0);
});

test("quizOfTopic ข้ามระเบียน null / ไม่ใช่อ็อบเจกต์ ไม่โยน", () => {
  const f = cut("function quizOfTopic(");
  const ctx = { QUIZ: { a: { 0: null, 1: { done: 2, ok: 1, n: 2 }, 2: 5 } } };
  const fn = vm.runInNewContext("(" + f.text + ")", ctx);
  const r = fn("a");
  assert.equal(r.done, 2); assert.equal(r.ok, 1); assert.equal(r.n, 2);
});
