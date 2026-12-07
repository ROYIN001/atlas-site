"""เฝ้า journal.jsonl ของ workflow: พิมพ์หนึ่งบรรทัดต่อเหตุการณ์ที่ผู้ควบคุมต้องรู้
python wfwatch.py <journal.jsonl> [--every 30] [--state ไฟล์จำเหตุการณ์ที่แจ้งแล้ว] [--only REGEX] [--once]
- ผล build/build2/build3/build4 (PASS/FAIL) · condense (ย่อ) · ผู้ช่วยที่ล้ม (failed) หรือจบโดยไม่มีผล (null)
- READY <tid> เมื่อผู้ช่วยตรวจ (tech/refute/lang) ทุกตัวที่เริ่มของหัวข้อนั้นมีผลแล้ว และมี tech ทั้ง a และ b กับ lang ทั้ง a และ b
- GAP <label> เมื่องานเติม (phase Gaps) จบพร้อมผล · WORKFLOW <สถานะ> เมื่อ workflow จบ
- --only REGEX: พิมพ์เฉพาะเหตุการณ์ที่ตรง (ที่เหลือจดลง state เงียบ ๆ)
- --once: จบทันทีหลังรอบอ่านที่มีเหตุการณ์ถูกพิมพ์ (ใช้กับ Bash run_in_background — ปลุกผู้ควบคุมครั้งเดียวต่อชุดเหตุการณ์ ไม่ต้องตั้ง Monitor ใหม่ทุก 30 นาที)
  ตัวอย่าง: python wfwatch.py J --every 60 --state S --only "READY|FAILED|NULL|GAP|WORKFLOW|check FAIL" --once"""
import json, sys, time, os, re, collections
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
A = sys.argv
J = A[1]
every = int(A[A.index('--every') + 1]) if '--every' in A else 30
STATE = A[A.index('--state') + 1] if '--state' in A else None
ONLY = re.compile(A[A.index('--only') + 1]) if '--only' in A else None
ONCE = '--once' in A
_done = set(open(STATE, encoding='utf-8').read().splitlines()) if STATE and os.path.exists(STATE) else set()
printed = 0
def say(msg):
    global printed
    if msg in _done: return
    _done.add(msg)
    if STATE: open(STATE, 'a', encoding='utf-8').write(msg + '\n')
    if ONLY and not ONLY.search(msg): return
    print(msg, flush=True); printed += 1
seen = 0; lab = {}; res = {}; gaps = set(); retried = set(); fails = collections.Counter(); started = collections.defaultdict(set); finished = collections.defaultdict(set)
REV = re.compile(r'(tech|lang|refute):([a-z]+-[a-z0-9]+)\.([ab])')
while True:
    try: lines = open(J, encoding='utf-8').read().splitlines()
    except OSError: time.sleep(every); continue
    for l in lines[seen:]:
        try: o = json.loads(l)
        except Exception: continue
        t = o.get('type'); a = o.get('agentId')
        if t == 'started':
            lab[a] = o['label']; m = REV.match(o['label'])
            if o.get('phase') == 'Gaps': gaps.add(o['label'])
            elif m:
                started[m.group(2)].add(o['label'])
                if o['label'] in finished[m.group(2)]:   # ลองใหม่หลังล้ม — ยังไม่จบจนกว่ารอบใหม่มีผล
                    finished[m.group(2)].discard(o['label']); retried.add(m.group(2))
        elif t == 'result':
            L = lab.get(a, '?'); r = o.get('result'); res[L] = r
            m = None if L in gaps else REV.match(L)
            if m: finished[m.group(2)].add(L)
            if r is None: say(f'NULL {L} (ผู้ช่วยจบโดยไม่มีผล)')
            elif L in gaps: say(f'GAP {L} เสร็จ')
            elif L.startswith('build'):
                ok = isinstance(r, dict) and r.get('check_pass')
                vis = re.search(r'เห็นทันที\s*([\d,]+)', r.get('vis', '')) if isinstance(r, dict) else None
                say(f'{L}: check {"PASS" if ok else "FAIL"}' + (f' · เห็นทันที {vis.group(1)}' if vis else ''))
            elif L.startswith('condense'):
                say(f'{L}: ย่อแล้ว')
            if m:
                tid = m.group(2)
                fin, st = finished[tid], started[tid]
                parts = lambda kind: {x.split('.')[1][0] for x in fin if x.startswith(kind + ':')}
                if st and st <= fin and parts('tech') >= {'a', 'b'} and parts('lang') >= {'a', 'b'}:
                    say(f'READY {tid} — ผลตรวจครบ (tech+หักล้าง+lang)' + (' · รวมงานที่ลองใหม่' if tid in retried else ''))
        elif t in ('failed', 'error') and a:
            L = lab.get(a, a); fails[L] += 1
            say(f'FAILED {L}' + (' (ผู้ช่วยล้ม — ส่วนใหญ่คือหมดเทิร์น · ต้องแบ่งงานแล้วสั่งใหม่เอง ถ้าสคริปต์ไม่มี retry ที่จับ error)' if fails[L] == 1 else f' (ล้มครั้งที่ {fails[L]})'))
            m = None if L in gaps else REV.match(L)
            if m: finished[m.group(2)].add(L)   # ถ้ามีรอบใหม่ (label เดิม started อีก) จะถูกถอดออกตอน started
        elif t in ('completed', 'stopped', 'finished'):
            say(f'WORKFLOW {t}'); sys.exit(0)
    seen = len(lines)
    if ONCE and printed: sys.exit(0)
    time.sleep(every)
