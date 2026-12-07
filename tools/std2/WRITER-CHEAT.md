# คู่มือย่อผู้เขียน STD2 (ใช้แทน COMPONENTS.md · 15 ต.ค. 2026)

อ่านไฟล์นี้ไฟล์เดียวพอสำหรับ markup ทุกชิ้น · ฉบับเต็มพร้อม MathML และภาคผนวกเดโม = `tools/std2/COMPONENTS.md` (เปิดเฉพาะเมื่อไฟล์นี้ไม่ตอบ) · สูตรทุกตัวเขียน `$…$` / `$$…$$` — เครื่องมือแปลงเป็น MathML เอง ห้ามเขียน MathML มือ

## 1. กติกาที่ตรวจด้วยเครื่อง (ตก = ต้องแก้)
1. ทั้งหัวข้อครอบ `<div class="std2">` … `</div>` · หัวข้อที่แบ่งไฟล์ a/b: ไฟล์ a เปิด ไม่ปิด · ไฟล์ b ไม่เปิด ปิดท้าย
2. **id ทุกตัวขึ้นต้นด้วย prefix ของหัวข้อ** (เช่น `k7-`) และไม่ซ้ำ · ใช้ id ตามแผนตรงตัว
3. ห้าม backtick ห้าม `${` (รวมใน JSON) · ห้าม `href="#<id>"` — ในหัวข้อเดียวกันใช้ `<button type="button" data-jump2="<id>">` · ข้ามหัวข้อ/วิชา `<a href="#/<วิชา>/<หัวข้อ>[/<id>]">` (ปลายทางต้องมีจริง)
4. หัวเรื่อง: ส่วน `h3.sec-t` · หัวข้อย่อย `h4.sub-t` · ในเนื้อ/เจาะลึก `h5`
5. คลาสห้ามใช้: `.num .pill .stat .def .opt .opts .lede .eyebrow .m .mono .hidden .ring .track .callout .sechead` · ใน `.card` ห้าม `.ru .th .note .f` · ห้ามประดิษฐ์คลาสเอง
6. ห้ามอักษรไทยติดซีริลลิกในคำเดียว (`[ก-๙][А-яЁё]|[А-яЁё][ก-๙]` = 0) — เช่น «สл.» «сูตร» «เปลืองрабочее»
7. รูป `figure.ifig` ห้ามอยู่ใน `details.deep`/`details.sol`/`details.qa` (verify ได้ `nosrc`)
8. สูตร: `a_b a^b a_{..}^{..} \frac{a}{b} \sqrt{a} \vec{r} \til{F} \dot{φ} \ddot{φ} \hat{P} \bar{x} \mat{a & b \\ c & d} \pmat \vmat \op{det} \sin \cos \tg \arcsin \ln \lg \exp \max \det \t{ข้อความ} \, \; \quad \cdot \times \ne \approx \le \ge \to \pm \infty \equiv \propto \Rightarrow \prod \in \{ \}` + อักษรกรีก/Unicode ตรง ๆ · **ไม่รองรับ `\left` `\right` `\dfrac`** · ทศนิยมจุลภาค `0,507` · `$` จริงเขียน `&#36;` · ตัวห้อยของตัวมีขีด `\vec{r}_0` (ไม่ใช่ `\vec{r_0}`)
9. **ใน JSON ของควิซ แบ็กสแลชต้องคู่**: `$u^{\\t{*}}$` `$\\dot{φ}$` (แบ็กสแลชเดี่ยว `\t` = TAB · `\d` = JSON พัง แล้วหัวข้อไม่ถูกสร้าง) · เครื่องหมายคำพูดใน html ของ JSON ใช้ `\"`

