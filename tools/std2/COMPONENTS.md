# มาตรฐานกลาง v2 (STD2) — สเปกชิ้นส่วน (namespace `.std2`, แบบ 4 «ผสม») · ใช้ร่วมกันทุกวิชา

สำหรับผู้เขียนเนื้อหา (`topic-writer`) และผู้เขียนเดโม (`demo-writer`) · ทุก snippet ข้างล่างเป็น html ตรงตัวที่ใช้ได้ทันที
CSS: `tools/std2/std2.css` · แอนิเมชัน/ควิซ/ปุ่มกระโดด: `tools/std2/js/` · เครื่องมือ: `tools/std2/tools/` (ดู `tools/std2/README.md`) · ตัวอย่างจริงที่ผ่านการตรวจแล้ว: СН ЛА nav-7, nav-12 (`_work/navpilot/v2/src/`) · ต้นแบบหน้าตา: `_work/navpilot/proto/proto-nav7-v4.html`

ตัวอย่าง html ในเอกสารนี้ยกมาจาก СН ЛА nav-7 (id ขึ้นต้น `n7-`) — วิชาอื่นใช้โครงเดียวกัน เปลี่ยนแค่เนื้อหาและรหัส id

แนวคิดของแบบ 4 ในหนึ่งบรรทัด: **การ์ดหนึ่งใบต่อหัวข้อย่อย เลขใหญ่ Mono ในกรอบ ป้ายประเภทอยู่ในคอลัมน์ซ้ายของการ์ด (KEY · EXP · DEEP) มุมวงเล็บแบบช่องมองภาพ และตัวเลขผลลัพธ์แบบ Mono** — ป้าย ไอคอน และรหัส Mono ทั้งหมด CSS ใส่ให้เอง ผู้เขียน **ไม่ต้องพิมพ์** คำว่า «ใจความ» «อธิบาย» «SUM» «TRAP» ฯลฯ

---

## 0. กติกาที่ต้องผ่านทุกไฟล์

1. ครอบทั้งหัวข้อด้วย `<div class="std2">` (บรรทัดแรก) … `</div>` (บรรทัดสุดท้าย) — ห้ามปน namespace ของวิชาเดิม (เช่น `.nas`, `.eola`) ในหัวข้อเดียวกัน
2. **ห้ามใช้ backtick และ `${`** ในเนื้อหา (รวมถึงใน JSON ของควิซ)
3. **ห้าม `height="auto"` ใน SVG** — ใช้ `viewBox` + `style="width:100%;height:auto;display:block"` · สีใน SVG ใช้ `currentColor` หรือ `var(--accent)`
4. **กระโดดภายในหัวข้อใช้ปุ่ม `data-jump2` (§4) ไม่ใช่ `href="#<id>"`** · ลิงก์ข้ามหัวข้อ/วิชาใช้ `<a href="#/<วิชา>/<หัวข้อ>[/<id>]">` ได้ (router v5 — CLAUDE.md §13 · `tests/audit-integrity` ตรวจว่าปลายทางมีจริง) · `check.py` ยอมรับเฉพาะ `href="#/…"` (แก้ 8 ต.ค. 2026)
5. **id ต้องขึ้นต้นด้วยรหัสหัวข้อที่ไม่ซ้ำทั้งวิชา** เช่น СН ЛА `n7-s3`, `n12-s2` (วิชาอื่นตั้งรหัสสั้นของตัวเอง เช่น ТАУ `t6-`) · ตรวจด้วย `check.py --prefix` — ทุกหัวข้อของวิชาอยู่ในหน้าเดียวกัน id ซ้ำจะทำให้ปุ่มกระโดดผิดที่
6. หัวเรื่อง: หัวส่วน = `h3.sec-t` · หัวข้อย่อย = `h4.sub-t` · หัวเรื่องในเนื้อ/ในเจาะลึก = `h5` (เว็บใช้ `h2` เป็นชื่อหัวข้อแล้ว)
7. ภาษา: ประโยคไทยล้วน ศัพท์รัสเซียในวงเล็บ · ห้ามอักษรไทยติดซีริลลิก (regex `[ก-๙][А-яЁё]|[А-яЁё][ก-๙]` ต้องได้ 0) · ทศนิยมใช้จุลภาค · สิ่งที่ผู้เรียบเรียงคิด/คำนวณเองต้องมีป้าย `.ed` หรืออยู่ใน `.add`
8. สูตรเขียนเป็น MathML เท่านั้น (สร้างด้วย `mml.py` §25) — ห้ามใช้ LaTeX ดิบหรือรูปภาพของสูตร · ในย่อหน้ารัสเซียที่ยกมาคำต่อคำใช้ Unicode (X₀, A⁻¹, Δr̄) ได้ตามต้นฉบับ
9. คลาสที่ **ห้าม** ใช้ในเนื้อหา `.std2` เพราะชนกฎส่วนกลางของเว็บ: `.num` `.pill` `.stat` `.def` `.opt` `.opts` `.lede` `.eyebrow` `.m` `.mono` `.hidden` `.ring` `.track` `.callout` `.sechead` · ภายใน `.card` ห้ามใช้ `.ru` `.th` `.note` `.f`

## 1. ลำดับโครงของหนึ่งส่วน (учебный вопрос)

```
.sec-h            หัวส่วน                                  §2
.k-sum            สรุป 1 นาที                               §3
nav.tmap          แผนที่ย่อ (ถ้ามีหัวข้อย่อย ≥ 4)            §4
section.sub × N   การ์ดหัวข้อย่อย: .lead → .k-exp → details.deep   §5–§19
.k-trap           กับดักข้อสอบรวมท้ายส่วน                    §11
section.sub.prac  ฝึกสอบ: ควิซ + ปากเปล่า                    §20–§22
p.src             แหล่งอ้างอิง (ท้ายหัวข้อ)                   §24
```
หัวข้อที่มีหลายส่วนให้ซ้ำบล็อกนี้ต่อกันภายใน `.std2` เดียว

## 2. หัวส่วน

```html
<header class="sec-h" id="n7-q2">
  <div class="sec-kick">คำถามการเรียนข้อ 2 (учебный вопрос 2) · сл. 12–23</div>
  <h3 class="sec-t"><span class="sec-no">2.</span> <span lang="ru">Метод сравнения</span></h3>
  <p class="sec-th">วิธีเปรียบเทียบ — หาตำแหน่งยานจากจุดที่รู้คร่าว ๆ ด้วยพีชคณิตเชิงเส้น</p>
  <div class="chips"><span class="chip">คำถามสอบข้อ 18, 19, 20</span><span class="chip">แอนิเมชัน 6 ขั้น</span><span class="chip">ควิซ 3 ข้อ</span></div>
</header>
```
- `sec-kick` ได้คำนำ `SEC //` อัตโนมัติ · ชิปใส่ได้ 2–4 อัน (คำถามสอบ แบบจำลอง ควิซ)

