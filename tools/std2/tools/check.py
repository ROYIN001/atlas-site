#!/usr/bin/env python3
"""ตรวจไฟล์หัวข้อ html มาตรฐานกลาง v2 (.std2) ก่อนส่ง
ใช้:  python3 tools/std2/tools/check.py <ไฟล์ html ที่แปลงแล้ว> [...] [--prefix n7-] [--demos <โฟลเดอร์เดโมของวิชา> ...]
- --prefix : id ทุกตัวในไฟล์ต้องขึ้นต้นด้วยรหัสนี้ (หลายไฟล์ให้หลายค่าคั่นด้วยจุลภาคตามลำดับไฟล์ เช่น n7-,n12-)
- --demos  : โฟลเดอร์ไฟล์เดโมของวิชาที่ยังไม่ประกอบเข้า app.js (key ใน data-demo ต้องมีอยู่จริง)
- --figs   : โฟลเดอร์รูป .webp ของวิชาที่ยังไม่คัดลอกเข้า figs/ (ใช้หาไฟล์รูปเพิ่มจาก figs/)
"""
import sys, re, os, glob, json
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, demo_keys

ROOT = str(ROOT)
args = sys.argv[1:]
def opt(name, many=False):
    vals = []
    while name in args:
        i = args.index(name); vals.append(args[i + 1]); del args[i:i + 2]
    return vals if many else (vals[0] if vals else None)
_p = opt('--prefix')
PREFIX = _p.split(',') if _p else []
DEMO_DIRS = opt('--demos', many=True)
FIG_DIRS = opt('--figs', many=True)   # โฟลเดอร์รูปของวิชาที่ยังไม่คัดลอกเข้า figs/ (เพิ่ม 8 ต.ค. 2026)
FILES = args
DEMO_KEYS = demo_keys(DEMO_DIRS)
OLD_NS = ['sn' + 'la', 'sn' + 'la2', 'nas', 'eola', 'te', 'tau', 'vhist']   # namespace ของวิชาเดิมที่ห้ามปน
VOID = {'br', 'img', 'hr', 'input', 'meta', 'link', 'wbr', 'col', 'area', 'source', 'path', 'line', 'circle', 'rect',
        'polygon', 'polyline', 'ellipse', 'stop', 'mspace', 'none', 'mprescripts', 'use'}
BANNED = ['เทมา', 'คาเฟดรา', 'บิลเล็ต', 'สโนสกา', 'พุนต์', 'คาสเคด', 'การแมนูเวอร์', 'เทเลเมทรี', 'คอสโมโดรม', 'กิโร',
          'เลคเชอร์', 'สไลด์ที่ ', 'ฟิลเตอร์', 'ตัวประกอบร่วม', 'กรอบคาร์ดาน', 'ออร์ต', 'เซนิท']
FORBID_CLS = ['num', 'pill', 'stat', 'def', 'opt', 'opts', 'lede', 'eyebrow', 'm', 'mono', 'hidden', 'ring', 'track',
              'callout', 'sechead']


class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.st = []; s.err = []; s.ids = []; s.cls = []; s.in_script = 0; s.scripts = []
    def handle_starttag(s, t, a):
        d = dict(a)
        if 'id' in d: s.ids.append(d['id'])
        if 'class' in d: s.cls += d['class'].split()
        if t == 'script': s.in_script = 1; s.scripts.append(['', d.get('type', '')])
        if t not in VOID: s.st.append((t, s.getpos()))
    def handle_startendtag(s, t, a):
        d = dict(a)
        if 'id' in d: s.ids.append(d['id'])
    def handle_data(s, data):
        if s.in_script: s.scripts[-1][0] += data
    def handle_endtag(s, t):
        if t == 'script': s.in_script = 0
        if t in VOID: return
        if s.st and s.st[-1][0] == t: s.st.pop()
        else: s.err.append(f'line {s.getpos()[0]}: </{t}> but open {[x[0] for x in s.st[-3:]]}')


