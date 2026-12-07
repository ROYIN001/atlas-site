#!/usr/bin/env python3
"""วัดความยาวข้อความ «เห็นทันที» ต่อส่วนของหัวข้อ STD2 (ไม่นับ details.deep · details.qa · details.sol · ควิซ · MathML · SVG)
ใช้:  python tools/std2/tools/vis.py <ไฟล์ html ที่แปลงแล้ว หรือ src> [ฉบับเดิม data/t/*.json เพื่อคิด %]
(เพิ่มเข้าชุดกลาง 8 ต.ค. 2026 — วิธีวัดเดียวกับที่เซสชัน B ใช้)"""
import sys, re, json, html as H
def drop_details(h, cls):
    # ลบ <details class="...cls..."> … </details> แบบซ้อนได้
    out, i = [], 0
    pat = re.compile(r'<details\b[^>]*class="[^"]*\b' + cls + r'\b[^"]*"[^>]*>')
    while True:
        m = pat.search(h, i)
        if not m: out.append(h[i:]); break
        out.append(h[i:m.start()]); depth = 0; j = m.start()
        for t in re.finditer(r'<details\b|</details>', h[m.start():]):
            depth += 1 if t.group(0).startswith('<details') else -1
            if depth == 0: j = m.start() + t.end(); break
        i = j
    return ''.join(out)
def text(h):
    h = re.sub(r'<script.*?</script>|<math.*?</math>|<svg.*?</svg>', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
h = open(sys.argv[1], encoding='utf8').read()
total = len(text(h))
v = h
for c in ('deep', 'qa', 'sol'): v = drop_details(v, c)
parts = re.split(r'(?=<header class="sec-h")', v)
print(f'ทั้งหมด {total:,} · เห็นทันที {len(text(v)):,} ({len(text(v))/max(1,total):.0%} ของฉบับใหม่)')
for p in parts:
    m = re.search(r'<header class="sec-h"[^>]*id="([^"]+)"', p)
    print(f'  {(m.group(1) if m else "(ก่อนส่วนแรก)"):14s} {len(text(p)):7,}')
if len(sys.argv) > 2:
    old = json.load(open(sys.argv[2], encoding='utf8'))['html']; ot = len(text(old))
    print(f'ฉบับเดิม {ot:,} → เห็นทันที = {len(text(v))/ot:.0%} ของฉบับเดิม (เป้า 35–45 % สำหรับวิชาที่แปลงอย่างเดียว)')