## 3. สรุป 1 นาที

```html
<div class="blk k-sum" id="n7-sum">
  <div class="blk-l">สรุปใน 1 นาที</div>
  <ol class="sum-list">
    <li><b>ไม่ต้องแก้สมการไม่เชิงเส้น</b> เพราะมีข้อมูลล่วงหน้า (априорная информация) เสมอ จุดที่รู้คร่าว ๆ คือจุดอ้างอิง <math><msub><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mn>0</mn></msub></math></li>
    <li><b>เปรียบเทียบ</b> ค่าที่เครื่องวัดอ่านได้ <math><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover></math> กับค่าที่ «ควรอ่านได้» ผลต่างคือ <math><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover></math></li>
    <li><b>แก้ แล้วแก้ซ้ำ</b> ถ้า <math><mi>det</mi><mspace width="0.17em"/><mi>A</mi><mo>≠</mo><mn>0</mn></math> ได้ <math><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mo>=</mo><msup><mi>A</mi><mrow><mo form="prefix">−</mo><mn>1</mn></mrow></msup><mo>·</mo><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover></math></li>
  </ol>
  <div class="chain" aria-label="สายสูตรหลัก">
    <span class="ch-i"><math><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover><mo>=</mo><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover><mo form="prefix">−</mo><mi>F</mi><mo stretchy="false">(</mo><msub><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mn>0</mn></msub><mo stretchy="false">)</mo></math></span><span class="ch-a" aria-hidden="true">→</span>
    <span class="ch-i"><math><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mo>=</mo><msub><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mn>0</mn></msub><mo>+</mo><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover></math></span>
  </div>
</div>
```
- 3–5 ข้อ ขึ้นต้นแต่ละข้อด้วยคำสำคัญตัวหนา · `.chain` ไม่บังคับ (บนมือถือเรียงแนวตั้งและหมุนลูกศรลงเอง)

## 4. แผนที่ย่อของหัวข้อ (ปุ่มกระโดด)

```html
<nav class="tmap" aria-label="แผนที่ย่อของส่วนที่ 2">
  <div class="tmap-h">แผนที่ย่อ · ส่วนที่ 2</div>
  <ol>
    <li><button type="button" data-jump2="n7-s1"><span class="tm-n">2.1</span><span class="tm-t">ข้อมูลล่วงหน้า</span></button></li>
    <li><button type="button" data-jump2="n7-s2"><span class="tm-n">2.2</span><span class="tm-t">ทำให้เป็นเชิงเส้น</span></button></li>
    <li class="is-trap"><button type="button" data-jump2="n7-traps"><span class="tm-n">!</span><span class="tm-t">กับดักข้อสอบ</span></button></li>
    <li class="is-prac"><button type="button" data-jump2="n7-s8"><span class="tm-n">✓</span><span class="tm-t">ฝึกสอบ</span></button></li>
  </ol>
</nav>
```
- ชื่อในปุ่มสั้น ≤ 20 ตัวอักษร · 4 คอลัมน์บนจอกว้าง 2 คอลัมน์บนมือถือ
- **ต้องมี JS รองรับ** (ยังไม่มีใน app.js — ผู้ประกอบ app.js ต้องเพิ่มครั้งเดียว วางใกล้ `/* ---- v2: แถบล่างมือถือ` ท้ายไฟล์):
```js
document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("[data-jump2]");
  if (!b) return;
  const t = document.getElementById(b.dataset.jump2);
  if (!t) return;
  e.preventDefault();
  if (t.tagName === "DETAILS") t.open = true;
  t.scrollIntoView({ behavior: REDUCED ? "auto" : "smooth", block: "start" });
});
```
  ระยะหลบแถบบน (sticky topbar + topic-nav) มาจาก `scroll-margin-top: 124px` ใน CSS แล้ว — ไม่ต้องคำนวณใน JS · ถ้าไม่มี JS ปุ่มจะกดแล้วไม่เกิดอะไร (ไม่พัง)

## 5. การ์ดหัวข้อย่อย (โครงเต็ม)

```html
<section class="sub" id="n7-s1">
  <header class="sub-h"><span class="sub-no">2.1</span><div class="sub-tt"><h4 class="sub-t">ข้อมูลล่วงหน้า</h4><p class="sub-ru"><span lang="ru">Априорная информация</span> · сл. 13, 30</p></div></header>
  <p class="lead">ยานไม่เคย «อยู่ที่ใดก็ได้ในอวกาศ» เรารู้คร่าว ๆ เสมอว่ามันอยู่แถวไหน โจทย์จึงเปลี่ยนจาก «หาจุด» เป็น «หาค่าแก้ของจุดที่รู้คร่าว ๆ»</p>
  <div class="blk k-exp">
    <p>…คำอธิบายหลัก (ชิ้นส่วน §6–§18 วางในนี้)…</p>
  </div>
  <details class="deep">
    <summary><span class="deep-l">เจาะลึก</span><span class="deep-t">ข้อความเต็มของบรรยาย · ที่มาของชื่อ «วิธีเปรียบเทียบ»</span></summary>
    <div class="deep-b">
      <p>…เนื้อหาเจาะลึก…</p>
    </div>
  </details>
</section>
```
- ลูกตรงของ `.sub` มีได้แค่ `header.sub-h` · `p.lead` (1 อัน) · `div.blk.k-exp` (1 อัน) · `details.deep` (0–2 อัน) — ของอื่นทุกอย่างอยู่ **ใน** `.k-exp` หรือ `.deep-b`
- `.lead` = ใจความ 1–2 ประโยค (ผู้อ่านที่รีบอ่านแค่นี้ต้องได้เรื่อง) · จอกว้าง ≥ 600 px ของการ์ด: ป้าย KEY/EXP/DEEP ขึ้นในคอลัมน์ซ้ายเอง · มือถือ: «ใจความ» ขึ้นในกล่อง ป้าย EXP ซ่อน
- `.sub-no` ใส่เลขหัวข้อย่อยสั้น ๆ (`2.1`, `12.3`) ≤ 4 ตัว

## 6. ย่อหน้าอธิบาย

