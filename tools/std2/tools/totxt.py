#!/usr/bin/env python3
"""ถอดแท็กต้นฉบับหัวข้อ STD2 (src/<tid>[.a|.b…].src.html — สูตรยังเป็น $…$) เป็นข้อความมีเลขบรรทัดสำหรับผู้ตรวจ
ใช้:  python tools/std2/tools/totxt.py <โฟลเดอร์ src> <tid> <ไฟล์ .txt ปลายทาง>
- ควิซถอดเป็นข้อ: [QUIZ n mc] คำถาม :: ✓ตัวเลือกที่ตั้งเป็นคำตอบ | … :: EXPLAIN …  /  [QUIZ n num] … :: ✓ค่า tol … :: HINTS …
- ป้ายโครง: === SECTION · --- SUB · [LEAD] [SUM] [TRAPS] [DEEP] [SRCNOTE] [ADD] [TIP] [QA] [RU] [FIG] [DEMO] · [DEL:…] [INS:…]
- ก่อนเนื้อหาของแต่ละไฟล์ส่วนมีบรรทัด «##### FILE <ชื่อไฟล์>» — ผู้ตรวจเขียน OLD/NEW อ้างไฟล์ src นั้น
(ยกจาก _work/vhpilot/tools/totxt.py · เพิ่มเข้าชุดกลาง 8 ต.ค. 2026)
"""
import sys, re, json, glob, os, html as H

src, tid, outp = sys.argv[1], sys.argv[2], sys.argv[3]
files = sorted(glob.glob(os.path.join(src, tid + '.src.html'))) + sorted(glob.glob(os.path.join(src, tid + '.?.src.html')))


def strip(x):
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', str(x)))).strip()


def quiz(m):
    raw = m.group(1).replace('<\\/', '</')
    try:
        qs = json.loads(raw)
        if isinstance(qs, dict): qs = qs.get('qs', [])
    except Exception as e:
        return '\n[QUIZ JSON ERROR ' + str(e)[:80] + ']\n'
    out = []
    for i, q in enumerate(qs, 1):
        if q.get('type') == 'mc':
            opts = ' | '.join(('✓' if k == q.get('answer') else '') + strip(o['t'] if isinstance(o, dict) else o)
                              + (' (why: ' + strip(o['why']) + ')' if isinstance(o, dict) and o.get('why') else '')
                              for k, o in enumerate(q.get('options', [])))
            out.append(f'[QUIZ {i} mc] {strip(q.get("q"))} :: {opts} :: EXPLAIN {strip(q.get("explain", ""))}')
        else:
            out.append(f'[QUIZ {i} num] {strip(q.get("q"))} :: ✓{q.get("answer")} tol {q.get("tol")} {q.get("unit", "")} '
                       f':: HINTS {json.dumps(q.get("hints"), ensure_ascii=False)} :: WRONG {strip(q.get("wrong", ""))} :: EXPLAIN {strip(q.get("explain", ""))}')
    return '\n' + '\n'.join(out) + '\n'


MARKS = [('<header class="sec-h"', '\n\n=== SECTION '), ('<section class="sub', '\n--- SUB '), ('<p class="lead"', '\n[LEAD] '),
         ('<div class="blk k-sum"', '\n[SUM] '), ('<div class="blk k-trap"', '\n[TRAPS] '), ('<details class="deep"', '\n[DEEP] '),
         ('<div class="srcnote"', '\n[SRCNOTE] '), ('<div class="add"', '\n[ADD] '), ('<div class="tip"', '\n[TIP] '),
         ('<details class="qa"', '\n[QA] '), ('<div class="ru-box"', '\n[RU] '), ('<tr>', '\n  | '), ('<li', '\n  • <li'),
         ('<p', '\n<p'), ('<figure', '\n[FIG] <figure'), ('<div class="eq"', '\n[EQ] <div class="eq"')]
lines = []
for f in files:
    h = open(f, encoding='utf8').read()
    h = re.sub(r'<div data-demo="quiz2"><script type="application/json">(.*?)</script></div>', quiz, h, flags=re.S)
    for a, b in MARKS:
        h = h.replace(a, b + a)
    h = h.replace('<del>', '[DEL:').replace('</del>', ']').replace('<ins>', '[INS:').replace('</ins>', ']')
    h = re.sub(r'<div data-demo="([^"]+)"', r'\n[DEMO=\1] <x', h)
    h = re.sub(r'data-fig="([^"]+)"', r'> FIG=\1 <x', h)
    h = re.sub(r'data-jump2="([^"]+)"', r'> →\1 <x', h)
    h = re.sub(r'\sid="([^"]+)"', r'> #\1 <x', h)
    lines.append('##### FILE ' + os.path.basename(f))
    for l in h.split('\n'):
        t = re.sub(r'[ \t]+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', l))).strip()
        if t: lines.append(t)
os.makedirs(os.path.dirname(os.path.abspath(outp)), exist_ok=True)
open(outp, 'w', encoding='utf8').write('\n'.join(f'{i + 1:4d} {l}' for i, l in enumerate(lines)) + '\n')
print(f'{tid}: {len(files)} ไฟล์ → {outp} ({len(lines)} บรรทัด)')
