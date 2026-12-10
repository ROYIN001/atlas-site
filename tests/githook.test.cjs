"use strict";
// ตรวจด่าน .githooks/pre-commit — ทุกกรณีทำใน repo ชั่วคราวใต้ os.tmpdir() ไม่แตะ repo จริง
// ทุกคำสั่ง git และ sh รันโดยตัดตัวแปร GIT_* ของผู้รันออก (git ส่ง GIT_INDEX_FILE ฯลฯ ให้ hook)
const test = require("node:test");
const assert = require("node:assert");
const cp = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const HOOK = path.join(__dirname, "..", ".githooks", "pre-commit");

function cleanEnv(extra) {
  const env = {};
  for (const k of Object.keys(process.env)) {
    if (!/^GIT_/i.test(k)) env[k] = process.env[k];
  }
  env.ATLAS_ALLOW_DELETE = "";
  return Object.assign(env, extra || {});
}

function has(cmd, args) {
  try {
    const r = cp.spawnSync(cmd, args, { encoding: "utf8", env: cleanEnv() });
    return !r.error && r.status === 0;
  } catch (e) {
    return false;
  }
}
const SKIP =
  !has("git", ["--version"]) ? "ไม่มีคำสั่ง git" :
  !has("sh", ["-c", "exit 0"]) ? "ไม่มีคำสั่ง sh" : false;

function git(cwd, args) {
  const r = cp.spawnSync(
    "git",
    ["-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", ...args],
    { cwd, encoding: "utf8", env: cleanEnv() }
  );
  assert.strictEqual(r.status, 0, "git " + args.join(" ") + " ล้ม: " + r.stderr);
  return r.stdout;
}

const NAME = { data: (i) => "f" + i + ".json", figs: (i) => "g" + i + ".webp", claude: (i) => "c" + i + ".md" };

function prepare(dir) {
  git(dir, ["init", "-q"]);
  for (const d of ["data", "figs", "claude"]) {
    fs.mkdirSync(path.join(dir, d));
    for (let i = 0; i < 30; i++) {
      // เนื้อหาไม่ซ้ำกันทุกไฟล์ (กันการตรวจจับย้ายไฟล์สับสน)
      fs.writeFileSync(path.join(dir, d, NAME[d](i)), "unique content " + d + " " + i + " " + "x".repeat(i + 20) + "\n");
    }
  }
  git(dir, ["add", "-A"]);
  git(dir, ["commit", "-q", "-m", "init"]);
}

function runHook(dir, env) {
  return cp.spawnSync("sh", [HOOK.replace(/\\/g, "/")], {
    cwd: dir,
    encoding: "utf8",
    env: cleanEnv(env),
  });
}

function rm(dir, folder, count) {
  const files = [];
  for (let i = 0; i < count; i++) files.push(folder + "/" + NAME[folder](i));
  if (files.length) git(dir, ["rm", "-q", "--", ...files]);
}

function withRepo(fn) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "atlas-githook-"));
  try {
    prepare(dir);
    return fn(dir);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

test("ลบ 30 ไฟล์ใน data/ → หยุด (รหัส 1) และบอกจำนวน", { skip: SKIP }, () => {
  withRepo((dir) => {
    rm(dir, "data", 30);
    const r = runHook(dir);
    assert.strictEqual(r.status, 1);
    assert.match(r.stdout, /30/);
  });
});

test("ลบ 5 ไฟล์ใน data/ → ผ่าน", { skip: SKIP }, () => {
  withRepo((dir) => {
    rm(dir, "data", 5);
    assert.strictEqual(runHook(dir).status, 0);
  });
});

test("ลบ 30 ไฟล์พร้อม ATLAS_ALLOW_DELETE=1 → ผ่าน", { skip: SKIP }, () => {
  withRepo((dir) => {
    rm(dir, "data", 30);
    assert.strictEqual(runHook(dir, { ATLAS_ALLOW_DELETE: "1" }).status, 0);
  });
});

test("ลบ 30 ไฟล์ใน claude/ (นอกโฟลเดอร์เว็บ) → ผ่าน", { skip: SKIP }, () => {
  withRepo((dir) => {
    rm(dir, "claude", 30);
    assert.strictEqual(runHook(dir).status, 0);
  });
});

test("ไฟล์ hook ใน repo จริงไม่มีไบต์ \\r", () => {
  const buf = fs.readFileSync(HOOK);
  assert.ok(buf.length > 0);
  assert.strictEqual(buf.indexOf(13), -1);
});

test("ลบ 30 ไฟล์ใน figs/ → หยุด (รหัส 1)", { skip: SKIP }, () => {
  withRepo((dir) => {
    rm(dir, "figs", 30);
    assert.strictEqual(runHook(dir).status, 1);
  });
});

test("ย้าย 30 ไฟล์ภายใน data/ ไป data/sub/ → ผ่าน (ย้ายไม่ใช่ลบ)", { skip: SKIP }, () => {
  withRepo((dir) => {
    fs.mkdirSync(path.join(dir, "data", "sub"));
    for (let i = 0; i < 30; i++) git(dir, ["mv", "data/" + NAME.data(i), "data/sub/" + NAME.data(i)]);
    assert.strictEqual(runHook(dir).status, 0);
  });
});

test("ขอบเกณฑ์: ลบ 25 ไฟล์ → ผ่าน · ลบ 26 ไฟล์ → หยุด", { skip: SKIP }, () => {
  withRepo((dir) => {
    rm(dir, "data", 25);
    assert.strictEqual(runHook(dir).status, 0);
    git(dir, ["rm", "-q", "--", "figs/" + NAME.figs(0)]);
    assert.strictEqual(runHook(dir).status, 1);
  });
});