```html
<p>ผิวโลกโค้ง แต่สนามฟุตบอลดูแบน เพราะเรามองแค่ชิ้นเล็ก ๆ ชิ้นเดียว การหาจุดตัดของ <b>พื้นผิวตำแหน่ง</b> (поверхность положения) สามพื้นผิวจึงกลายเป็นการหาจุดตัดของระนาบสามระนาบ</p>
<ol class="tight">
  <li>คำนวณวิถีล่วงหน้าในขั้นวางแผนการบิน</li>
  <li>ผลการแก้ปัญหานำร่องของช่วงบินก่อนหน้า</li>
</ol>
<p class="muted">ส่วนนี้มีในข้อความบรรยายและตำราหน้า 98–99 แต่ไม่มีในสไลด์</p>
```
- ย่อหน้าละ 2–4 ประโยค · ตัวหนาเฉพาะศัพท์ที่ต้องจำ (ไม่เกิน 2–3 จุดต่อย่อหน้า) · `.muted` สำหรับหมายเหตุเล็ก

## 7. นิยามรัสเซีย (ข้อความที่ต้องท่อง/พูดได้)

```html
<div class="ru-box">
  <div class="ru-l">นิยามที่ต้องท่อง · сл. 31</div>
  <p lang="ru">«Градиентной называется матрица частных производных первичных навигационных параметров по координатам КА. Она содержит три строки и три столбца.»</p>
  <p class="ru-th">เมทริกซ์เกรเดียนต์คือเมทริกซ์ของอนุพันธ์ย่อยของ ПНП เทียบกับพิกัดของยาน มีสามแถวสามคอลัมน์</p>
</div>
```
- ป้าย `RU` CSS ใส่เอง · รายการรัสเซียหลายข้อใช้ `<ol class="ru-ol" lang="ru"><li>…</li></ol>` ภายในกล่องเดียวกัน · ข้อความยกยาวที่ไม่ต้องท่อง ให้ย้ายไปอยู่ในเจาะลึก

## 8. สูตร

**สูตรในบรรทัด** — MathML แบบ inline วางในประโยคได้เลย:
```html
<p>ถ้า <math><mi>det</mi><mspace width="0.17em"/><mi>A</mi><mo>≠</mo><mn>0</mn></math> ระบบมีผลเฉลย <math><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mo>=</mo><msup><mi>A</mi><mrow><mo form="prefix">−</mo><mn>1</mn></mrow></msup><mo>·</mo><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover></math></p>
```

**สูตรบล็อก + เลขสมการ + คำอธิบายตัวแปร**:
```html
<div class="eq"><div class="eq-m"><math display="block"><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mo>=</mo><msup><mi>A</mi><mrow><mo form="prefix">−</mo><mn>1</mn></mrow></msup><mo>·</mo><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover></math></div><span class="eq-n">(2.11)</span></div>
<dl class="eq-vars">
  <dt><math><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover></math></dt><dd>ค่าแก้พิกัด (поправки) ขนาด 3×1, км</dd>
  <dt><math><msup><mi>A</mi><mrow><mo form="prefix">−</mo><mn>1</mn></mrow></msup></math></dt><dd>เมทริกซ์ผกผันของเมทริกซ์เกรเดียนต์ มีได้เมื่อ <math><mi>det</mi><mspace width="0.17em"/><mi>A</mi><mo>≠</mo><mn>0</mn></math></dd>
  <dt><math><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover></math></dt><dd>ผลต่างของค่าที่วัดกับค่าคำนวณ</dd>
</dl>
```
- `.eq-n` ได้คำนำ `EQ` อัตโนมัติ (ใส่แค่ `(2.11)`) · ไม่มีเลขสมการก็ตัด `<span class="eq-n">` ทิ้งได้
- คำอธิบายสั้นบรรทัดเดียวใช้ `<p class="eq-note">…</p>` แทน `dl.eq-vars` ได้
- **หลายสูตรที่ต้องตัดบรรทัดบนมือถือ** (สูตรยาว เช่น การกระจายดีเทอร์มิแนนต์) แบ่งเป็นชิ้นใน `.eq-wrap`:
```html
<div class="eq"><div class="eq-m eq-wrap"><math display="block"><mi mathvariant="normal">Δ</mi><msub><mi>F</mi><mi>i</mi></msub><mo>=</mo><msub><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover><mi>i</mi></msub><mo>−</mo><msub><mi>F</mi><mi>i</mi></msub><mo stretchy="false">(</mo><msub><mi>X</mi><mn>0</mn></msub><mo>,</mo><msub><mi>Y</mi><mn>0</mn></msub><mo>,</mo><msub><mi>Z</mi><mn>0</mn></msub><mo stretchy="false">)</mo><mo>,</mo></math> <math display="block"><mi>i</mi><mo>=</mo><mn>1</mn><mo>,</mo><mn>2</mn><mo>,</mo><mn>3</mn></math></div><span class="eq-n">(2.10)</span></div>
```
- เมทริกซ์: `\mat{a & b \\ c & d}` (วงเล็บเหลี่ยม) · `\pmat` วงเล็บกลม · `\vmat` ดีเทอร์มิแนนต์ · สูตรกว้างเกินจอเลื่อนแนวนอนได้ในกล่องเอง ไม่ดันหน้า
- **สูตรพร้อมคำอธิบายข้างขวา** (ใช้กับขั้นของการวนซ้ำ):
```html
<div class="iter">
  <div><math display="block"><msup><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mrow><mo stretchy="false">(</mo><mi>k</mi><mo>+</mo><mn>1</mn><mo stretchy="false">)</mo></mrow></msup><mo>=</mo><msup><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mrow><mo stretchy="false">(</mo><mi>k</mi><mo stretchy="false">)</mo></mrow></msup><mo>+</mo><mo stretchy="false">(</mo><msup><mi>A</mi><mrow><mo stretchy="false">(</mo><mi>k</mi><mo stretchy="false">)</mo></mrow></msup><msup><mo stretchy="false">)</mo><mrow><mo form="prefix">−</mo><mn>1</mn></mrow></msup><mi mathvariant="normal">Δ</mi><msup><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover><mrow><mo stretchy="false">(</mo><mi>k</mi><mo stretchy="false">)</mo></mrow></msup></math><span>หยุดเมื่อค่าแก้เล็กกว่าเกณฑ์ เช่น 1 м</span></div>
</div>
```

## 9. ขั้นพิสูจน์ / ขั้นคำนวณ

