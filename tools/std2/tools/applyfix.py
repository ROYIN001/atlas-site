#!/usr/bin/env python3
"""ใช้รายการแก้ OLD/NEW จากรายงานผู้ตรวจ (รูปแบบ REVIEW.md) กับไฟล์ต้นฉบับ — แต่ละ OLD ต้องพบครั้งเดียวพอดี
ใช้:  python tools/std2/tools/applyfix.py <รายงาน.md> --dir <โฟลเดอร์งานวิชา> --file <ไฟล์ปริยาย เช่น src/tau-3.a.src.html>
                [--skip R3,L7] [--only R1,R2] [--dry]
- หัวข้อรายการ «### R<n> · <severity> · <ไฟล์> · …» — ถ้ามีชื่อไฟล์ (.src.html / .js) ในหัว ใช้ไฟล์นั้น (ค้นใน <dir>/src และ <dir>/demos) ไม่งั้นใช้ --file
- อ่านบรรทัด «- OLD: `…`» และ «- NEW: `…`» (หรือ «- OLD (หมายเหตุ): `…` (บรรทัด N)») · หรือคู่ในบรรทัดเดียว «- OLD: `a` → NEW: `b`» / «- `a` → `b`» (ใช้ทุกคู่ · id ย่อย R3.1 R3.2) ที่ตามหัวรายการนั้น (คู่แรก · ถ้ารายการมีหลายคู่ให้แยกเป็นรายการใหม่ในรายงาน)
- พิมพ์ผลทุกข้อ: ใช้แล้ว / ข้าม / OLD ไม่พบ / OLD พบหลายครั้ง (สองแบบหลังไม่แก้ — ผู้ควบคุมแก้มือ)
(เพิ่มเข้าชุดกลาง 8 ต.ค. 2026)
"""
import sys, os, re

args = sys.argv[1:]
def opt(name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
DIR = opt('--dir'); DEF = opt('--file'); SKIP = set(filter(None, (opt('--skip', '') or '').split(',')))
ONLY = set(filter(None, (opt('--only', '') or '').split(','))); DRY = '--dry' in args
args = [a for a in args if a != '--dry']
rep = open(args[0], encoding='utf8').read()

items = []
for m in re.finditer(r'^###\s+([A-Za-zА-я]+\d+[a-z]?)\b(.*)$', rep, re.M):
    rid, head = m.group(1), m.group(2)
    body = rep[m.end(): rep.find('\n### ', m.end()) if rep.find('\n### ', m.end()) >= 0 else len(rep)]
    f = re.search(r'([\w.\-]+\.(?:src\.html|js))', head)
    fname = f.group(1) if f else None
    # หลายคู่ในบรรทัดเดียว: «- OLD: `a` → NEW: `b` (หมายเหตุ)» หรือ «  - `a` (บรรทัด 24) → `b`» — ใช้ทุกคู่
    pairs = re.findall(r'^\s*-\s*(?:OLD[^:`\n]*:\s*)?`([^`\n]*)`[^`\n]*?→\s*(?:NEW[^:`\n]*:\s*)?`([^`\n]*)`', body, re.M)
    if pairs:
        for k, (o, n) in enumerate(pairs):
            items.append((rid if len(pairs) == 1 else f'{rid}.{k + 1}', head.strip(), fname, o, n))
        continue
    # คู่แยกบรรทัด: ใช้ข้อความใน backtick คู่แรกของบรรทัดเท่านั้น (ข้อความต่อท้ายของผู้ตรวจไม่หลุดเข้าไฟล์) · OLD/NEW ห้ามมี backtick
    olds = list(re.finditer(r'^\s*-\s*OLD(?:\s*\([^)\n]*\))?:\s*`([^`\n]*)`(.*)$', body, re.M))
    news = list(re.finditer(r'^\s*-\s*NEW(?:\s*\([^)\n]*\))?:\s*`([^`\n]*)`(.*)$', body, re.M))
    if len(olds) == len(news) > 1:                       # «OLD (1) / NEW (1) / OLD (2) / NEW (2)» — ใช้ทุกคู่ตามลำดับ
        for k, (o, n) in enumerate(zip(olds, news)):
            items.append((f'{rid}.{k + 1}', head.strip(), fname, o.group(1), n.group(1)))
        continue
    o = olds[0] if olds else None
    n = news[0] if news else None
    tail = ' '.join(m.group(2) for m in (o, n) if m and '`' in m.group(2))
    items.append((rid, head.strip() + (' ⚠ บรรทัดมีคู่ backtick ต่อท้าย — ใช้คู่แรกเท่านั้น ส่วนที่เหลือแก้มือ' if tail else ''), fname,
                  o.group(1) if o else None, n.group(1) if n else None))

cache = {}
def path_of(name):
    if not name: return os.path.join(DIR, DEF)
    for sub in ('src', 'demos', ''):
        p = os.path.join(DIR, sub, os.path.basename(name))
        if os.path.exists(p): return p
    return os.path.join(DIR, DEF)

stats = {'ใช้แล้ว': 0, 'ข้าม': 0, 'ไม่พบ': 0, 'หลายครั้ง': 0, 'ไม่มี OLD/NEW': 0}
for rid, head, fname, old, new in items:
    base = rid.split('.')[0]
    if (ONLY and rid not in ONLY and base not in ONLY) or rid in SKIP or base in SKIP:
        stats['ข้าม'] += 1; print(f'  ข้าม {rid}'); continue
    if old is None or new is None:
        stats['ไม่มี OLD/NEW'] += 1; print(f'  ? {rid} ไม่มีคู่ OLD/NEW · {head[:70]}'); continue
    p = path_of(fname)
    s = cache.setdefault(p, open(p, encoding='utf8').read())
    c = s.count(old)
    if c == 1:
        cache[p] = s.replace(old, new); stats['ใช้แล้ว'] += 1; print(f'  ✓ {rid} → {os.path.basename(p)}' + ('  ⚠ ต่อท้ายมีคู่อื่น — แก้มือ' if '⚠' in head else ''))
    elif c == 0:
        stats['ไม่พบ'] += 1; print(f'  ✗ {rid} OLD ไม่พบใน {os.path.basename(p)} · {old[:80]}')
    else:
        stats['หลายครั้ง'] += 1; print(f'  ✗ {rid} OLD พบ {c} ครั้ง · {old[:80]}')
if not DRY:
    for p, s in cache.items():
        open(p, 'w', encoding='utf8', newline='\n').write(s)
print(' · '.join(f'{k} {v}' for k, v in stats.items()), '(dry)' if DRY else '')