def check(fn):
    h = open(fn, encoding='utf8').read()
    probs = []
    if not h.lstrip().startswith('<div class="std2">'): probs.append('ต้องขึ้นต้นด้วย <div class="std2">')
    if not h.rstrip().endswith('</div>'): probs.append('ต้องปิดท้ายด้วย </div>')
    for ns in OLD_NS:
        if f'class="{ns}"' in h: probs.append(f'ห้ามปน namespace เดิม .{ns} ในหัวข้อ .std2')
    p = P(); p.feed(h)
    probs += ['html: ' + e for e in p.err[:10]]
    if p.st: probs.append('html: ไม่ได้ปิด ' + str([(t, pos[0]) for t, pos in p.st[-5:]]))
    dup = sorted({i for i in p.ids if p.ids.count(i) > 1})
    if dup: probs.append('id ซ้ำ: ' + ', '.join(dup[:10]))
    k = FILES.index(fn)
    pre = PREFIX[k] if k < len(PREFIX) else (PREFIX[0] if len(PREFIX) == 1 else None)
    if pre:
        bad = [i for i in p.ids if not i.startswith(pre) and not re.fullmatch(r'qa-[0-9a-z]+(?:-[a-z]+-[0-9a-z]+)?', i)]   # qa-<stableId> = id คำถามปากเปล่าเดิมที่คงไว้ให้ผลซ้อมของผู้อ่านไม่หาย · qa-<stableId>-<tid> = id ที่ qa.py ต่อท้ายเมื่อข้อความคำถามซ้ำกับหัวข้ออื่น (เซสชัน B · АСУ 29 ต.ค. 2026)
        if bad: probs.append(f'id ต้องขึ้นต้นด้วย {pre}: ' + ', '.join(bad[:8]))
    for c in FORBID_CLS:
        if c in p.cls: probs.append(f'ใช้คลาสต้องห้าม .{c}')
    nomath = re.sub(r'<math.*?</math>', ' ', h, flags=re.S)
    nomath = re.sub(r'<script.*?</script>', ' ', nomath, flags=re.S)
    for m in re.finditer(r'[\u0E00-\u0E7F][\u0400-\u04FF]|[\u0400-\u04FF][\u0E00-\u0E7F]', nomath):
        probs.append('ไทยติดซีริลลิก: …' + nomath[max(0, m.start() - 20):m.end() + 20].replace('\n', ' ') + '…')
    if '`' in h or '${' in h: probs.append('มี backtick หรือ ${')
    if re.search(r'height="auto"', h): probs.append('SVG ใช้ height="auto"')
    if re.search(r'href="#(?!/)', h): probs.append('ห้าม href="#<id>" ในหัวข้อ (ใช้ data-jump2) — ลิงก์ข้ามหัวข้อ/วิชาใช้ href="#/<วิชา>/<หัวข้อ>[/<id>]" ได้ (CLAUDE.md §13)')
    txt_nomath = re.sub(r'<[^>]+>', ' ', nomath)
    if re.search(r'\$[^$\s][^$]{0,80}\$', txt_nomath): probs.append('มี $…$ ที่ยังไม่แปลงเป็น MathML: ' + re.search(r'\$[^$\s][^$]{0,80}\$', txt_nomath).group(0)[:60])
    if re.search(r'\\(frac|vec|mat|sqrt|cdot|Delta)\b', txt_nomath): probs.append('มีคำสั่ง TeX ดิบหลงเหลือนอก MathML')
    for m in re.finditer(r'<figure class="ifig" data-fig="([^"]+)">(.{0,60})', h, re.S):
        k, after = m.group(1), m.group(2)
        if not after.startswith('<div class="fw"><img'): probs.append(f'figure {k}: ต้องเป็น <figure class="ifig" data-fig="KEY"><div class="fw"><img …')
        if not any(os.path.exists(f'{d}/{k}.webp') for d in [f'{ROOT}/figs'] + (FIG_DIRS or [])): probs.append(f'figure {k}: ไม่มีไฟล์รูป')
    for k in re.findall(r'data-demo="([^"]+)"', h):
        if k not in DEMO_KEYS: probs.append(f'data-demo="{k}" ไม่อยู่ในรายการ key')
    pos = []
    for src, typ in p.scripts:
        if typ != 'application/json': probs.append('script ที่ไม่ใช่ application/json'); continue
        try:
            q = json.loads(src)
            assert isinstance(q, list) and all('q' in x and 'type' in x for x in q)
            for i, x in enumerate(q, 1):
                t = x['type']
                if t not in ('mc', 'num', 'order', 'match'): probs.append(f'ควิซข้อ {i}: type «{t}» ไม่รู้จัก (mc num order match)')
                elif t == 'order':
                    it = x.get('items')
                    if not (isinstance(it, list) and 3 <= len(it) <= 8 and all(isinstance(a, str) and a.strip() for a in it)): probs.append(f'ควิซข้อ {i} (order): items ต้อง 3–8 ข้อความไม่ว่าง')
                elif t == 'match':
                    pr = x.get('pairs')
                    if not (isinstance(pr, list) and 3 <= len(pr) <= 8 and all(isinstance(a, list) and len(a) == 2 and all(isinstance(b, str) and b.strip() for b in a) for a in pr)): probs.append(f'ควิซข้อ {i} (match): pairs ต้อง 3–8 คู่ [ซ้าย, ขวา] ไม่ว่าง')
                    else:
                        rt = [a[1] for a in pr]
                        if any('<' in r or '$' in r for r in rt): probs.append(f'ควิซข้อ {i} (match): ด้านขวาต้องเป็นข้อความล้วน (ห้ามมี < หรือ $)')
                        if len(set(rt)) != len(rt): probs.append(f'ควิซข้อ {i} (match): ด้านขวาซ้ำกัน')
            pos += [x['answer'] for x in q if x.get('type') == 'mc' and isinstance(x.get('answer'), int)]
        except Exception as e:
            probs.append(f'JSON ควิซผิดรูป: {str(e)[:80]}')
    # quiz.js วาดตัวเลือกตามลำดับใน JSON (ไม่สุ่ม) — คำตอบถูกกระจุกที่ตำแหน่งเดียว ผู้เรียนจับรูปแบบได้ (8 ต.ค. 2026 · เตือน ไม่ตก)
    warn = []
    if len(pos) >= 4 and max(pos.count(i) for i in set(pos)) > len(pos) / 2:
        warn.append(f'ตำแหน่งคำตอบ mc กระจุก {dict(sorted((i, pos.count(i)) for i in set(pos)))} จาก {len(pos)} ข้อ — จัดใหม่ด้วย tools/rebalance.py')
    for m in re.finditer(r'data-jump2="([^"]+)"', h):
        if m.group(1) not in p.ids: probs.append(f'ปุ่มกระโดดชี้ id ที่ไม่มี: {m.group(1)}')
    for w in BANNED:
        if w in nomath: probs.append(f'คำต้องห้าม/ทับศัพท์: «{w}»')
    if 'class="src"' not in h: probs.append('ไม่มี <p class="src">')
    txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<math.*?</math>', ' ', h, flags=re.S)))
    vis = re.sub(r'<details[^>]*class="[^"]*deep[^"]*".*?</details>', ' ', h, flags=re.S)
    vtxt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<math.*?</math>', ' ', vis, flags=re.S)))
    print(f'{fn}: html {len(h):,} · ข้อความทั้งหมด {len(txt):,} · เห็นทันที ~{len(vtxt):,} · math {h.count("<math")} · '
          f'deep {len(re.findall(r"details[^>]*deep", h))} · quiz {h.count("data-demo=" + chr(34) + "quiz2")} · qa {h.count("details class=" + chr(34) + "qa")} · '
          f'fig {h.count("data-fig=")} · demo {h.count("data-demo=")}')
    for x in probs[:40]: print('  ✗', x)
    for x in warn: print('  ⚠', x)
    print('  PASS' if not probs else f'  FAIL ({len(probs)})')
    return not probs


if not FILES:
    print(__doc__); sys.exit(2)
ok = all([check(f) for f in FILES])
sys.exit(0 if ok else 1)