```html
<h5>ที่มาของ «กระจายเป็นอนุกรมเทย์เลอร์» ทีละขั้น <span class="ed">ผู้เรียบเรียงเติม</span></h5>
<ol class="steps">
  <li><b>อนุพันธ์คือความชันของเส้นสัมผัส</b> ใกล้จุด <math><msub><mi>x</mi><mn>0</mn></msub></math> ประมาณได้ว่า <math><mi>f</mi><mo stretchy="false">(</mo><msub><mi>x</mi><mn>0</mn></msub><mo>+</mo><mi mathvariant="normal">Δ</mi><mi>x</mi><mo stretchy="false">)</mo><mo>≈</mo><mi>f</mi><mo stretchy="false">(</mo><msub><mi>x</mi><mn>0</mn></msub><mo stretchy="false">)</mo><mo>+</mo><mi>f</mi><mo>′</mo><mo stretchy="false">(</mo><msub><mi>x</mi><mn>0</mn></msub><mo stretchy="false">)</mo><mo>·</mo><mi mathvariant="normal">Δ</mi><mi>x</mi></math></li>
  <li><b>อนุกรมเทย์เลอร์บอกว่าตัดอะไรทิ้ง</b>
    <div class="eq-wrap"><math display="block"><mi>f</mi><mo stretchy="false">(</mo><msub><mi>x</mi><mn>0</mn></msub><mo>+</mo><mi mathvariant="normal">Δ</mi><mi>x</mi><mo stretchy="false">)</mo><mo>=</mo><mi>f</mi><mo stretchy="false">(</mo><msub><mi>x</mi><mn>0</mn></msub><mo stretchy="false">)</mo><mo>+</mo><mi>f</mi><mo>′</mo><mo stretchy="false">(</mo><msub><mi>x</mi><mn>0</mn></msub><mo stretchy="false">)</mo><mi mathvariant="normal">Δ</mi><mi>x</mi></math> <math display="block"><mo>+</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mi>f</mi><mo>″</mo><mo stretchy="false">(</mo><msub><mi>x</mi><mn>0</mn></msub><mo stretchy="false">)</mo><mi mathvariant="normal">Δ</mi><msup><mi>x</mi><mn>2</mn></msup><mo>+</mo><mo>…</mo></math></div></li>
  <li><b>ได้สมการเชิงเส้นหนึ่งแถว</b> ตัดพจน์ตั้งแต่กำลังสองทิ้ง</li>
</ol>
```
- เลขวงกลมและเส้นประเชื่อมขั้น CSS ทำเอง · ขึ้นต้นแต่ละขั้นด้วยชื่อขั้นตัวหนา · ห้ามข้ามขั้นพีชคณิต

## 10. เจาะลึก (พับเก็บ)

ดูโครงใน §5 · กติกา:
- `deep-t` = รายการสิ่งที่อยู่ข้างใน คั่นด้วย « · » (ให้ผู้อ่านตัดสินใจได้ว่าจะเปิดไหม)
- ของที่ควรอยู่ในเจาะลึก: ข้อความบรรยายเต็ม · การพิสูจน์ · หมายเหตุต้นฉบับ (§12) · ความรู้เสริม (§13) · ตัวอย่างตัวเลขละเอียด
- `.deep-l` («เจาะลึก») แสดงเฉพาะบนมือถือ บนจอกว้างป้าย DEEP อยู่ในคอลัมน์ซ้ายแทน — แต่ต้องใส่ไว้เสมอ

## 11. กับดักข้อสอบ

**ในเนื้อหา** (ตรงจุดที่อธิบายเรื่องนั้น):
```html
<div class="trap"><div class="trap-l">กับดักข้อสอบ</div><p>อนุพันธ์ย่อยคำนวณที่ <b>จุดอ้างอิง</b> เสมอ ไม่ใช่ที่จุดจริง</p></div>
```
**รวมท้ายส่วน** (แนะนำ — ผู้อ่านทบทวนก่อนสอบได้ในที่เดียว):
```html
<div class="blk k-trap" id="n7-traps">
  <div class="blk-l">กับดักข้อสอบ · รวมทั้งส่วน</div>
  <ul class="traps">
    <li><span class="tg">2.4</span><p>(2.6) ใช้ค่า <b>จริง</b> <math><msub><mi>F</mi><mi>i</mi></msub></math> ส่วน (2.10) ใช้ค่า <b>ที่วัด</b> <math><msub><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover><mi>i</mi></msub></math> ต้องแยกให้ออก</p></li>
    <li><span class="tg">2.7</span><p>ลักษณะเฉพาะมี <b>หกข้อ</b> ข้อดีหนึ่ง ข้อเสียห้า</p></li>
  </ul>
</div>
```
- `.tg` = เลขหัวข้อย่อยที่กับดักนั้นอยู่ (≤ 4 ตัวอักษร)

## 12. หมายเหตุต้นฉบับ (วางในเจาะลึก)

```html
<div class="srcnote"><div class="srcnote-l">หมายเหตุต้นฉบับ · сл. 29</div><p>สไลด์พิมพ์ <del>59°30′</del> ค่าที่ถูกคือ <ins>59,4898°</ins> เพราะ arccos(3300/6500) = 59,4898° · สไลด์ปัดเป็นลิปดา จึงได้ (3337,4; 5775,2) км แทน (3336,44; 5775,85) км</p></div>
```
- ต้องมีทั้ง «ค่าตามเอกสาร» (`del`) และ «ค่าที่ถูก» (`ins`) และเหตุผล — ห้ามแก้เงียบ ๆ

## 13. ผู้เรียบเรียงเสริม + ป้ายผู้เรียบเรียง

```html
<div class="add">
  <div class="add-l">ผู้เรียบเรียงเสริม · วิธีนิวตัน (метод Ньютона)</div>
  <p>ในคณิตศาสตร์ประยุกต์ กระบวนการนี้คือวิธีนิวตันสำหรับระบบสมการไม่เชิงเส้น ต้นทางไม่ได้เอ่ยชื่อนี้</p>
</div>
```
ป้ายสั้นในบรรทัด: `<span class="ed">ผู้เรียบเรียงคำนวณ</span>` (หรือ «ผู้เรียบเรียง» «ผู้เรียบเรียงเติม» «ผู้เรียบเรียงทำ»)

## 14. สูตรช่วยจำ / กล่องเสริมเล็ก

```html
<div class="tip">
  <div class="tip-l">สูตรผกผัน 2×2 <span class="ed">ผู้เรียบเรียง</span></div>
  <div class="eq-wrap"><math display="block"><msup><mi>A</mi><mrow><mo form="prefix">−</mo><mn>1</mn></mrow></msup><mo>=</mo><mfrac><mn>1</mn><mrow><mi>a</mi><mi>d</mi><mo>−</mo><mi>b</mi><mi>c</mi></mrow></mfrac><mrow><mo>[</mo><mtable><mtr><mtd><mi>d</mi></mtd><mtd><mo form="prefix">−</mo><mi>b</mi></mtd></mtr><mtr><mtd><mo form="prefix">−</mo><mi>c</mi></mtd><mtd><mi>a</mi></mtd></mtr></mtable><mo>]</mo></mrow></math></div>
  <p>สลับตัวบนเส้นทแยงหลัก เปลี่ยนเครื่องหมายตัวบนเส้นทแยงรอง แล้วหารด้วย <math><mi>a</mi><mi>d</mi><mo>−</mo><mi>b</mi><mi>c</mi></math></p>
</div>
```

