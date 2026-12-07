/* quiz2 — ควิซในเนื้อหา มาตรฐานกลาง v2 (namespace .std2) ใช้ร่วมกันทุกวิชา · data-demo="quiz2"
   อ่านข้อมูลจาก <script type="application/json"> ที่เป็นลูกของ host แล้วสร้าง DOM ตาม COMPONENTS.md §21
   รูปแบบ JSON: [{ q, type: "mc"|"num", options, answer, tol, explain, why?, unit?, hints?, wrong?, placeholder? }]
   - สร้าง <canvas> หนึ่งอันทันที (วงแหวนคะแนน) เพื่อให้ src/verify.py นับ canvas = data-demo ได้ตรง
   - สีอ่านจาก getComputedStyle(canvas) ภายใน draw() ทุกครั้ง (เห็นทั้งโทเคนของเว็บและ --s2-* ของ namespace)
   - ห้ามประกาศ global อื่นนอกจาก window.STD2DEMOS */
window.STD2DEMOS = window.STD2DEMOS || {};
(function () {
  "use strict";
  const LETTERS = "กขคงจฉชซ";
  const RECS = [];
  let seq = 0;
  function redrawAll() {
    for (let i = RECS.length - 1; i >= 0; i--) {
      if (!RECS[i].box.isConnected) RECS.splice(i, 1); else RECS[i].draw();
    }
  }
  try { new MutationObserver(redrawAll).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] }); } catch (e) { /* old browser */ }
  try { window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", redrawAll); } catch (e) { /* old browser */ }

  /* อ่านตัวเลขที่ผู้อ่านพิมพ์: «37,4» «37.4» «−2713,7» «3 336,44 км» «59,49°» «1,5·10⁻⁴» «1,5e-4»
     · จุลภาคหรือจุดเป็นทศนิยมก็ได้ (ถ้ามีทั้งสองแบบ ตัวที่อยู่ท้ายสุดคือทศนิยม ตัวอื่นเป็นตัวคั่นหลักพัน) · ตัดหน่วยท้ายทิ้ง */
  const SUPN = { "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁻": "-", "⁺": "+" };
  function parseNum(s) {
    s = String(s || "").replace(/[\s\u00A0\u2009\u202F']+/g, "").replace(/[−–‒]/g, "-")
      .replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]/g, c => SUPN[c])
      .replace(/[A-Za-zА-Яа-яЁё\u0E00-\u0E7F°%′″"]+$/, "");          // หน่วยท้าย (км, м, рад, °, องศา …)
    const pw = s.match(/^(.*?)[·*×xX]10\^?([-+]?\d+)$/);            // 1,5·10⁻⁴ → 1,5e-4
    if (pw) s = pw[1] + "e" + pw[2];
    const lc = s.lastIndexOf(","), ld = s.lastIndexOf(".");
    if (lc >= 0 && ld >= 0) {
      const dec = Math.max(lc, ld);
      s = s.slice(0, dec).replace(/[.,]/g, "") + "." + s.slice(dec + 1);
    } else if (lc >= 0) {
      if (s.indexOf(",") !== lc) return NaN;                          // จุลภาคหลายตัวโดยไม่มีจุด = กำกวม
      s = s.replace(",", ".");
    }
    if (!/^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/.test(s)) return NaN;
    return Number(s);
  }
  function el(tag, cls, html) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }

  function ring(cv, done, ok, total) {
    const s = 46, d = Math.min(window.devicePixelRatio || 1, 2);
    cv.width = s * d; cv.height = s * d; cv.style.width = s + "px"; cv.style.height = s + "px";
    const cs = getComputedStyle(cv);
    const col = n => cs.getPropertyValue(n).trim();
    const c = cv.getContext("2d");
    c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, s, s);
    const r = 19, a0 = -Math.PI / 2, T = Math.max(1, total);
    c.lineWidth = 5; c.lineCap = "butt";
    c.strokeStyle = col("--line") || "#ccc";
    c.beginPath(); c.arc(s / 2, s / 2, r, 0, Math.PI * 2); c.stroke();
    const aOk = Math.PI * 2 * ok / T, aNo = Math.PI * 2 * (done - ok) / T, gap = total > 1 ? 0.06 : 0;
    if (ok > 0) { c.strokeStyle = col("--ok") || "#2C7A56"; c.beginPath(); c.arc(s / 2, s / 2, r, a0, a0 + aOk - gap); c.stroke(); }
    if (done - ok > 0) { c.strokeStyle = col("--crit") || "#A9382C"; c.beginPath(); c.arc(s / 2, s / 2, r, a0 + aOk, a0 + aOk + aNo - gap); c.stroke(); }
    c.fillStyle = col("--ink") || "#111"; c.textAlign = "center"; c.textBaseline = "middle";
    c.font = '600 13px "IBM Plex Mono", ui-monospace, monospace';
    c.fillText(ok + "/" + total, s / 2, s / 2 + 0.5);
  }

  function mount(host) {
    const box = el("div", "quiz");
    const head = el("div", "quiz-h");
    const cv = el("canvas", "quiz-ring");
    cv.setAttribute("role", "img");
    const st = el("div", "quiz-st", "<b></b><span></span>");
    head.appendChild(cv); head.appendChild(st); box.appendChild(head);
    const src = host.querySelector('script[type="application/json"]');
    host.appendChild(box);

    let Q = [];
    try { Q = JSON.parse(src ? src.textContent : "[]"); if (!Array.isArray(Q)) Q = Q.qs || []; }
    catch (e) { Q = []; box.appendChild(el("div", "q-fb no", "<b class=\"v\">✗</b>ควิซนี้โหลดไม่สำเร็จ — JSON ผิดรูปแบบ")); }

    const state = [];               // true / false = ผลของครั้งแรกที่ตอบ
    const score = el("div", "q-score"); score.setAttribute("aria-live", "polite");
    const rec = {
      box,
      draw() {
        const done = state.filter(x => x !== undefined).length, ok = state.filter(x => x === true).length;
        ring(cv, done, ok, Q.length);
        cv.setAttribute("aria-label", "ถูก " + ok + " จาก " + Q.length + " ข้อ");
        st.querySelector("b").textContent = "ตอบแล้ว " + done + " / " + Q.length;
        st.querySelector("span").textContent = "ถูก " + ok + " ข้อ · นับเฉพาะครั้งแรกที่ตอบ";
      }
    };
    RECS.push(rec);
    if (typeof LIVE !== "undefined" && Array.isArray(LIVE)) LIVE.push(rec);   // เว็บจริง: สลับธีมแล้ววาดใหม่พร้อมเดโมอื่น

    function feedback(q, ok, html) {
      const fb = q.querySelector(".q-fb");
      fb.hidden = false;
      fb.className = "q-fb " + (ok ? "ok" : "no");
      fb.innerHTML = '<b class="v">' + (ok ? "✓ ถูก" : "✗ ยังไม่ถูก") + "</b>" + (html || "");
    }
    function update() {
      rec.draw();
      const done = state.filter(x => x !== undefined).length;
      const ok = state.filter(x => x === true).length;
      try {
        host.dispatchEvent(new CustomEvent("std2:quiz", { bubbles: true, detail: { done: done, ok: ok, total: Q.length } }));   // ให้ app.js เก็บผลต่อหัวข้อ (atlas-quiz-v1)
      } catch (e) { /* old browser */ }
      if (done < Q.length) { score.innerHTML = ""; return; }
      score.innerHTML = '<span class="sc-v">' + ok + " / " + Q.length + "</span><span>" +
        (ok === Q.length ? "ครบทุกข้อ — พร้อมสำหรับส่วนนี้" : "ทบทวนข้อที่ผิด แล้วลองใหม่") +
        '</span><button type="button" class="q-reset">ลองใหม่</button>';
      score.querySelector(".q-reset").addEventListener("click", reset);
    }

    const qEls = Q.map((item, qi) => {
      const q = el("div", "q");
      q.dataset.type = item.type === "num" ? "num" : "mc";
      q.appendChild(el("div", "q-t", '<span class="q-n">' + (qi + 1) + "</span>" + (item.q || "")));
      if (q.dataset.type === "mc") {
        const opts = el("div", "q-opts");
        opts.setAttribute("role", "group");
        opts.setAttribute("aria-label", "ตัวเลือกของข้อ " + (qi + 1));
        (item.options || []).forEach((o, k) => {
          const t = typeof o === "string" ? o : (o.t || "");
          const why = typeof o === "string" ? (item.why && item.why[k]) || "" : (o.why || "");
          const b = el("button", "", '<span class="o-k">' + LETTERS[k] + '</span><span class="o-t">' + t + "</span>");
          b.type = "button"; b.dataset.k = String(k);
          b.addEventListener("click", () => {
            const ok = k === Number(item.answer);
            if (state[qi] === undefined) state[qi] = ok;
            if (ok) {
              opts.querySelectorAll("button").forEach(x => { x.disabled = true; if (x !== b) x.classList.add("dim"); });
              b.classList.add("right");
              feedback(q, true, item.explain || "");
            } else {
              b.classList.add("wrong"); b.disabled = true;
              feedback(q, false, (why ? why + " · " : "") + "ลองเลือกใหม่");
            }
            update();
          });
          opts.appendChild(b);
        });
        q.appendChild(opts);
      } else {
        const id = "std2-q-" + (++seq);
        const row = el("div", "q-num",
          '<label class="sr" for="' + id + '">คำตอบข้อ ' + (qi + 1) + "</label>" +
          '<input id="' + id + '" type="text" inputmode="decimal" autocomplete="off" spellcheck="false" placeholder="' + (item.placeholder || "เช่น 12,3") + '">' +
          (item.unit ? '<span class="q-unit">' + item.unit + "</span>" : "") +
          '<button type="button" class="q-check">ตรวจคำตอบ</button>');
        q.appendChild(row);
        const inp = row.querySelector("input"), btn = row.querySelector(".q-check");
        const ans = Number(item.answer);
        const tol = item.tol !== undefined ? Number(item.tol) : Math.max(1e-9, Math.abs(ans) * 0.005);
        const check = () => {
          const v = parseNum(inp.value);
          if (!isFinite(v)) { feedback(q, false, "พิมพ์เป็นตัวเลข เช่น 12,3 (ใช้จุลภาคหรือจุดก็ได้)"); return; }
          const ok = Math.abs(v - ans) <= tol;
          let msg = item.explain || "";
          if (!ok) {
            const h = (item.hints || []).find(h => Math.abs(v - Number(h.v)) <= Number(h.tol || 0));
            msg = h ? h.msg : (item.wrong || "ยังไม่ตรง — ลองคำนวณใหม่ทีละพจน์");
          }
          if (state[qi] === undefined) state[qi] = ok;
          feedback(q, ok, msg);
          if (ok) { inp.disabled = true; btn.disabled = true; }
          update();
        };
        btn.addEventListener("click", check);
        inp.addEventListener("keydown", e => { if (e.key === "Enter") check(); });
      }
      const fb = el("div", "q-fb"); fb.hidden = true; fb.setAttribute("aria-live", "polite");
      q.appendChild(fb);
      box.appendChild(q);
      return q;
    });
    box.appendChild(score);

    function reset() {
      state.length = 0;
      qEls.forEach(q => {
        q.querySelectorAll(".q-opts button").forEach(x => { x.disabled = false; x.classList.remove("right", "wrong", "dim"); });
        const fb = q.querySelector(".q-fb"); fb.hidden = true; fb.innerHTML = "";
        const inp = q.querySelector("input");
        if (inp) { inp.disabled = false; inp.value = ""; q.querySelector(".q-check").disabled = false; }
      });
      update();
    }
    update();
    return rec;
  }

  mount.redraw = redrawAll;
  window.STD2DEMOS["quiz2"] = mount;
})();