## 2. กติกาเนื้อหา (ผู้ตรวจจับบ่อยที่สุด)
- ประโยคไทยล้วน ศัพท์รัสเซียใส่วงเล็บ `คำไทย (русский термин)` · ห้ามสลับภาษากลางประโยค · ห้ามทับศัพท์เมื่อมีคำไทย · ศัพท์ตามตารางคำตัดสินท้าย `.claude/skills/russian-thai-translate/references/glossary.md` และหมายเหตุในคำสั่งของวิชา
- สิ่งที่คิด/คำนวณ/เลือกค่าเอง ต้องมีป้ายที่ผู้อ่านเห็น `<span class="ed">ผู้เรียบเรียงคำนวณ</span>` (หรือ «ผู้เรียบเรียง» «ผู้เรียบเรียงเติม» «ผู้เรียบเรียงเลือกค่า») หรืออยู่ในกล่อง `.add`
- **ห้ามข้อความถึงคนทำงาน**: «ยังไม่ยืนยันกับอาจารย์» «หัวข้อเดิมของเว็บ» «ฉบับเดิม» «ผู้ตรวจ» «ตามคำสั่ง» «บอกผม» «เจ้าของงาน» ชื่อไฟล์/โฟลเดอร์ หรือคำ docx/pdf/pptx/ไฟล์ → เรียก «ข้อความบรรยาย» «สไลด์» «คำตอบควบคุม» «ตำรา»
- เอกสารภาควิชาผิด → กล่อง `.srcnote` ในเจาะลึก มีทั้ง `<del>ค่าตามเอกสาร</del>` + `<ins>ค่าที่ถูก</ins>` + เหตุผล/การคำนวณ · ห้ามแก้เงียบ · ไม่แน่ใจว่าผิด → ไม่ใส่กล่อง เขียนตามต้นทาง แล้วรายงานกลับ
- ห้ามเดา: ตัวเลข/ชื่อ/ปีที่ไม่มีในบันทึกต้นทาง ห้ามใส่ · คำถามสอบ/สไลด์/หน้า อ้างตามบันทึกเท่านั้น
- สัญกรณ์ ВКА: ลาปลาส **p** · Pitch / Yaw / Roll · `a₀` = สัมประสิทธิ์ของกำลังสูงสุด
- ย่อหน้าละ 2–4 ประโยค (≤ ~350 ตัวอักษร) · ตัวหนาเฉพาะศัพท์ที่ต้องจำ ≤ 3 จุดต่อย่อหน้า · ภาพเปรียบได้ ไม่ซ้ำความ
- **งบ «เห็นทันที»** (ทุกอย่างนอก `details.deep/sol/qa` ควิซ สูตร) ต่อส่วนตามแผน = เพดาน — เกินให้ย้ายเข้าเจาะลึก ไม่ลบ

## 3. ลำดับของหนึ่งส่วน (учебный вопрос)
`header.sec-h` → `.k-sum` → `nav.tmap` (ถ้าหัวข้อย่อย ≥ 4) → `section.sub` × N → `.k-trap` (กล่องเดียว) → `section.sub.prac` · ท้ายหัวข้อ: (ฝึกสอบรวม/สรุปก่อนสอบตามแผน) → `p.src`