## 15. รูปจากสไลด์

```html
<figure class="ifig" data-fig="nav7-f01"><div class="fw"><img alt="ผังบล็อกอัลกอริทึมวิธีเปรียบเทียบ: r̄₀ → คำนวณ F̄ ล่วงหน้าและเมทริกซ์เกรเดียนต์ → ผกผัน · เครื่องวัด → ΔF̄ → ค่าแก้ Δr̄ → วงบวกที่ป้อนกลับ"></div><figcaption><b>Л7 сл. 19</b>Общая структура алгоритма уточнения местоположения КА методом сравнения<span>เส้นล่างสุดที่ย้อนกลับไปทางซ้ายคือการวนซ้ำ — ถ้าให้วาดในห้องสอบต้องวาดเส้นนี้ด้วยเสมอ</span></figcaption></figure>
```
- **ต้องครบสามชั้น** `figure.ifig[data-fig] > div.fw > img` ไม่งั้นตัวโหลดรูปเงียบ · **ไม่ใส่ `src`** (ตัวโหลดใส่ `figs/<key>.webp` ให้เมื่อเลื่อนถึง) · `alt` บรรยายสิ่งที่เห็นเป็นไทย
- `figcaption`: `<b>` = ที่มา (บรรยาย/สไลด์) · ข้อความตรง = ชื่อรูปภาษารัสเซียตามต้นฉบับ · `<span>` = คำอธิบายไทย 1–2 บรรทัดว่าดูรูปอย่างไร
- รูปเล็กหลายรูปเรียงกัน: ครอบด้วย `<div class="ifigs">…</div>` · รูปไม่ถูกขยายเกินขนาดจริง (ไม่เบลอ)

## 16. ตาราง

```html
<div class="tw"><table>
  <thead><tr><th>ขั้น</th><th>ทำอะไร</th><th>ค่าตัวอย่างที่ 2</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>ค่าคำนวณที่จุดอ้างอิง</td><td class="eq-cell">β₀ = 59,4898° · H₀ = 129,00 км</td></tr>
    <tr><td>4</td><td>ผลต่างของค่าที่วัด</td><td class="eq-cell">Δβ = 0,5102° · ΔH = 170,00 км</td></tr>
  </tbody>
</table></div>
```
- `td.eq-cell` = ตัวเลข/สูตรสั้น (Mono, ไม่ตัดบรรทัด) · `td.ru-cell` = ข้อความรัสเซีย · ตาราง ≥ 4 คอลัมน์ใช้ `<div class="tw wide">` (กว้างขั้นต่ำ 560 px เลื่อนแนวนอนบนมือถือ และยื่นเต็มการ์ดบนจอกว้าง)

## 17. การ์ดสองคอลัมน์ (เทียบกัน)

```html
<div class="cols2">
  <div class="card"><h5>เปลี่ยนทุกรอบ</h5><ul><li>จุดอ้างอิง <math><msup><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mrow><mo stretchy="false">(</mo><mi>k</mi><mo stretchy="false">)</mo></mrow></msup></math></li><li>เมทริกซ์ <math><msup><mi>A</mi><mrow><mo stretchy="false">(</mo><mi>k</mi><mo stretchy="false">)</mo></mrow></msup></math></li></ul></div>
  <div class="card"><h5>ไม่เปลี่ยน</h5><ul><li>ค่าที่วัด <math><msub><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover><mn>1</mn></msub><mo>,</mo><msub><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover><mn>2</mn></msub><mo>,</mo><msub><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover><mn>3</mn></msub></math></li></ul></div>
</div>
```

## 18. รายการอัลกอริทึม · ลักษณะเฉพาะ ข้อดี/ข้อเสีย

```html
<ol class="algo">
  <li><span class="al-n">1</span><div><span class="al-tag pre">ก่อนวัด</span>คำนวณค่านามกำหนดของ ПНП <math><msub><mi>F</mi><mi>i</mi></msub><mo stretchy="false">(</mo><msub><mi>X</mi><mn>0</mn></msub><mo>,</mo><msub><mi>Y</mi><mn>0</mn></msub><mo>,</mo><msub><mi>Z</mi><mn>0</mn></msub><mo stretchy="false">)</mo></math></div></li>
  <li><span class="al-n">4</span><div><span class="al-tag meas">วัด</span>คำนวณผลต่าง <math><mi mathvariant="normal">Δ</mi><msub><mi>F</mi><mi>i</mi></msub><mo>=</mo><msub><mover accent="true"><mi>F</mi><mo stretchy="false">&#x02DC;</mo></mover><mi>i</mi></msub><mo>−</mo><msub><mi>F</mi><mi>i</mi></msub><mo stretchy="false">(</mo><msub><mi>X</mi><mn>0</mn></msub><mo>,</mo><msub><mi>Y</mi><mn>0</mn></msub><mo>,</mo><msub><mi>Z</mi><mn>0</mn></msub><mo stretchy="false">)</mo></math></div></li>
  <li><span class="al-n">6</span><div><span class="al-tag post">หลังวัด</span>บวกค่าแก้ <math><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mo>=</mo><msub><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mn>0</mn></msub><mo>+</mo><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover></math></div></li>
</ol>
<ol class="feat">
  <li class="pro"><span class="ft-n">1</span><span class="ft-tag">ข้อดี</span><p><b>ง่ายพอ</b> ไม่ต้องใช้เครื่องคำนวณซับซ้อน</p></li>
  <li class="con"><span class="ft-n">2</span><span class="ft-tag">ข้อเสีย</span><p><b>ข้อมูลน้อยที่สุด</b> จำนวนที่วัดเท่ากับจำนวนที่หา</p></li>
</ol>
```
- สองคอลัมน์บนจอกว้าง คอลัมน์เดียวบนมือถือ · `al-tag` มี `pre` / `meas` / `post`

## 19. โจทย์เฉลยทีละขั้น

