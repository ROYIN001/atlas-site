/* STD2 core — ตัวช่วยร่วมของมาตรฐานกลาง v2 (namespace .std2 · แบบ 4 «ผสม») ใช้ร่วมกันทุกวิชา · ประกอบเข้า app.js ด้วย tools/std2/tools/integrate.py
   1) window.STEPS2(host, spec) — เปลือก DOM ของแอนิเมชันทีละขั้นตาม COMPONENTS.md ภาคผนวก A
        spec = {
          label:   "แอนิเมชันทีละขั้น",                 ป้ายเล็กหัววิดเจ็ต (ต่อท้ายด้วยป้าย «ผู้เรียบเรียงทำ» เสมอ · เปลี่ยนคำด้วย spec.ed)
          title:   "…",                                  หัวเรื่อง (html)
          legend:  [{ cls: "lg-meas dash", text: "ค่าที่วัด", color: "var(--s2-deep)"? }],   color = สีเอง (ตั้ง --c)
          steps:   [{ title: html, text: html, nums: [{ k: html, v: html | [html, …], big: bool, note: html }], alt: "คำบรรยายภาพสำหรับโปรแกรมอ่านจอ" }],
          caption: html,                                 figcaption ใต้วิดเจ็ต (ไม่บังคับ)
          height(w) → px,                                ความสูง canvas ตามความกว้าง (ไม่บังคับ)
          duration(from, to) → ms,                       เวลาเปลี่ยนขั้น (ค่าเริ่มต้น 650 · reduced motion = 0)
          draw(ctx, w, h, stepIndex, colors, anim)       วาดทั้งภาพ (พื้นหลังถูกเทให้แล้ว)
        }
        colors = อ่านจาก getComputedStyle(host) ทุกครั้งที่วาด: bg sunk ink ink2 ink3 line line2 grid wash wash2
                 ref(--accent) meas(--accent-2) lin(--s2-exp) new(--s2-new) deep(--s2-deep) trap(--s2-trap) ok crit font thai mono
        anim   = { p: 0…1 ความคืบหน้าของการเปลี่ยนขั้น, e: p แบบนุ่ม, from: ขั้นก่อนหน้า, to: ขั้นปัจจุบัน, seq: เลขครั้งที่เปลี่ยนขั้น,
                   fade(k[, delay]) → ความทึบ 0…1 ของสิ่งที่ปรากฏตั้งแต่ขั้น k (ค่อย ๆ ขึ้นเมื่อเดินหน้า ค่อย ๆ หายเมื่อถอยหลัง) }
        คืนค่า { el, canvas, go(k), step(), redraw() }
        รองรับ: คีย์ ←/→ (Home/End) เมื่อโฟกัสอยู่ในวิดเจ็ต · สลับธีมแล้ววาดใหม่ (ผ่าน LIVE ของ app.js หรือ observer ของตัวเอง)
                · ResizeObserver · prefers-reduced-motion · กว้าง 320–1000 px · canvas หนึ่งอันต่อวิดเจ็ต (verify.py นับ canvas = data-demo)
      window.STEPS2.pen(ctx, w, h, colors) — ชุดวาด: label (มีขอบพื้นหลัง ไม่ล้นขอบ) · arrow · dot · ring · seg
      window.STEPS2.nf(v, d) — ตัวเลขทศนิยมจุลภาค เครื่องหมายลบ «−»
   2) ตัวจัดการปุ่มกระโดด [data-jump2] (COMPONENTS.md §4): event delegation ระดับ document · เปิด <details> ที่ครอบอยู่
      · เลื่อนนุ่ม (หรือทันทีถ้า reduced motion) หลบแถบบนด้วย scroll-margin-top ของ CSS · ไม่เปลี่ยน location.hash
      · ย้ายโฟกัสไปที่ปลายทาง (ไม่เลื่อนซ้ำ) · แก้ตำแหน่งอีกครั้งถ้าเนื้อหาข้างบนเปลี่ยนความสูงระหว่างเลื่อน
   ไม่ประกาศ global อื่นนอกจาก window.STEPS2 และ window.STD2DEMOS */