```html
<header class="sec-h" id="k7-q2">
  <div class="sec-kick">คำถามการเรียนข้อ 2 (учебный вопрос 2) · сл. 12–23</div>
  <h3 class="sec-t"><span class="sec-no">2.</span> <span lang="ru">Метод сравнения</span></h3>
  <p class="sec-th">ชื่อไทย — ใจความทั้งส่วนในหนึ่งบรรทัด</p>
  <div class="chips"><span class="chip">คำถามสอบข้อ 18, 19</span><span class="chip">แอนิเมชัน 6 ขั้น</span><span class="chip">ควิซ 4 ข้อ</span></div>
</header>
<div class="blk k-sum" id="k7-sum2">
  <div class="blk-l">สรุปใน 1 นาที</div>
  <ol class="sum-list"><li><b>คำสำคัญ</b> ประโยคเดียว $Δ\vec{r} = A^{-1} Δ\vec{F}$</li><li>…</li></ol>
  <div class="chain" aria-label="สายสูตรหลัก"><span class="ch-i">$…$</span><span class="ch-a" aria-hidden="true">→</span><span class="ch-i">$…$</span></div>
</div>
<nav class="tmap" aria-label="แผนที่ย่อของส่วนที่ 2">
  <div class="tmap-h">แผนที่ย่อ · ส่วนที่ 2</div>
  <ol>
    <li><button type="button" data-jump2="k7-s1"><span class="tm-n">2.1</span><span class="tm-t">ชื่อสั้น ≤ 20 ตัว</span></button></li>
    <li class="is-trap"><button type="button" data-jump2="k7-traps2"><span class="tm-n">!</span><span class="tm-t">กับดักข้อสอบ</span></button></li>
    <li class="is-prac"><button type="button" data-jump2="k7-prac2"><span class="tm-n">✓</span><span class="tm-t">ฝึกสอบ</span></button></li>
  </ol>
</nav>
```
- k-sum 3–5 ข้อ ขึ้นต้นตัวหนา · `.chain` ไม่บังคับ · ไม่ต้องพิมพ์ป้าย KEY/EXP/DEEP/SUM — CSS ใส่เอง

## 4. การ์ดหัวข้อย่อย
```html
<section class="sub" id="k7-s1">
  <header class="sub-h"><span class="sub-no">2.1</span><div class="sub-tt"><h4 class="sub-t">ชื่อไทย</h4><p class="sub-ru"><span lang="ru">Русское название</span> · сл. 13</p></div></header>
  <p class="lead">ใจความ 1–2 ประโยค — อ่านแค่นี้ต้องได้เรื่อง</p>
  <div class="blk k-exp">
    <p>คำอธิบายหลัก · ชิ้นส่วน §5 ทั้งหมดวางในนี้</p>
  </div>
  <details class="deep">
    <summary><span class="deep-l">เจาะลึก</span><span class="deep-t">ข้อความเต็มของบรรยาย · การพิสูจน์ · หมายเหตุต้นฉบับ</span></summary>
    <div class="deep-b"><p>…</p></div>
  </details>
</section>
```
- ลูกตรงของ `.sub` มีได้แค่ `header.sub-h` · `p.lead` 1 · `div.blk.k-exp` 1 · `details.deep` 0–2 · `.sub-no` ≤ 4 ตัว · `deep-t` = รายการสิ่งที่อยู่ข้างใน คั่น « · »
- ของในเจาะลึก: ข้อความยกยาว · การพิสูจน์ · srcnote · ความรู้เสริม · ตัวอย่างตัวเลขละเอียด