```html
<div class="prob">
  <div class="ph"><span class="pn">โจทย์สอบข้อ 7</span><span class="pt" lang="ru">Определить координаты КА методом сравнения…</span></div>
  <div class="pbody">
    <div class="given"><span class="given-l">ข้อมูล</span>ดาวอยู่บนแกน +X · วัดได้ <math><mover accent="true"><mi>β</mi><mo stretchy="false">&#x02DC;</mo></mover><mo>=</mo><mn>60</mn><mo>°</mo></math>, <math><mover accent="true"><mi>H</mi><mo stretchy="false">&#x02DC;</mo></mover><mo>=</mo><mn>299</mn></math> км · จุดอ้างอิง (3300; 5600) км</div>
    <details class="sol">
      <summary>ดูเฉลยทีละขั้น</summary>
      <ol class="steps">
        <li>ค่าคำนวณ: <math><msub><mi>r</mi><mn>0</mn></msub><mo>=</mo><mn>6500</mn></math> км, <math><msub><mi>β</mi><mn>0</mn></msub><mo>=</mo><mn>59,4898</mn><mo>°</mo></math>, <math><msub><mi>H</mi><mn>0</mn></msub><mo>=</mo><mn>129</mn></math> км</li>
        <li>ผลต่าง: <math><mi mathvariant="normal">Δ</mi><mi>β</mi><mo>=</mo><mn>0,5102</mn><mo>°</mo></math> = 0,0089053 рад, <math><mi mathvariant="normal">Δ</mi><mi>H</mi><mo>=</mo><mn>170</mn></math> км</li>
      </ol>
      <div class="ansline"><span class="ans-k">คำตอบ</span><span class="ans-v">r̄₁ = (3336,44; 5775,85) км</span></div>
    </details>
  </div>
</div>
```
- โจทย์และข้อมูลเห็นเสมอ เฉลยพับไว้ (ให้ลองคิดก่อน) · ข้อความโจทย์ของภาควิชาใส่ภาษารัสเซียตรงตัวใน `.pt` · `.ans-v` เป็น Mono ใช้ Unicode (ไม่ใช่ MathML) เพื่อให้คัดลอกได้

## 20. การ์ดฝึกสอบ

```html
<section class="sub prac" id="n7-s8">
  <header class="sub-h"><span class="sub-no" aria-hidden="true"></span><div class="sub-tt"><h4 class="sub-t">ฝึกสอบ</h4><p class="sub-ru">ควิซ 3 ข้อ · ซ้อมตอบปากเปล่า</p></div></header>
  <div class="blk k-prac">
    <div class="blk-l">ก · ควิซ 3 ข้อ</div>
    …ควิซ §21…
  </div>
  <div class="blk k-prac oral">
    <div class="blk-l">ข · ซ้อมสอบปากเปล่า · คำถามสอบข้อ 20</div>
    <p class="oral-how">พูดคำตอบออกเสียงเป็นภาษารัสเซียสามถึงห้านาที แล้วแตะที่คำถามเพื่อเปิดคำตอบตัวอย่างมาเทียบ คำที่ไฮไลต์คือคำที่ผู้สอบรอฟัง</p>
    …details.qa §22 (หนึ่งอันต่อคำถาม)…
  </div>
</section>
```
- `.sub-no` ของการ์ดฝึกสอบว่างไว้ — CSS ใส่ไอคอนเป้าและป้าย EXAM เอง

## 21. ควิซ (`data-demo="quiz2"`)

```html
<div data-demo="quiz2"><script type="application/json">
[{"type":"mc","q":"ในการวนซ้ำแต่ละรอบ อะไรที่ <b>ไม่</b> เปลี่ยน",
  "options":[{"t":"จุดอ้างอิง <math><msup><mover accent=\"true\"><mi>r<\/mi><mo stretchy=\"false\">&#x00AF;<\/mo><\/mover><mrow><mo stretchy=\"false\">(<\/mo><mi>k<\/mi><mo stretchy=\"false\">)<\/mo><\/mrow><\/msup><\/math>","why":"จุดอ้างอิงเปลี่ยนทุกรอบ"},
             {"t":"ค่าที่วัด <math><msub><mover accent=\"true\"><mi>F<\/mi><mo stretchy=\"false\">&#x02DC;<\/mo><\/mover><mn>1<\/mn><\/msub><mo>,<\/mo><msub><mover accent=\"true\"><mi>F<\/mi><mo stretchy=\"false\">&#x02DC;<\/mo><\/mover><mn>2<\/mn><\/msub><mo>,<\/mo><msub><mover accent=\"true\"><mi>F<\/mi><mo stretchy=\"false\">&#x02DC;<\/mo><\/mover><mn>3<\/mn><\/msub><\/math>"},
             {"t":"เมทริกซ์เกรเดียนต์ <math><mi>A<\/mi><\/math>","why":"คำนวณใหม่ที่จุดอ้างอิงล่าสุด"}],
  "answer":1,"explain":"ทุกรอบใช้ค่าที่วัดชุดเดิม (Л7 абз. 62–64)"},
 {"type":"num","q":"คำนวณ ΔX เป็น км ทศนิยมหนึ่งตำแหน่ง","answer":37.44,"tol":0.15,"unit":"км","placeholder":"เช่น 12,3",
  "explain":"−48,87 + 86,31 = 37,44 ≈ 37,4 км <span class=\"ed\">ผู้เรียบเรียงคำนวณ</span>",
  "hints":[{"v":-2713.69,"tol":2,"msg":"ลืมแปลง Δβ เป็นเรเดียน"}],
  "wrong":"ลองแทนค่าทีละพจน์"}]
</script></div>
```
**รูปแบบ JSON** — อาร์เรย์ของข้อ (หรือ `{"qs":[…]}`) แต่ละข้อ:

| คีย์ | ชนิด | ความหมาย |
|---|---|---|
| `q` | html | คำถาม (มี MathML ได้) |
| `type` | `"mc"` \| `"num"` \| `"order"` \| `"match"` | ปรนัย / ตัวเลข / เรียงลำดับ / จับคู่ (JSON ของสองชนิดหลัง: WRITER-CHEAT §6) |
| `options` | อาร์เรย์ | (mc) ตัวเลือก: สตริง html หรือ `{"t": html, "why": html}` — `why` แสดงเมื่อเลือกข้อนั้นผิด · ตัวอักษร ก ข ค ง ใส่ให้เอง |
| `why` | อาร์เรย์ | (mc, ทางเลือก) เหตุผลรายตัวเลือกแบบขนาน ถ้า `options` เป็นสตริงล้วน |
| `answer` | ตัวเลข | (mc) ดัชนีเริ่มที่ 0 · (num) ค่าที่ถูก (จุดทศนิยมแบบ JSON) |
| `tol` | ตัวเลข | (num) ความคลาดที่ยอมรับ ค่าเริ่มต้น 0,5 % ของ `answer` |
| `explain` | html | แสดงเมื่อตอบถูก — อ้างที่มา (สไลด์/ตำรา) |
| `unit`, `placeholder` | สตริง | (num) หน่วยหลังช่อง · ข้อความในช่องว่าง |
| `hints` | อาร์เรย์ | (num) ความผิดที่พบบ่อย `{"v": ค่า, "tol": ช่วง, "msg": html}` — ตรงค่าไหนแสดงข้อความนั้น |
| `wrong` | html | (num) ข้อความเมื่อผิดแต่ไม่ตรง `hints` |

