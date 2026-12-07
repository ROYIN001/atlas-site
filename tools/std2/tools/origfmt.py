#!/usr/bin/env python3
"""จัดไฟล์ฉบับเดิมของหัวข้อให้ผู้ช่วยอ่านได้: html หนึ่งบล็อกต่อบรรทัด + txt มีเลขบรรทัด (บรรทัดละ ≤ ~600 ตัวอักษร)
ใช้:  python tools/std2/tools/origfmt.py <in: data/t/*.json หรือ .html> <out-prefix>   → <out-prefix>.html · <out-prefix>.txt
(เพิ่ม 10 ต.ค. 2026 — ไฟล์ .orig.* เดิมของ ТАУ ภาค 6 เป็นบรรทัดเดียว 60–98 K ตัวอักษร เครื่องมือ Read ตัดบรรทัดที่ 2 000 ตัว
ผู้วางแผนจึงอ่านไม่ถึงเนื้อหาและหมดเทิร์นกับ grep · ข้อความไม่เปลี่ยน แค่เพิ่มขึ้นบรรทัด — coverage.py ใช้ได้เหมือนเดิม)"""
import sys, re, json, html as H

BLOCK = r'(?=<(?:p|div|h[1-6]|li|tr|table|thead|tbody|ul|ol|details|summary|figure|figcaption|section|header|nav|aside|blockquote|pre|dl|dt|dd|script)\b)'

src = sys.argv[1]; out = sys.argv[2]
raw = open(src, encoding='utf8').read()
h = json.loads(raw)['html'] if src.endswith('.json') else raw
h = re.sub(r'\s*\n\s*', ' ', h)                    # ยุบบรรทัดเดิมก่อน แล้วขึ้นบรรทัดใหม่ตามบล็อก
lines = [x.strip() for x in re.split(BLOCK, h) if x.strip()]
open(out + '.html', 'w', encoding='utf8', newline='\n').write('\n'.join(lines) + '\n')

def text(s):
    s = re.sub(r'<script.*?</script>', ' [ข้อมูลควิซ/สคริปต์] ', s, flags=re.S)
    s = re.sub(r'<math.*?</math>', lambda m: ' ' + re.sub(r'<[^>]+>', '', m.group(0)) + ' ', s, flags=re.S)
    m = re.search(r'data-demo="([^"]+)"', s); d = f' [แบบจำลอง {m.group(1)}] ' if m else ''
    f = re.search(r'data-fig="([^"]+)"', s); g = f' [รูป {f.group(1)}] ' if f else ''
    return re.sub(r'\s+', ' ', d + g + H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()

txt, n = [], 0
for ln in lines:
    t = text(ln)
    if not t: continue
    while len(t) > 600:                              # ตัดที่ขอบประโยคใกล้ 500
        k = max(t.rfind('. ', 0, 520), t.rfind('; ', 0, 520), t.rfind(' · ', 0, 520))
        k = k + 1 if k > 200 else 500
        n += 1; txt.append(f'{n:5d}  {t[:k].strip()}'); t = t[k:].strip()
    n += 1; txt.append(f'{n:5d}  {t}')
open(out + '.txt', 'w', encoding='utf8', newline='\n').write('\n'.join(txt) + '\n')
print(f'{out}.html {len(lines)} บรรทัด · {out}.txt {n} บรรทัด · ข้อความ {sum(len(x) for x in txt):,}')
