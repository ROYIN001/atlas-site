"""ข้อที่ apply_wf ใช้ไม่ได้ (OLD พบ 0/2 · ข้ามเพราะตัวเลข/สูตร) — ค้นทุกไฟล์ src/<tid>.* และ demos/ แล้วพิมพ์สถานะ
python tools/std2/tools/wfleftover.py --dir _work/<วิชา>std2 <tid> [--apply-unique]  (--apply-unique = ใช้คู่ที่ OLD พบครั้งเดียวในไฟล์ใดไฟล์หนึ่ง และ NEW ยังไม่อยู่ — เฉพาะข้อภาษาที่ตัวเลข/สูตรเท่ากัน)"""
import re, sys, glob, os
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A = sys.argv[1:]
i = A.index('--dir'); D = os.path.join(ROOT, A[i + 1]); del A[i:i + 2]
tid = A[0]; APPLY = '--apply-unique' in sys.argv
md = open(os.path.join(D, 'review', f'{tid}.all.wf.md'), encoding='utf-8').read()
files = glob.glob(os.path.join(D, 'src', f'{tid}.*.src.html')) + glob.glob(os.path.join(D, 'demos', '*.js'))
texts = {p: open(p, encoding='utf-8').read() for p in files}
NUM = re.compile(r'\d+(?:[.,]\d+)?')
items = re.findall(r'\n- ([^\n]*)\n  - OLD: `([^\n]*)`\n  - NEW: `([^\n]*)`\n  - ผู้ควบคุม: (OLD พบ \d+ ครั้ง|ข้าม — ตัวเลข/สูตรเปลี่ยน)', md)
items += [('tech', o, n, s) for s, o, n in re.findall(r'\n- ผู้ควบคุม: (OLD พบ \d+ ครั้ง)[^\n]*\n- OLD: `([^\n]*)`\n- NEW: `([^\n]*)`', md)]
changed = set()
for head, old, new, st in items:
    hits = [(p, texts[p].count(old)) for p in files if old in texts[p]]
    newin = [p for p in files if new in texts[p]]
    tag = 'ใช้แล้ว (NEW อยู่แล้ว)' if newin else ('พบ ' + ', '.join(f'{os.path.basename(p)}×{c}' for p, c in hits) if hits else 'ไม่พบ OLD')
    print(f'[{st}] {tag} | {old[:90]}')
    if APPLY and not newin and len(hits) == 1 and hits[0][1] == 1 and st.startswith('OLD') and NUM.findall(old) == NUM.findall(new) and old.count('$') == new.count('$'):
        p = hits[0][0]; texts[p] = texts[p].replace(old, new); changed.add(p); print('   → ใช้แล้วใน', os.path.basename(p))
for p in changed:
    open(p, 'w', encoding='utf-8', newline='\n').write(texts[p])
print('เขียน', len(changed), 'ไฟล์')