- ผู้อ่านพิมพ์ `37,4` / `37.4` / `−2713,7` ได้ · นับคะแนนเฉพาะครั้งแรกที่ตอบแต่ละข้อ · กด «ลองใหม่» เริ่มใหม่ได้
- **JSON ต้องถูกต้อง** — ให้สร้างด้วย `json.dumps(..., ensure_ascii=False)` แล้วแปลงสูตรด้วย `mml.convert()` (มันแปลง `$…$` ในสตริง JSON และ escape เครื่องหมายคำพูดของ MathML ให้เอง) · ห้ามมี `</script` ในข้อความ (convert แปลง `</` เป็น `<\/` ให้แล้ว)
- ทุกครั้งที่ผู้อ่านตอบ quiz2 ส่งเหตุการณ์ `std2:quiz` (bubbles · `detail = {done, ok, total}`) ขึ้นจาก host — app.js เก็บผลต่อหัวข้อใน `atlas-quiz-v1` ให้สารบัญ/แถบข้างใช้ (ดู `_work/layout/README.md`)
- ตัวเดโม: `tools/std2/js/quiz.js` (ลงทะเบียน `window.STD2DEMOS["quiz2"]`) — อยู่ในบล็อก STD2 ของ app.js แล้ว ใช้ได้ทุกวิชาโดยไม่ต้องคัดลอก
- เดโมนี้สร้าง `<canvas>` วงแหวนคะแนน 1 อัน (verify.py นับ canvas = data-demo) · DOM ที่สร้าง (CSS รองรับแล้ว): `.quiz > .quiz-h (canvas.quiz-ring + .quiz-st) + .q[data-type] (.q-t > .q-n · .q-opts > button[data-k] > .o-k + .o-t · .q-num > input + .q-unit + .q-check · .q-fb.ok|.no) + .q-score (.sc-v + .q-reset)`

## 22. ฝึกสอบปากเปล่า / คำถามสอบ (`details.qa` — ไม่ใช้ JS)

```html
<details class="qa" id="n7-oral20">
  <summary><span class="qa-n">№ 20</span><span class="qa-q" lang="ru">Метод сравнения. Алгоритм решения навигационной задачи</span></summary>
  <div class="ans">
    <div class="ans-ru" lang="ru">
      <div class="ans-l" lang="th">คำตอบตัวอย่าง · เรียบเรียงจากสไลด์ ข้อความบรรยาย และตำรา</div>
      <p>Алгоритм включает следующие этапы. 1) По приближённым координатам <mark>номинальной точки</mark> рассчитывают <mark>«счислимые» значения</mark> ПНП. 2) Вычисляют <mark>частные производные</mark> и составляют <mark>градиентную матрицу A</mark>…</p>
    </div>
    <div class="ans-th">
      <div class="ans-l">คำอธิบายไทย</div>
      <p><b>ต้องวาดบนกระดาน:</b> ผังบล็อกของสไลด์ 19 พร้อมวงป้อนกลับ</p>
      <p><b>ห้ามลืมพูด:</b> ขั้น 1–3 ทำได้ก่อนการวัด · ขั้น 5 ทำด้วยการวนซ้ำ</p>
    </div>
  </div>
</details>
```
- summary = คำถามรัสเซียตามรายการคำถามสอบ (มีเลขข้อ) · ปุ่ม «เปิดคำตอบ/ซ่อน» CSS ใส่เอง
- `<mark>` = คำสำคัญที่ผู้สอบรอฟัง (5–12 จุดต่อคำตอบ) · คำอธิบายไทยบอก «ต้องพูด/วาดอะไร» ไม่ใช่แปลทั้งคำตอบ
- ใช้โครงเดียวกันกับ «คำถามควบคุม» (Контрольные вопросы) ได้

## 23. จุดวางแบบจำลอง

```html
<p>ลองกดปุ่ม «ตัวอย่างบรรยาย» แล้วดูว่าจุดใหม่เข้าใกล้จุดตัดจริงเร็วแค่ไหน</p>
<div data-demo="nav7-iter"></div>
```
- วางใน `.k-exp` ตรงจุดที่อธิบายเรื่องนั้น พร้อมย่อหน้านำ «ลองทำอะไร แล้วสังเกตอะไร» · บนจอกว้าง แบบจำลองยื่นเต็มความกว้างการ์ดเอง
- `.demo` ที่ `buildDemo` สร้าง CSS จัดให้ครบ (หัว ปุ่ม `.on` ตัวเลื่อน readout legend คำอธิบาย) — ไม่ต้องเขียน CSS เพิ่ม

## 24. บรรทัดแหล่งอ้างอิง (ท้ายหัวข้อ)

```html
<p class="src">แหล่งอ้างอิง: <b>Лекция 7 (текст + 31 слайд)</b> · <span lang="ru">Голяков А. Д. и др. Системы навигации летательных аппаратов, 2018 — §2.4 «Метод сравнения» с. 96–102</span> · คำถามสอบข้อ 18–20</p>
```

## 25. แปลงสูตรด้วย mml.py

ไฟล์: `tools/std2/tools/mml.py` (ไม่ต้องติดตั้งอะไร) · แปลงทั้งโฟลเดอร์ด้วย `tools/build_topic.py`
```python
import sys; sys.path.insert(0, "<repo>/tools/std2/tools")
from mml import tex, convert
tex(r"\Delta \vec{r} = A^{-1} \cdot \Delta \vec{F}")        # สูตรในบรรทัด  -> <math>…</math>
tex(r"\vec{r} = \vec{r}_0 + \Delta \vec{r}", True)          # สูตรบล็อก     -> <math display="block">…</math>
html = convert(open("nav-7.src.html", encoding="utf-8").read())   # แปลง $…$ และ $$…$$ ทั้งไฟล์ (รวม JSON ของควิซ)
```
บรรทัดคำสั่ง: `python3 mml.py 'A^{-1}'` · `python3 mml.py --block 'A^{-1}'` · `python3 mml.py --file nav-7.src.html nav-7.html`

