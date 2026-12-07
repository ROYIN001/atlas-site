#!/usr/bin/env python3
"""แปลงไฟล์ต้นฉบับหัวข้อ (สูตรเขียน $…$ / $$…$$) เป็น html ที่มี MathML
ใช้:  python3 tools/std2/tools/build_topic.py <โฟลเดอร์ src> <โฟลเดอร์ out> [<tid> …]
- ระบุ <tid> = สร้างเฉพาะหัวข้อนั้น (เพิ่ม 10 ต.ค. 2026 — งานขนานหลายหัวข้อในโฟลเดอร์เดียว)
- หัวข้อที่แปลงไม่ได้ (เช่นผู้เขียนอีกคนกำลังเขียนไฟล์อยู่) ไม่ทำให้หัวข้ออื่นล้ม: พิมพ์ ✗ <tid> + ไฟล์ + สูตรที่ล้ม แล้วทำหัวข้อถัดไป · exit 1 ถ้ามีหัวข้อล้ม
- <tid>.src.html               → out/<tid>.html
- <tid>.<ส่วน>.src.html (หลายไฟล์) → ต่อกันตามชื่อส่วน (a, b, c …) เป็น out/<tid>.html
                                   และเก็บแต่ละส่วนที่แปลงแล้วไว้ที่ out/_parts/<tid>.<ส่วน>.html (ใช้กับ coverage.py)
หัวข้อที่แบ่งส่วน: ส่วนแรกเปิด <div class="std2"> ส่วนสุดท้ายปิด </div>
"""
import sys, os, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mml import convert

src, out = sys.argv[1], sys.argv[2]
ONLY = set(sys.argv[3:])
os.makedirs(out, exist_ok=True)
groups = {}
for f in sorted(glob.glob(os.path.join(src, '*.src.html'))):
    name = os.path.basename(f)[:-len('.src.html')]
    m = re.fullmatch(r'(.+)\.([a-z])', name)
    tid, part = (m.group(1), m.group(2)) if m else (name, '')
    groups.setdefault(tid, []).append((part, f))
failed = []
for tid, parts in sorted(groups.items()):
    if ONLY and tid not in ONLY:
        continue
    htmls = []
    try:
        for part, f in sorted(parts):
            cur = f
            h = convert(open(f, encoding='utf8').read())
            htmls.append(h)
            if part:
                os.makedirs(os.path.join(out, '_parts'), exist_ok=True)
                open(os.path.join(out, '_parts', f'{tid}.{part}.html'), 'w', encoding='utf8').write(h)
    except Exception as e:
        failed.append(tid)
        txt = open(cur, encoding='utf8').read()
        bad = ''
        for m in re.finditer(r'\$\$(.+?)\$\$|\$(.+?)\$', txt, re.S):
            try:
                from mml import tex
                tex(m.group(1) or m.group(2), bool(m.group(1)))
            except Exception:
                bad = f' · บรรทัด {txt[:m.start()].count(chr(10)) + 1}: ${(m.group(1) or m.group(2))[:80]}$'
                break
        print(f'✗ {tid}: แปลงไม่ได้ ({type(e).__name__}: {e}) · ไฟล์ {os.path.basename(cur)}{bad}')
        continue
    whole = '\n'.join(h.strip() for h in htmls) + '\n'
    open(os.path.join(out, tid + '.html'), 'w', encoding='utf8').write(whole)
    print(f'{tid}: {len(parts)} ส่วน → {os.path.join(out, tid + ".html")} ({len(whole):,} ตัวอักษร)')
sys.exit(1 if failed else 0)
