#!/usr/bin/env python3
"""ใช้ผลตรวจจาก workflow (journal.jsonl) กับต้นฉบับ STD2 ของวิชาใดก็ได้ — ผู้ควบคุมรันหลังอ่านผลแล้ว (ชุดกลาง · 14 ต.ค. 2026 · ดู tools/std2/WORKFLOW.md)
ใช้: python tools/std2/tools/wfapply.py --dir _work/<วิชา>std2 <journal.jsonl> [...] --tid <tid> [--tid ...] [--dry] [--no-lang] [--skip tau-1.a:R3,lang:tau-1.b:L7]
- เทคนิค: label tech:<tid>.<part> + refute:<tid>.<part> → confirmed ใช้ new · modify ใช้ new_fixed · refuted ข้าม · ไม่มีคำตัดสิน = ข้าม (รายงาน)
- ภาษา: label lang:<tid>.<part> → ใช้ new เมื่อ old พบครั้งเดียวพอดี (ข้ามข้อที่ old/new ต่างกันในตัวเลขหรือ $…$ — ผู้ตรวจภาษาห้ามแตะสูตร/ตัวเลข)
- ไฟล์: <key>.js → demos/ · อื่น ๆ → src/<tid>.<part>.src.html (หรือชื่อ src ที่ระบุใน file ตรง ๆ)
- เขียนรายงานรวม review/<tid>.wf.md (ทุกข้อ + คำตัดสิน + ผล) · ใช้เทคนิคก่อนภาษา"""
import json, os, re, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
argv = sys.argv[1:]
def opt(name, many=False):
    vals = []
    while name in argv:
        i = argv.index(name); vals.append(argv[i + 1]); del argv[i:i + 2]
    return vals
DIRS = opt('--dir')
assert DIRS, 'ต้องระบุ --dir _work/<วิชา>std2'
D = os.path.join(ROOT, DIRS[0])
TIDS = opt('--tid', True)
PARTS = set(opt('--part', True))   # จำกัดส่วน เช่น --part b (ว่าง = ทุกส่วน)
SKIP = set(','.join(opt('--skip', True)).split(',')) - {''}
DRY = '--dry' in argv; argv = [a for a in argv if a != '--dry']
LANG = '--no-lang' not in argv; argv = [a for a in argv if a != '--no-lang']
got = {}
for J in argv:
    lab, res = {}, {}
    for l in open(J, encoding='utf-8'):
        o = json.loads(l)
        if o['type'] == 'started': lab[o['agentId']] = o['label']
        elif o['type'] == 'result': res[o['agentId']] = o['result']
    for k, v in lab.items():
        if isinstance(res.get(k), dict):
            # ทำให้ label เป็นรูป <ชนิด>:<tid>.<ส่วน> (ภาค 6 บางหัวข้อ builder รายงานส่วนเป็นชื่อไฟล์ เช่น tech:tau-7.tau-7.a.src.html)
            m = re.match(r'(tech|refute|lang):([a-z]+-[a-z0-9]+)\.(?:.*?\.)?([abc])(?:\.src\.html)?(?::.*)?$', v)
            key = f'{m.group(1)}:{m.group(2)}.{m.group(3)}' if m else v
            if key.startswith('tech:') and key in got and ':' in v[len('tech:'):]:
                g = got[key]; got[key] = {f: (g.get(f) or []) + (res[k].get(f) or []) if isinstance(res[k].get(f, g.get(f)), list) else res[k].get(f, g.get(f)) for f in set(g) | set(res[k])}   # ผู้ตรวจเทคนิคแบ่งช่วง (tech:<tid>.<part>:<k>) → รวม · id ต้องไม่ซ้ำข้ามช่วง (สคริปต์สั่งขึ้นต้น <part><k>-)
            elif key.startswith('refute:') and key in got and ':' in v[len('refute:'):]:
                got[key] = {'verdicts': got[key]['verdicts'] + res[k]['verdicts']}   # ผู้หักล้างแบ่งไฟล์ (a1/a2) → รวม
            elif key.startswith('lang:') and ':' in v[len('lang:'):] and key in got and got[key].get('_chunked'):
                g = got[key]   # ผู้ตรวจภาษาแบ่งช่วง (lang:<tid>.<part>:<k> · wf-suka-v2) → รวม
                got[key] = {'_chunked': True, 'items': g['items'] + res[k]['items'], 'pending_terms': g['pending_terms'] + res[k]['pending_terms'], 'forward_tech': g['forward_tech'] + res[k]['forward_tech']}
            elif key.startswith('lang:') and ':' in v[len('lang:'):]:
                got[key] = {'_chunked': True, **res[k]}
            else:
                got[key] = res[k]          # รอบหลังทับรอบก่อน
