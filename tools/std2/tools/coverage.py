#!/usr/bin/env python3
"""ตรวจว่าเนื้อหาฉบับใหม่ (.std2) ไม่ทำข้อเท็จจริงของฉบับเดิมหาย
ใช้:  python3 tools/std2/tools/coverage.py <ฉบับเดิม .html|.json> <ฉบับใหม่ .html> [--cut "<ข้อความแบ่ง>" --part a|b]
- ฉบับเดิมเป็น data/t/<วิชา>__<หัวข้อ>.json ได้เลย (อ่านฟิลด์ html)
- --cut/--part: เทียบเฉพาะครึ่งหนึ่งของฉบับเดิม (ส่วน a = ก่อนข้อความแบ่ง · b = ตั้งแต่ข้อความแบ่ง) ใช้เมื่อผู้เขียนแบ่งงานเป็นส่วน
ดึงจากฉบับเดิม: ตัวเลขทศนิยม/ตัวเลข ≥ 3 หลัก · ข้อความใน «…» · เลขสมการ (x.y) · сл. N — แล้วรายงานรายการที่ไม่พบในฉบับใหม่
(ถ้อยคำที่เรียบเรียงใหม่จะถูกรายงานด้วย — ให้คนตัดสินทีละรายการ)
"""
import sys, re, json, html as H

args = sys.argv[1:]
if len(args) < 2:
    print(__doc__); sys.exit(2)
def opt(name):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
cut, part = opt('--cut'), opt('--part')
oldf, newf = args[0], args[1]
old = open(oldf, encoding='utf8').read()
if oldf.endswith('.json'):
    old = json.loads(old)['html']
if cut:
    k = old.index(cut)
    old = old[:k] if part == 'a' else old[k:]
new = open(newf, encoding='utf8').read()


def text(h):
    h = re.sub(r'<svg.*?</svg>', ' ', h, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', h))


ot, nt = text(old), text(new)
nt_math = ''.join(re.findall(r'<m[nio][^>]*>([^<]*)</m[nio]>', new))    # ตัวเลขที่เขียนเป็น MathML ก็นับ
hay = re.sub(r'\s+', ' ', nt + ' ' + nt_math + ' ' + H.unescape(new))
hay_nospace = hay.replace(' ', '').replace(' ', '').replace(' ', '')

items = set()
items |= set(re.findall(r'\d+,\d+', ot))
items |= set(re.findall(r'(?<![\d,])\d{3,}(?![\d,])', ot))
items |= {'«' + q + '»' for q in re.findall(r'«([^»]{3,60})»', ot)}
items |= set(re.findall(r'\(\d\.\d{1,3}\)', ot))
items |= set(re.findall(r'сл\. ?\d+', ot))
missing = []
for it in sorted(items):
    probe = it.strip('«»') if it.startswith('«') else it
    if probe in hay or probe.replace(' ', '') in hay_nospace:
        continue
    missing.append(it)
print(f'{newf}: ตรวจ {len(items)} รายการ · ไม่พบ {len(missing)}')
for m in missing:
    i = ot.find(m.strip('«»'))
    ctx = re.sub(r'\s+', ' ', ot[max(0, i - 60):i + 60]) if i >= 0 else ''
    print(f'  ✗ {m}   …{ctx}…')