## 5. ชิ้นส่วนในเนื้อ (ใน `.k-exp` หรือ `.deep-b`)
```html
<ol class="tight"><li>…</li></ol>   <p class="muted">หมายเหตุเล็ก</p>
<div class="ru-box"><div class="ru-l">นิยามที่ต้องท่อง · сл. 31</div><p lang="ru">«Определение …»</p><p class="ru-th">คำแปลไทย</p></div>
<div class="eq"><div class="eq-m">$$Δ\vec{r} = A^{-1} · Δ\vec{F}$$</div><span class="eq-n">(2.11)</span></div>
<dl class="eq-vars"><dt>$Δ\vec{r}$</dt><dd>ค่าแก้พิกัด (поправки), км</dd></dl>   <p class="eq-note">คำอธิบายบรรทัดเดียว</p>
<div class="eq"><div class="eq-m eq-wrap">$$ส่วนแรกของสูตรยาว,$$ $$ส่วนที่สอง$$</div></div>
<h5>ที่มาทีละขั้น <span class="ed">ผู้เรียบเรียงเติม</span></h5>
<ol class="steps"><li><b>ชื่อขั้น</b> … $…$</li></ol>
<div class="trap"><div class="trap-l">กับดักข้อสอบ</div><p>…</p></div>
<div class="srcnote"><div class="srcnote-l">หมายเหตุต้นฉบับ · сл. 29</div><p>สไลด์พิมพ์ <del>59°30′</del> ค่าที่ถูกคือ <ins>59,4898°</ins> เพราะ …</p></div>
<div class="add"><div class="add-l">ผู้เรียบเรียงเสริม · หัวเรื่อง</div><p>…</p></div>
<div class="tip"><div class="tip-l">สูตรช่วยจำ <span class="ed">ผู้เรียบเรียง</span></div><p>…</p></div>
<figure class="ifig" data-fig="suka-l07-f01"><div class="fw"><img alt="บรรยายภาพเป็นไทย"></div><figcaption><b>Л7 сл. 19</b>Название рисунка по-русски<span>ดูรูปอย่างไร 1–2 บรรทัด</span></figcaption></figure>
<div class="tw"><table><thead><tr><th>…</th></tr></thead><tbody><tr><td class="eq-cell">β₀ = 59,49°</td><td class="ru-cell">…</td></tr></tbody></table></div>
<div class="cols2"><div class="card"><h5>…</h5><ul><li>…</li></ul></div><div class="card"><h5>…</h5><ul><li>…</li></ul></div></div>
<ol class="algo"><li><span class="al-n">1</span><div><span class="al-tag pre">ก่อนวัด</span>…</div></li></ol>
<ol class="feat"><li class="pro"><span class="ft-n">1</span><span class="ft-tag">ข้อดี</span><p><b>…</b> …</p></li><li class="con"><span class="ft-n">2</span><span class="ft-tag">ข้อเสีย</span><p>…</p></li></ol>
<div class="prob"><div class="ph"><span class="pn">โจทย์สอบข้อ 7</span><span class="pt" lang="ru">Текст задачи…</span></div><div class="pbody">
  <div class="given"><span class="given-l">ข้อมูล</span>…</div>
  <details class="sol"><summary>ดูเฉลยทีละขั้น</summary><ol class="steps"><li>…</li></ol>
    <div class="ansline"><span class="ans-k">คำตอบ</span><span class="ans-v">r̄₁ = (3336,44; 5775,85) км</span></div></details></div></div>
<p>ลองกด … แล้วสังเกต … <span class="ed">ผู้เรียบเรียงเลือกค่า</span></p>
<div data-demo="suka7-trans"></div>
```
- `figure.ifig > div.fw > img` ครบสามชั้น ไม่ใส่ `src` · รูปเล็กหลายรูป ครอบ `<div class="ifigs">` · ใช้ key รูปตามรายการในแผนเท่านั้น
- ตาราง ≥ 4 คอลัมน์ `<div class="tw wide">` · `.ans-v` เป็น Unicode (ไม่ใช่ `$…$`)
- `al-tag` มี `pre` `meas` `post` · `data-demo` ใช้ key ตามแผน (ใหม่หรือเดิม) พร้อมย่อหน้านำ «ลองทำอะไร สังเกตอะไร»

