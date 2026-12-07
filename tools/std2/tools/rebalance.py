#!/usr/bin/env python3
"""จัดตำแหน่งคำตอบถูกของควิซ mc (quiz2) ในไฟล์ต้นฉบับหัวข้อให้กระจาย — quiz.js วาดตัวเลือกตามลำดับใน JSON ไม่สุ่ม
ใช้:  python tools/std2/tools/rebalance.py <ไฟล์.src.html> [<ไฟล์ส่วน b> …] [--dry] [--force]
- นับข้อ mc ทุกไฟล์ที่ให้รวมกันเป็นหนึ่งหัวข้อ (ส่วน a + b) ตามลำดับที่พบ
- ทำเมื่อกระจุก (≥ 4 ข้อ และตำแหน่งเดียวเกินครึ่ง) หรือสั่ง --force · ไม่งั้นพิมพ์การกระจายแล้วจบ
- ย้ายตัวเลือกที่ถูกไปตำแหน่งตามรูปแบบคงที่ (ย้ายตัวถูกออกแล้วแทรกที่ตำแหน่งใหม่ ตัวอื่นเรียงเดิม · `why` ติดไปกับตัวเลือก) แล้วแก้ `answer`
- เขียน JSON ใหม่ด้วย indent=1 (ensure_ascii=False) ในแท็ก script เดิม · คำอธิบาย/คำใบ้ที่อ้าง «ตัวเลือกแรก/ข้อ ก» ถูกพิมพ์เตือนให้แก้มือ
- รันหลังใช้รายการแก้ของผู้ตรวจแล้ว (OLD ของผู้ตรวจอ้างข้อความตามรูปเดิม) · ทำซ้ำได้ผลเดิม (ไม่กระจุกแล้วจะไม่ทำ)
(เพิ่มเข้าชุดกลาง 8 ต.ค. 2026 — ผู้ตรวจเทคนิค suka-l6 พบคำตอบถูกอยู่ตัวแรกทุกข้อ)
"""
import sys, re, json

args = sys.argv[1:]
DRY = '--dry' in args; FORCE = '--force' in args
files = [a for a in args if not a.startswith('--')]
if not files:
    print(__doc__); sys.exit(2)
PATTERN = [2, 1, 3, 0, 1, 3, 2, 0, 3, 1, 0, 2]
RX = re.compile(r'(<script type="application/json"[^>]*>)(.*?)(</script>)', re.S)
REF = re.compile(r'ตัวเลือกแรก|ตัวเลือกที่\s*[1-4๑-๔]|ข้อแรก|ข้อ\s*[กขคง]\b|ตัวเลือก\s*[กขคง]\b')

texts = {f: open(f, encoding='utf8').read() for f in files}
items = []                                    # (ไฟล์, ลำดับบล็อก, ลำดับข้อ)
blocks = {}
for f, s in texts.items():
    for bi, m in enumerate(RX.finditer(s)):
        try:
            q = json.loads(m.group(2))
        except Exception as e:
            print(f'  ✗ {f} บล็อก {bi + 1}: JSON อ่านไม่ได้ ({e}) — ข้าม'); continue
        if not isinstance(q, list): continue
        blocks[(f, bi)] = q
        for qi, x in enumerate(q):
            if isinstance(x, dict) and x.get('type') == 'mc' and isinstance(x.get('answer'), int) and isinstance(x.get('options'), list):
                items.append((f, bi, qi))

pos = [blocks[(f, bi)][qi]['answer'] for f, bi, qi in items]
dist = lambda p: dict(sorted((i, p.count(i)) for i in set(p)))
print(f'mc {len(pos)} ข้อ · ตำแหน่งคำตอบตอนนี้ {dist(pos)}')
if not pos: sys.exit(0)
if not FORCE and not (len(pos) >= 4 and max(pos.count(i) for i in set(pos)) > len(pos) / 2):
    print('ไม่กระจุก — ไม่แก้ (ใช้ --force ถ้าต้องการจัดใหม่)'); sys.exit(0)

new = []
for k, (f, bi, qi) in enumerate(items):
    x = blocks[(f, bi)][qi]
    n = len(x['options']); t = PATTERN[k % len(PATTERN)] % n
    o = x['options'].pop(x['answer']); x['options'].insert(t, o); x['answer'] = t
    new.append(t)
    for key in ('explain', 'hints', 'q'):
        v = x.get(key)
        for s in (v if isinstance(v, list) else [v]):
            if isinstance(s, str) and REF.search(s):
                print(f'  ⚠ {f} บล็อก {bi + 1} ข้อ {qi + 1}: «{key}» อ้างตำแหน่งตัวเลือก — ตรวจแก้มือ: {s[:80]}')
print(f'ตำแหน่งคำตอบใหม่ {dist(new)}')

for f, s in texts.items():
    out, i = [], 0
    for bi, m in enumerate(RX.finditer(s)):
        out.append(s[i:m.start()])
        if (f, bi) in blocks:
            body = m.group(2)
            lead = body[:len(body) - len(body.lstrip())]; tail = body[len(body.rstrip()):]
            js = json.dumps(blocks[(f, bi)], ensure_ascii=False, indent=1)
            assert json.loads(js) == blocks[(f, bi)]
            out.append(m.group(1) + lead + js + tail + m.group(3))
        else:
            out.append(m.group(0))
        i = m.end()
    out.append(s[i:])
    s2 = ''.join(out)
    if DRY:
        print(f'  (dry) {f}: {"เปลี่ยน" if s2 != s else "ไม่เปลี่ยน"}')
    else:
        open(f, 'w', encoding='utf8', newline='\n').write(s2); print(f'  เขียน {f}')