ตัวอย่างผลลัพธ์จริง — `tex(r"Δ\vec{r} = A^{-1}·Δ\vec{F}")`:
```html
<math><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>r</mi><mo stretchy="false">&#x00AF;</mo></mover><mo>=</mo><msup><mi>A</mi><mrow><mo form="prefix">−</mo><mn>1</mn></mrow></msup><mo>·</mo><mi mathvariant="normal">Δ</mi><mover accent="true"><mi>F</mi><mo stretchy="false">&#x00AF;</mo></mover></math>
```
ไวยากรณ์ที่รองรับ: `a_b` `a^b` `a_{..}^{..}` · `\frac{a}{b}` `\sqrt{a}` · `\vec{r}` (ขีดบนตามสัญกรณ์ภาควิชา) · `\til{F}` (ตัวหนอน = ค่าที่วัด) · `\dot{φ}` `\ddot{φ}` (อนุพันธ์ตามเวลา) `\hat{P}` (ค่าประมาณ) `\bar{x}` (เพิ่ม 8 ต.ค. 2026 · `ϑ` = `\vartheta` เป็นตัวแปรได้) · `\mat{a & b \\ c & d}` `\pmat` `\vmat` · `\op{det}` `\op{grad}` `\op{cos}` (ชื่อฟังก์ชันตัวตรง) · `\t{ข้อความ}` · `\, \; \quad \qquad` · `\vbar` · `\alpha…\omega \Delta \partial \cdot \times \ne \approx \le \ge \to \pm \infty` (หรือพิมพ์อักษร Unicode ตรง ๆ: Δ ∂ · ≠ ≈ →) · ตัวเลขใช้จุลภาค `0,50769` · `-` กลายเป็น «−»
- เครื่องหมาย `$` ในเนื้อหาจะถูกตีเป็นสูตรเสมอ — ถ้าต้องการ `$` จริงให้ใช้ `&#36;`
- ตรวจผลด้วยตาทุกครั้ง: ตัวห้อยของตัวอักษรที่มีขีด (`\vec{r}_0`) ต้องเขียน `\vec{r}_0` ไม่ใช่ `\vec{r_0}`

---

## ภาคผนวก A — สำหรับผู้เขียนเดโม

**สี:** `CV("--accent")` อ่านจาก `:root` ได้เฉพาะโทเคนของเว็บ · สีประเภทของ namespace (`--s2-exp`, `--s2-deep`, `--s2-new`, `--s2-trap-bg` …) อยู่บน `.std2` จึงต้องอ่านด้วย `getComputedStyle(host).getPropertyValue("--s2-new")` ภายใน `draw()` · ชุดสีของแอนิเมชันวิธีเปรียบเทียบ: ค่าที่วัด `--accent-2` · ค่าที่จุดอ้างอิง `--accent` · ค่าประมาณเชิงเส้น `--s2-exp` · ผลลัพธ์ใหม่ `--s2-new` · พื้น `--panel` · กริด `--grid`

**เปลือก DOM ของแอนิเมชันทีละขั้น** (CSS รองรับแล้ว — เดโมสร้าง DOM นี้ใน host แล้ววาดลง canvas):
```html
<figure class="anim" aria-label="แอนิเมชันวิธีเปรียบเทียบทีละขั้น">
  <div class="anim-head"><div><div class="anim-k">แอนิเมชันทีละขั้น · <span class="ed">ผู้เรียบเรียงทำ</span></div><div class="anim-t">วิธีเปรียบเทียบกับตัวอย่างที่ 2 (сл. 25–29)</div></div></div>
  <div class="anim-stage"><canvas role="img" aria-label="…"></canvas></div>
  <div class="anim-leg" aria-hidden="true"><span class="lg lg-meas dash">ค่าที่วัด</span><span class="lg lg-ref">ค่าที่จุดอ้างอิง</span><span class="lg lg-lin dash">เส้นตรงประมาณ</span><span class="lg lg-new dot">จุดที่แก้แล้ว</span></div>
  <div class="anim-ctrl"><button type="button" class="ab ab-prev">◀ ย้อน</button><div class="anim-dots" role="group" aria-label="เลือกขั้น"><button type="button" class="done">1</button><button type="button" class="on" aria-current="step">2</button><button type="button">3</button></div><button type="button" class="ab ab-next">ถัดไป ▶</button></div>
  <div class="anim-info">
    <div class="anim-cap" aria-live="polite"><h4><span class="st-n">②</span><span>ค่าที่ «ควรวัดได้»</span></h4><p>…</p></div>
    <div class="anim-nums"><div class="nr"><span class="nk">มุมที่ควรวัดได้</span><span class="nv">β₀ = 59,4898°</span></div><div class="nr"><span class="nk">ผลรอบแรก</span><span class="nv big">r̄₁ = (3336,44; 5775,85) км</span></div></div>
  </div>
  <figcaption class="anim-fc">ข้อมูลโจทย์ตามตัวอย่างที่ 2 ของบรรยาย (Л7 абз. 76–78 · сл. 25)</figcaption>
</figure>
```
ตัวอย่างการทำงานเต็ม (กล้องซูม/หมุน ขั้น 1–6 ตัวเลขคำนวณสด) ใช้เอนจิน `window.STEPS2(host, spec)` จาก `tools/std2/js/core.js` (สเปกอยู่ที่หัวไฟล์) — ดูตัวอย่างจริง `_work/navpilot/demos/nav7-steps.js`, `nav12-chain.js` · เดโมของแต่ละวิชาลงทะเบียนใน `window.<วิชา>DEMOS` ของวิชานั้น ไม่ใช่ใน STD2DEMOS

## ภาคผนวก B — การขึ้นเว็บจริง (ผู้ประกอบ)

1. บล็อกกลาง: `python3 tools/std2/tools/integrate.py` — เขียน/แทนที่บล็อก `/* ===== STD2 CSS BEGIN … END */` ท้าย app.css และบล็อก `/* ===== STD2 JS BEGIN … END */` ใน app.js (ก่อน `/* ================= APP`) แบบ idempotent แล้ว `node --check` · **แก้ CSS/JS กลางที่ `tools/std2/` เท่านั้น** แล้วรันซ้ำ — ทุกวิชาได้ผลพร้อมกัน จึงต้องตรวจทุกวิชาที่ใช้ `.std2` หลังแก้
2. เนื้อหาของวิชา: `data/t/<วิชา>__<หัวข้อ>.json` = `{"html": "<div class=\"std2\">…</div>"}` · เดโมเฉพาะวิชาอยู่ในบล็อกของวิชานั้น (เช่น NAVDEMOS ของ СН ЛА ผ่าน `_work/navpilot/build.py`)
3. เปลี่ยน `?v=` ใน index.html ทั้ง app.css และ app.js · ฟอนต์ Noto Sans Math อยู่ในลิงก์ Google Fonts แล้ว
4. CSS ใช้ container queries (`@container`) — Chrome/Edge 105+, Safari 16+, Firefox 110+ · เบราว์เซอร์เก่ากว่านั้นได้เลย์เอาต์มือถือ (ไม่มีคอลัมน์ป้าย) ซึ่งยังอ่านได้ครบ
5. ตรวจ: `node --test tests/*.cjs` · `python3 src/verify.py --subject <id> --timeout 240` · `python3 tools/std2/tools/siteshot.py --subject <id> --prefix <รหัส>` แล้วดูภาพเอง