cache = {}
def path_for(tid, part, f):
    f = (f or '').strip().split()[0] if f else ''
    b = os.path.basename(f)
    if b.endswith('.js'): return os.path.join(D, 'demos', b)
    if b.endswith('.src.html') and b.startswith(tid + '.'): return os.path.join(D, 'src', b)
    return os.path.join(D, 'src', f'{tid}.{part}.src.html')
def load(p):
    if p not in cache: cache[p] = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    return cache[p]
NUM = re.compile(r'\d+(?:[.,]\d+)?')
def clean_new(x):
    # ผู้ตรวจบางคนใส่ข้อความเมตา «OLD: `a` → NEW: `b`» ลงใน new เอง (เจอ tau-7.b · 10 ต.ค.) → ใช้ส่วน NEW · backtick ที่เหลือ = ผิดรูป
    x = re.sub(r'OLD: `(.*?)` → NEW: `(.*?)`', lambda m: m.group(2), x, flags=re.S)
    return x
for tid in TIDS:
    md = [f'# {tid} · ผลตรวจจาก workflow (ผู้ตรวจเทคนิค + ผู้หักล้าง · ผู้ตรวจภาษา Sonnet) · ผู้ควบคุมใช้ด้วย apply_wf.py\n']
    st = collections.Counter()
    parts = sorted({k.split('.')[-1] for k in got if k.startswith(f'tech:{tid}.') or k.startswith(f'lang:{tid}.')})
    for part in parts:
        if PARTS and part not in PARTS: continue
        rev, ver = got.get(f'tech:{tid}.{part}'), got.get(f'refute:{tid}.{part}')
        md.append(f'\n## ส่วน {part} · เทคนิค\n')
        if not rev:
            md.append('- (ไม่มีผลผู้ตรวจเทคนิค)\n'); print(f'!! {tid}.{part}: ไม่มีผล tech'); st['ไม่มีผล tech'] += 1
        else:
            vm = {x['id']: x for x in (ver or {}).get('verdicts', [])}
            for f in rev['findings']:
                v = vm.get(f['id']); verdict = v['verdict'] if v else 'no-verdict'
                tag = f'{tid}.{part}:{f["id"]}'
                md.append(f'### {f["id"]} · {f["severity"]} · {f["file"]} · {f["title"]}\n- ปัญหา: {f["problem"]}\n- หลักฐาน: {f["evidence"]}\n- ผู้หักล้าง: **{verdict}** — {v["reason"] if v else "-"}\n')
                if tag in SKIP: st['ข้าม (ผู้ควบคุม)'] += 1; md.append('- ผู้ควบคุม: ข้าม\n'); continue
                if verdict in ('refuted', 'no-verdict'): st['tech ไม่ใช้ (' + verdict + ')'] += 1; md.append('- ผู้ควบคุม: ไม่ใช้\n'); continue
                new = clean_new(v.get('new_fixed') if (verdict == 'modify' and v.get('new_fixed')) else f['new'])
                if re.search(r'[฀-๿][А-яЁё]|[А-яЁё][฀-๿]', new) and not re.search(r'[฀-๿][А-яЁё]|[А-яЁё][฀-๿]', f['old']):
                    st['tech ข้าม (NEW มีไทยติดซีริลลิก)'] += 1; md.append('- ผู้ควบคุม: ข้าม — NEW มีไทยติดซีริลลิก ต้องแก้มือ\n- OLD: `' + f['old'] + '`\n- NEW: `' + new + '`\n'); continue
                if '`' in new: st['tech ข้าม (backtick)'] += 1; md.append('- ผู้ควบคุม: ข้าม — NEW มี backtick ต้องแก้มือ\n'); continue
                if re.search(r'แทนทั้งกล่อง|แทนด้วย\s*:|พบครั้งเดียว|OLD:|NEW:', new): st['tech ข้าม (ข้อความคำสั่งใน NEW)'] += 1; md.append('- ผู้ควบคุม: ข้าม — NEW มีข้อความคำสั่งของผู้ตรวจ ต้องแก้มือ\n'); continue
                p = path_for(tid, part, f['file']); s = load(p)
                c = s.count(f['old']) if s is not None else -1
                if c == 1:
                    cache[p] = s.replace(f['old'], new); st['tech ใช้'] += 1
                    md.append(f'- ผู้ควบคุม: ใช้ ({verdict}) → {os.path.basename(p)}\n- OLD: `{f["old"]}`\n- NEW: `{new}`\n')
                else:
                    st[f'tech OLD พบ {c}'] += 1; md.append(f'- ผู้ควบคุม: OLD พบ {c} ครั้งใน {os.path.basename(p)} — ต้องแก้มือ\n- OLD: `{f["old"]}`\n- NEW: `{new}`\n')
                    print(f'  ✗ tech {tag} OLD พบ {c} · {f["old"][:70]}')
            md.append('\n#### ตรวจแล้วถูก\n' + '\n'.join('- ' + x for x in rev['checked_ok']) + '\n')
            md.append('\n#### ยังไม่ได้ตรวจ\n' + '\n'.join('- ' + x for x in rev['unchecked']) + '\n')
            md.append('\n#### เอกสารภาควิชาน่าจะผิด (ผู้ควบคุมต้องตรวจซ้ำด้วยตา)\n' + '\n'.join('- ' + x for x in rev['dept_errors']) + '\n')
        lg = got.get(f'lang:{tid}.{part}')
        md.append(f'\n## ส่วน {part} · ภาษา\n')
        if not lg:
            md.append('- (ไม่มีผลผู้ตรวจภาษา)\n'); st['ไม่มีผล lang'] += 1; continue
        for it in lg['items']:
            tag = f'lang:{tid}.{part}:{it["id"]}'
            md.append(f'- {it["id"]} (กติกา {it["rule"]}) {it["problem"]}\n  - OLD: `{it["old"]}`\n  - NEW: `{it["new"]}`\n')
            if not LANG or tag in SKIP: st['lang ข้าม'] += 1; md.append('  - ผู้ควบคุม: ข้าม\n'); continue
            if re.search(r'[฀-๿][А-яЁё]|[А-яЁё][฀-๿]', it['new']) and not re.search(r'[฀-๿][А-яЁё]|[А-яЁё][฀-๿]', it['old']):
                st['lang ข้าม (NEW มีไทยติดซีริลลิก)'] += 1; md.append('  - ผู้ควบคุม: ข้าม — NEW มีไทยติดซีริลลิก ต้องดูเอง\n'); continue
            if NUM.findall(it['old']) != NUM.findall(it['new']) or it['old'].count('$') != it['new'].count('$'):
                st['lang ข้าม (ตัวเลข/สูตรเปลี่ยน)'] += 1; md.append('  - ผู้ควบคุม: ข้าม — ตัวเลข/สูตรเปลี่ยน ต้องดูเอง\n'); continue
            p = path_for(tid, part, it['file']); s = load(p)
            c = s.count(it['old']) if s is not None else -1
            if c == 1: cache[p] = s.replace(it['old'], it['new']); st['lang ใช้'] += 1; md.append('  - ผู้ควบคุม: ใช้\n')
            else: st[f'lang OLD พบ {c}'] += 1; md.append(f'  - ผู้ควบคุม: OLD พบ {c} ครั้ง — แก้มือ/ข้าม\n')
        md.append('\n#### ศัพท์รอตัดสิน\n' + '\n'.join('- ' + x for x in lg['pending_terms']) + '\n')
        md.append('\n#### ส่งต่อเรื่องเทคนิค\n' + '\n'.join('- ' + x for x in lg['forward_tech']) + '\n')
    print(tid, dict(st), '(dry)' if DRY else '')
    if not DRY:
        open(os.path.join(D, 'review', f'{tid}.{"".join(sorted(PARTS)) or "all"}.wf.md'), 'w', encoding='utf-8', newline='\n').write(''.join(md))
if not DRY:
    for p, s in cache.items():
        if s is not None: open(p, 'w', encoding='utf-8', newline='\n').write(s)