## 6. กับดักรวม + ฝึกสอบ
```html
<div class="blk k-trap" id="k7-traps2">
  <div class="blk-l">กับดักข้อสอบ · รวมทั้งส่วน</div>
  <ul class="traps"><li><span class="tg">2.4</span><p>…</p></li></ul>
</div>
<section class="sub prac" id="k7-prac2">
  <header class="sub-h"><span class="sub-no" aria-hidden="true"></span><div class="sub-tt"><h4 class="sub-t">ฝึกสอบ</h4><p class="sub-ru">ควิซ 4 ข้อ · ซ้อมตอบปากเปล่า</p></div></header>
  <div class="blk k-prac">
    <div class="blk-l">ก · ควิซ 4 ข้อ</div>
    <div data-demo="quiz2"><script type="application/json">
[{"type":"mc","q":"คำถาม $\\dot{φ}$","options":[{"t":"ตัวเลือก","why":"ทำไมผิด"},{"t":"ตัวเลือกที่ถูก"},{"t":"…","why":"…"}],"answer":1,"explain":"เหตุผล + ที่มา (сл. 14)"},
 {"type":"num","q":"คำนวณ … เป็น с ทศนิยมหนึ่งตำแหน่ง","answer":37.44,"tol":0.15,"unit":"с","placeholder":"เช่น 12,3","explain":"… <span class=\"ed\">ผู้เรียบเรียงคำนวณ</span>","hints":[{"v":-2713.69,"tol":2,"msg":"ลืมแปลงเป็นเรเดียน"}],"wrong":"ลองแทนค่าทีละพจน์"}]
</script></div>
  </div>
  <div class="blk k-prac oral">
    <div class="blk-l">ข · ซ้อมสอบปากเปล่า · คำถามสอบข้อ 20</div>
    <p class="oral-how">พูดคำตอบออกเสียงเป็นภาษารัสเซียสามถึงห้านาที แล้วแตะที่คำถามเพื่อเปิดคำตอบตัวอย่างมาเทียบ คำที่ไฮไลต์คือคำที่ผู้สอบรอฟัง</p>
    <details class="qa" id="k7-oral20">
      <summary><span class="qa-n">№ 20</span><span class="qa-q" lang="ru">Вопрос по перечню</span></summary>
      <div class="ans">
        <div class="ans-ru" lang="ru"><div class="ans-l" lang="th">คำตอบตัวอย่าง · เรียบเรียงจากสไลด์และข้อความบรรยาย</div><p>… <mark>ключевое слово</mark> …</p></div>
        <div class="ans-th"><div class="ans-l">คำอธิบายไทย</div><p><b>ต้องพูด:</b> …</p><p><b>ต้องวาด:</b> …</p></div>
      </div>
    </details>
  </div>
</section>
<p class="src">แหล่งอ้างอิง: <b>Лекция 7 (16 слайдов + текст лекции)</b> · คำถามสอบข้อ 18–21 · ตำรา … · คำอธิบายและแบบจำลองโดยผู้เรียบเรียง</p>
```
- ชนิดข้อเพิ่มเติม (ใส่ในอาร์เรย์เดียวกัน · 3–8 รายการ/คู่ · นับคะแนนครั้งแรกที่ตรวจเหมือน mc/num):
  `{"type":"order","q":"เรียงขั้นตอน …","items":["ขั้นแรก","ขั้นสอง","ขั้นสาม"],"explain":"…","wrong":"ย้ำเกณฑ์เรียง"}` — `items` เขียนตามลำดับ**ที่ถูก** เว็บสลับให้เอง
  `{"type":"match","q":"จับคู่ศัพท์กับความหมาย","pairs":[["ศัพท์ (термин)","ความหมายข้อความล้วน"],["ศัพท์ที่สอง (термин 2)","ความหมายที่สอง"],["ศัพท์ที่สาม (термин 3)","ความหมายที่สาม"]],"explain":"…"}` — `pairs` เขียนคู่ที่ถูก เว็บสลับด้านขวาเอง
  ใช้ order กับขั้นตอน/ลำดับเหตุการณ์ · ใช้ match กับศัพท์↔ความหมายและการจำแนก · **ด้านขวาของ match เป็นข้อความล้วน ไม่มีสูตร ไม่มีแท็ก** และห้ามซ้ำกัน (check.py ตรวจ) · `rebalance.py` ไม่แตะสองชนิดนี้
- ควิซ 3–5 ข้อต่อส่วน: ปรนัย + ตัวเลขอย่างน้อย 1 (มี `hints` ความผิดที่พบบ่อย) · **กระจายตำแหน่งคำตอบถูก** (ตัวเลือกไม่ถูกสุ่ม — ห้ามวางคำตอบถูกตำแหน่งเดียวเกินครึ่ง) · `answer` เริ่ม 0 · ตัวเลขใน JSON ใช้จุด (`37.44`) ส่วนในข้อความใช้จุลภาค
- **ปากเปล่าทุกข้อใส่ id เอง** `<prefix>oral<N>` (หรือ `<prefix>kv<N>` ตามแผน) — ไม่ใส่ = id คำนวณจากข้อความ แก้ข้อความแล้วผลซ้อมของผู้อ่านหาย · id เดิมที่แผนให้คงไว้ ต้องคงตรงตัว
- summary ของปากเปล่า = คำถามรัสเซียตามรายการคำถามสอบ · `<mark>` 5–12 จุด · คำอธิบายไทยบอก «ต้องพูด/วาดอะไร» ไม่แปลทั้งคำตอบ · ไม่มีคำถามสอบ → ใช้คำถามควบคุมท้ายบรรยาย (บอกบนหน้า)