window.STD2DEMOS = window.STD2DEMOS || {};
(function () {
  "use strict";
  const CIRC = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮";

  function reduced() {
    try { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { return false; }
  }
  function nf(v, d) {
    if (!isFinite(v)) return "—";
    const s = Math.abs(v).toFixed(d);
    return (v < 0 && Number(s) !== 0 ? "−" : "") + s.replace(".", ",");
  }
  function strip(html) {
    const t = document.createElement("div");
    t.innerHTML = String(html || "");
    /* MathML: ตัวอักษรมีขีด/ตัวหนอน (mover) → อักษร + เครื่องหมายผสม เพื่อให้ aria-label อ่านเป็น r̄, H̃ */
    t.querySelectorAll("mover").forEach(m => {
      const b = m.firstElementChild, a = m.lastElementChild, c = a ? a.textContent : "";
      const mk = c === "˜" || c === "~" ? "\u0303" : c === "¯" || c === "‾" ? "\u0304" : "";
      if (b && mk) m.replaceWith(document.createTextNode(b.textContent + mk));
    });
    return (t.textContent || "").replace(/\s+/g, " ").trim();
  }
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  const clamp01 = x => Math.max(0, Math.min(1, x));

  function colors(host) {
    const cs = getComputedStyle(host);
    const g = (n, fb) => cs.getPropertyValue(n).trim() || fb;
    const panel = g("--panel", "#FFFFFF");
    return {
      bg: panel, sunk: g("--panel-2", panel),
      ink: g("--ink", "#101A18"), ink2: g("--ink-2", "#465652"), ink3: g("--ink-3", "#788884"),
      line: g("--line", "#D0D9D6"), line2: g("--line-2", "#B6C2BE"), grid: g("--grid", "#E1E8E6"),
      wash: g("--wash", "#DCECE9"), wash2: g("--wash-2", "#F7E9D4"),
      ref: g("--accent", "#0B6B61"), meas: g("--accent-2", "#A85D08"),
      lin: g("--s2-exp", "#2E62A8"), new: g("--s2-new", "#B8325A"), deep: g("--s2-deep", "#6A4CA8"),
      trap: g("--s2-trap", g("--crit", "#A9382C")), ok: g("--ok", "#2C7A56"), crit: g("--crit", "#A9382C"),
      font: g("--s2-sans", '"IBM Plex Sans", "IBM Plex Sans Thai", system-ui, sans-serif'),
      thai: g("--s2-thai", '"IBM Plex Sans Thai", "IBM Plex Sans", system-ui, sans-serif'),
      mono: g("--s2-mono", '"IBM Plex Mono", ui-monospace, monospace')
    };
  }

  /* ชุดวาดบน canvas ที่ใช้ร่วมกัน (ข้อความมีขอบสีพื้นหลังจึงอ่านได้แม้ทับเส้น และถูกดันให้อยู่ในกรอบ) */
  function pen(ctx, W, H, C) {
    const narrow = W < 480;
    function font(sz, wt, mono) {
      ctx.font = (wt || 600) + " " + (sz * (narrow ? 0.92 : 1)).toFixed(1) + "px " + (mono ? C.mono : C.font);
    }
    function label(txt, x, y, color, o) {
      o = o || {};
      font(o.size || 13, o.weight || 600, o.mono);
      const tw = ctx.measureText(txt).width, al = o.align || "left";
      let left = al === "left" ? x : al === "right" ? x - tw : x - tw / 2;
      left = Math.max(4, Math.min(W - 4 - tw, left));
      y = Math.max(10, Math.min(H - 10, y));
      ctx.textAlign = "left"; ctx.textBaseline = o.base || "middle";
      ctx.lineJoin = "round"; ctx.lineWidth = o.halo === undefined ? 4 : o.halo; ctx.strokeStyle = C.bg;
      if (ctx.lineWidth > 0) ctx.strokeText(txt, left, y);
      ctx.fillStyle = color; ctx.fillText(txt, left, y);
      return { x: left, y: y, w: tw };
    }
    function arrow(x1, y1, x2, y2, color, w, head) {
      head = head || 8;
      const a = Math.atan2(y2 - y1, x2 - x1);
      ctx.save();
      ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = w || 1.8; ctx.setLineDash([]); ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2 - Math.cos(a) * head * 0.6, y2 - Math.sin(a) * head * 0.6); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x2, y2);
      ctx.lineTo(x2 - head * Math.cos(a - 0.42), y2 - head * Math.sin(a - 0.42));
      ctx.lineTo(x2 - head * Math.cos(a + 0.42), y2 - head * Math.sin(a + 0.42));
      ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    function dot(x, y, r, fill) {
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = fill; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = C.bg; ctx.stroke();
    }
    function ring(x, y, r, color, w) {
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = C.bg; ctx.fill(); ctx.lineWidth = w || 2; ctx.strokeStyle = color; ctx.stroke();
    }
    function seg(pts, color, w, dash, alpha) {
      if (!pts.length) return;
      ctx.save();
      ctx.globalAlpha *= alpha === undefined ? 1 : alpha;
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
      ctx.strokeStyle = color; ctx.lineWidth = w || 1.6; ctx.setLineDash(dash || []); ctx.lineJoin = "round"; ctx.stroke();
      ctx.restore();
    }
    return { narrow, font, label, arrow, dot, ring, seg };
  }

  function STEPS2(host, spec) {
    const steps = spec.steps || [];
    const N = steps.length;
    const fig = document.createElement("figure");
    fig.className = "anim";
    fig.setAttribute("aria-label", strip(spec.aria || ("แอนิเมชันทีละขั้น: " + spec.title)));
    const leg = (spec.legend || []).map(l =>
      '<span class="lg ' + (l.cls || "") + '"' + (l.color ? ' style="--c:' + l.color + '"' : "") + ">" + l.text + "</span>").join("");
    fig.innerHTML =
      '<div class="anim-head"><div><div class="anim-k">' + (spec.label || "แอนิเมชันทีละขั้น") +
        ' · <span class="ed">' + (spec.ed || "ผู้เรียบเรียงทำ") + "</span></div>" +
        '<div class="anim-t">' + spec.title + "</div></div></div>" +
      '<div class="anim-stage"><canvas role="img" tabindex="0"></canvas></div>' +
      (leg ? '<div class="anim-leg" aria-hidden="true">' + leg + "</div>" : "") +
      '<div class="anim-ctrl"><button type="button" class="ab ab-prev">◀ ย้อน</button>' +
        '<div class="anim-dots" role="group" aria-label="เลือกขั้น"></div>' +
        '<button type="button" class="ab ab-next">ถัดไป ▶</button></div>' +
      '<div class="anim-info"><div class="anim-cap" aria-live="polite"></div><div class="anim-nums"></div></div>' +
      (spec.caption ? '<figcaption class="anim-fc">' + spec.caption + "</figcaption>" : "");
    host.appendChild(fig);

    const stage = fig.querySelector(".anim-stage");
    const cv = stage.querySelector("canvas");
    const ctx = cv.getContext("2d");
    const dotsBox = fig.querySelector(".anim-dots");
    const prev = fig.querySelector(".ab-prev"), next = fig.querySelector(".ab-next");
    const cap = fig.querySelector(".anim-cap"), nums = fig.querySelector(".anim-nums");
    const dots = steps.map((s, k) => {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = String(k + 1);
      b.setAttribute("aria-label", "ขั้น " + (k + 1) + ": " + strip(s.title));
      b.addEventListener("click", () => go(k));
      dotsBox.appendChild(b);
      return b;
    });

    const st = { step: 0, from: 0, p: 1, t0: 0, dur: 0, seq: 0 };
    let W = 0, H = 0, DPR = 1;
    const rec = { draw: paint, ro: null, raf: 0 };

    function height(w) {
      if (spec.height) return Math.round(spec.height(w));
      return w < 520 ? Math.round(Math.min(440, w * 1.12)) : Math.round(Math.max(300, Math.min(500, w * 0.62)));
    }
    function size() {
      const w = Math.max(240, Math.round(stage.clientWidth || host.clientWidth || 600));
      if (w === W && cv.width) return false;
      W = w; H = height(w);
      DPR = Math.min(2, window.devicePixelRatio || 1);
      cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
      cv.style.height = H + "px";
      return true;
    }
    function fade(k, delay) {
      const d = delay === undefined ? 0.35 : delay;
      const now = st.step >= k ? 1 : 0, was = st.from >= k ? 1 : 0;
      if (now === was) return now;
      if (now) return clamp01((st.p - d) / Math.max(0.05, 1 - d - 0.05));   // ค่อย ๆ ขึ้นหลังกล้องขยับ
      return 1 - clamp01(st.p / 0.4);                                      // ถอยหลัง: หายเร็ว
    }
    function paint() {
      if (!W) size();
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
      const C = colors(host);
      ctx.globalAlpha = 1; ctx.setLineDash([]);
      ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H);
      ctx.save();
      try {
        spec.draw(ctx, W, H, st.step, C, { p: st.p, e: ease(st.p), from: st.from, to: st.step, seq: st.seq, fade: fade });
      } finally { ctx.restore(); }
    }
    function tick(now) {
      rec.raf = 0;
      st.p = st.dur > 0 ? clamp01((now - st.t0) / st.dur) : 1;
      paint();
      if (st.p < 1) rec.raf = requestAnimationFrame(tick);
    }
    function text() {
      const s = steps[st.step] || {};
      cap.innerHTML = '<h4><span class="st-n">' + (CIRC[st.step] || (st.step + 1) + ".") + "</span><span>" + (s.title || "") + "</span></h4>" +
        (s.text ? "<p>" + s.text + "</p>" : "");
      nums.innerHTML = (s.nums || []).map(n =>
        '<div class="nr"><span class="nk">' + n.k + "</span>" +
        [].concat(n.v).map(v => '<span class="nv' + (n.big ? " big" : "") + '">' + v + "</span>").join("") +
        (n.note ? '<span class="nv"><span class="src-note">' + n.note + "</span></span>" : "") + "</div>").join("");
      nums.hidden = !(s.nums && s.nums.length);
      dots.forEach((d, i) => {
        d.classList.toggle("on", i === st.step);
        d.classList.toggle("done", i < st.step);
        if (i === st.step) d.setAttribute("aria-current", "step"); else d.removeAttribute("aria-current");
      });
      prev.disabled = st.step === 0;
      next.disabled = st.step === N - 1;
      cv.setAttribute("aria-label", "ขั้น " + (st.step + 1) + " จาก " + N + ": " + strip(s.title) +
        (s.alt ? " — " + s.alt : "") + " (ใช้ปุ่มลูกศรซ้าย–ขวาเพื่อเปลี่ยนขั้น)");
    }
    function go(k) {
      k = Math.max(0, Math.min(N - 1, k));
      if (k === st.step && st.p >= 1) return;
      st.from = st.step; st.step = k; st.seq++;
      st.dur = reduced() ? 0 : (spec.duration ? spec.duration(st.from, k) : 650);
      st.t0 = performance.now(); st.p = st.dur > 0 ? 0 : 1;
      text();
      if (rec.raf) cancelAnimationFrame(rec.raf);
      if (st.dur > 0) rec.raf = requestAnimationFrame(tick); else paint();
    }
    prev.addEventListener("click", () => go(st.step - 1));
    next.addEventListener("click", () => go(st.step + 1));
    fig.addEventListener("keydown", e => {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.target && e.target.closest && e.target.closest("input, textarea, select, [contenteditable]")) return;
      let k = null;
      if (e.key === "ArrowRight") k = st.step + 1;
      else if (e.key === "ArrowLeft") k = st.step - 1;
      else if (e.key === "Home") k = 0;
      else if (e.key === "End") k = N - 1;
      if (k === null) return;
      e.preventDefault();
      go(k);
    });

    text();
    size();
    paint();
    if (window.ResizeObserver) {
      rec.ro = new ResizeObserver(() => { if (size()) paint(); });
      rec.ro.observe(stage);
    } else window.addEventListener("resize", () => { if (size()) paint(); });
    let live = false;
    try { if (typeof LIVE !== "undefined" && Array.isArray(LIVE)) { LIVE.push(rec); live = true; } } catch (e) { /* ไม่มี LIVE */ }
    if (!live) {   // นอกเว็บจริง (ต้นแบบ/หน้าเทสต์): สังเกตการสลับธีมเอง
      try { new MutationObserver(paint).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] }); } catch (e) { /* old browser */ }
      try { window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", paint); } catch (e) { /* old browser */ }
    }
    try {
      if (document.fonts) {
        document.fonts.ready.then(paint);
        document.fonts.addEventListener("loadingdone", paint);
      }
    } catch (e) { /* ignore */ }
    return { el: fig, canvas: cv, go: go, step: () => st.step, redraw: paint };
  }
  STEPS2.pen = pen;
  STEPS2.nf = nf;
  STEPS2.colors = colors;
  window.STEPS2 = STEPS2;

  /* ---------- ปุ่มกระโดด data-jump2 (COMPONENTS.md §4) ---------- */
  if (typeof document !== "undefined" && !document.__std2Jump) {   // typeof: tests/audit-integrity รัน app.js ใน vm ที่ไม่มี document
    document.__std2Jump = true;
    document.addEventListener("click", e => {
      const b = e.target && e.target.closest && e.target.closest("[data-jump2]");
      if (!b) return;
      const t = document.getElementById(b.getAttribute("data-jump2"));
      if (!t) return;
      e.preventDefault();                                   // ไม่แตะ location.hash (เว็บใช้ #s=<id>)
      for (let p = t; p; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true;
      if (!(parseFloat(getComputedStyle(t).scrollMarginTop) > 0)) t.style.scrollMarginTop = "124px";  // นอก .std2: หลบแถบบนเอง
      const smooth = !reduced();
      t.scrollIntoView({ behavior: smooth ? "smooth" : "auto", block: "start" });
      if (!t.hasAttribute("tabindex") && !/^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(t.tagName)) t.setAttribute("tabindex", "-1");
      try { t.focus({ preventScroll: true }); } catch (x) { /* old browser */ }
      /* รูปหรือหัวข้อที่โหลดทีหลังอาจดันเนื้อหาระหว่างเลื่อน — ตรวจซ้ำครั้งเดียวถ้าผู้อ่านไม่ได้เลื่อนเอง */
      let user = false;
      const stop = () => { user = true; };
      const evs = ["wheel", "touchstart", "keydown", "mousedown"];
      evs.forEach(n => window.addEventListener(n, stop, { passive: true, once: true }));
      setTimeout(() => {
        evs.forEach(n => window.removeEventListener(n, stop));
        if (user || !t.isConnected) return;
        const want = parseFloat(getComputedStyle(t).scrollMarginTop) || 0;
        if (Math.abs(t.getBoundingClientRect().top - want) > 24) t.scrollIntoView({ behavior: "auto", block: "start" });
      }, smooth ? 1100 : 250);
    });
  }
})();