## 7. ก่อนรายงานกลับ (ตรวจเอง)
- แท็กสมดุล (โดยเฉพาะ `</section>` `</details>` `</div>`) · id ขึ้นต้น prefix ครบ · ไม่มี backtick
- ทุกตัวเลขที่คำนวณเองมีป้าย `.ed` · ทุกกล่อง srcnote มี del + ins + เหตุผล
- สแกนคำต้องห้าม: «ยังไม่ยืนยัน» «เดิมของเว็บ» «ผู้ตรวจ» «docx» «pdf» «ไฟล์» และไทยติดซีริลลิก
- รายงานกลับสั้น ๆ: ไฟล์ · จำนวนตัวอักษร · การ์ดที่ครบ/ขาด · ควิซ/ปากเปล่า · ศัพท์ที่ไม่แน่ใจ · จุดที่สงสัยว่าเอกสารผิด

## 8. ภาษาสี (ผู้เขียนเลือก class ให้ตรงบทบาท — ตารางเต็ม `claude/มาตรฐาน-วิชาใหม่.md` §3)
- ถ้อยคำรัสเซียของภาควิชา (นิยาม คำตอบ) = `.ru-box` `.ans-ru` (น้ำเงิน) · ป้ายชั้นอธิบาย `.k-exp` เป็นสีกลาง **ไม่ใช่น้ำเงิน** · เจาะลึก `details.deep` ม่วง · ฝึกตัวเอง (ควิซ ปากเปล่า โจทย์ เฉลย) อำพัน · กับดัก `.k-trap` แดง
- ทุกอย่างที่ผู้เรียบเรียงเพิ่มเอง (`.add` `.tip` `.ed` `.srcnote`) = เทาเส้นประ — ห้ามใช้ `.add` กับเนื้อหาของภาควิชา · ป้ายบนกล่อง `.add` ของวิชาที่ไม่ใช่ประวัติศาสตร์คงเป็น «ผู้เรียบเรียงเสริม · …» (กติกาเจ้าของงาน: เนื้อหาที่ผู้เรียบเรียงเพิ่มต้องมีป้าย «ผู้เรียบเรียง» ที่ผู้อ่านเห็น) — «ความรู้เสริม» เป็นแค่ชื่อสวอตช์ในคำอธิบายแถบตัวกรองการอ่าน · ประวัติศาสตร์ (vhist, hist) ใช้ «เกร็ด» และไม่ใส่ป้าย «ผู้เรียบเรียง» ในหน้าที่ตรวจข้อเท็จจริงแล้ว (เจ้าของงานตัดสิน 4 พ.ย.)
- **ข้อผิดของต้นทางที่กระทบคำตอบสอบ ต้องมีหนึ่งบรรทัดใน `.k-trap` ด้วย** (ไม่ใช่แค่ `.srcnote` ในเจาะลึก) — แถบ «เฉพาะแนวสอบ» ซ่อนเจาะลึกกับกล่องเทา · «เฉพาะจุดเสี่ยง» เหลือหัวส่วนกับกับดัก
- ห้ามใช้ `--s2-exp` เป็นสีกล่อง (เป็นสีของกราฟในแบบจำลอง) · สีเฉพาะวิชา `--s2-subj` ใช้กับส่วนที่มีแค่วิชานั้น · ตรวจด้วย `tests/colors.test.cjs`
