#!/usr/bin/env python3
"""ประกอบหัวข้อ STD2 ของวิชาหนึ่งเข้า repo (ใช้ร่วมทุกวิชา · รันซ้ำได้ · ต้องถือล็อก _work/std2-upgrade/LOCK)
ใช้ (ที่ root ของ repo):  python tools/std2/tools/assemble.py _work/<วิชา>std2/assemble.json [--dry]
ไฟล์ตั้งค่า (JSON):
{
  "sid": "tau",                         รหัสวิชาใน DEEP / data/t
  "dir": "_work/taustd2",               โฟลเดอร์งานของวิชา (มี out/ demos/ figs/)
  "tids": ["tau-3"],                    out/<tid>.html → data/t/<sid>__<tid>.json (ต้องขึ้นต้น <div class="std2">)
  "deep": {"tau-3": {"set": {"ru": "…", "chk": false}, "drop": ["demo", "demos"]}},   แก้ฟิลด์ของหัวข้อใน DEEP.<sid>
  "insert": [{"list": "topics", "after": "suka-t1", "topic": {"id": "suka-l6", "ru": "…", "th": "…"}}],  เพิ่มหัวข้อใหม่ (ข้ามถ้ามีแล้ว)
  "js": true,                           demos/*.js (เรียงชื่อ) → js/subj/<sid>.js  (ไม่มีไฟล์ = ไม่เขียน)
  "css": "demos/<sid>.css",             (ทางเลือก) → js/subj/<sid>.css
  "figs": true                          figs/*.webp ของโฟลเดอร์งาน → figs/ (กว้าง ≤ 780 px)
  "order": ["tau-map", "tau-1", …]       (ทางเลือก) เรียง topics ใหม่ทั้งรายการ (ต้องครบทุก id)
}
ทำอะไร: ตรวจล็อก → ตรวจว่าบล็อก STD2 ใน app.js/app.css ตรงชุดกลาง (integrate.py --check) → แทนที่เฉพาะ entry "<sid>" ของ DEEP
(assert ไบต์นอก entry ไม่เปลี่ยน) → เขียน data/t, js/subj, figs → node --check → ตรวจว่า key เดโมใหม่ถูกวางในเนื้อหาและรูปที่อ้างมีไฟล์จริง
ไม่รัน build_data — ผู้ประกอบรันต่อเอง: python src/build_data.py → python src/counts.py --update → node --test tests/*.test.cjs → python src/verify.py --subject <sid> --mobile --timeout 240
--dry: ไม่เขียนไฟล์ แค่แสดงสิ่งที่จะเปลี่ยน
"""
import glob, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT)
args = sys.argv[1:]
DRY = '--dry' in args
args = [a for a in args if a != '--dry']
if not args:
    print(__doc__); sys.exit(2)
CFG = json.loads(Path(args[0]).read_text(encoding='utf8'))
SID = CFG['sid']; WD = ROOT / CFG['dir']
PY = sys.executable


def rd(p):
    return Path(p).read_text(encoding='utf8')


def wr(p, s):
    if DRY:
        print('  (dry) เขียน', p); return
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    for k in range(6):                       # OneDrive ล็อกไฟล์ชั่วคราว → รอแล้วลองใหม่
        try:
            Path(p).write_text(s, encoding='utf8'); return
        except OSError:
            time.sleep(3)
    Path(p).write_text(s, encoding='utf8')


# ---------- 0. ล็อก + ชุดกลาง ----------
lock = ROOT / '_work' / 'std2-upgrade' / 'LOCK'
if not DRY and lock.parent.is_dir():  # ล็อกใช้เฉพาะเมื่อมี _work/std2-upgrade (หลายเซสชันทำงานพร้อมกัน)
    assert lock.is_dir(), 'ต้องถือล็อกก่อน: mkdir _work/std2-upgrade/LOCK (ดูไฟล์ประสานงาน §2)'
    print('ล็อก:', (lock / 'owner.txt').read_text(encoding='utf8').strip() if (lock / 'owner.txt').exists() else '(ไม่มี owner.txt)')
r = subprocess.run([PY, str(ROOT / 'tools/std2/tools/integrate.py'), '--check'], capture_output=True, text=True, encoding='utf8')
print('ชุดกลาง STD2:', r.stdout.strip())
assert r.returncode == 0, 'บล็อก STD2 ใน app.js/app.css ไม่ตรงชุดกลาง — ให้เจ้าของชุดกลางรัน integrate.py ก่อน'

# ---------- 1. DEEP.<sid> ----------
s = rd('app.js')
KEY = '"' + SID + '": {"ru"'
assert s.count(KEY) == 1, f'หา entry {KEY} ไม่เจอหรือเจอมากกว่าหนึ่ง'
j = s.index(KEY) + len('"' + SID + '": ')
obj, end = json.JSONDecoder().raw_decode(s, j)
orig = s[j:end]
if json.dumps(obj, ensure_ascii=False) != orig:
    print('  ! entry เดิมเขียนต่างจาก json.dumps (escape/ช่องว่าง) — ไบต์ใน entry ของวิชานี้จะถูกจัดรูปใหม่')
lists = {'topics': obj['topics'], 'summary': obj.get('summary', [])}
for ins in CFG.get('insert', []):
    lst = lists[ins.get('list', 'topics')]
    t = ins['topic']
    if any(x['id'] == t['id'] for x in lists['topics'] + lists['summary']):
        print('  หัวข้อ', t['id'], 'มีแล้ว (ข้ามการเพิ่ม · ใช้ "deep" แก้ฟิลด์)'); continue
    k = next(i for i, x in enumerate(lst) if x['id'] == ins['after']) + 1
    lst.insert(k, dict(t)); print('  เพิ่มหัวข้อ', t['id'], 'หลัง', ins['after'])
if CFG.get('order'):                          # เรียงหัวข้อ (topics) ใหม่ทั้งรายการ — ต้องครบทุก id เดิม (เพิ่ม 10 ต.ค. 2026 · ТАУ ทั้งวิชา)
    want, cur = CFG['order'], [x['id'] for x in lists['topics']]
    assert sorted(want) == sorted(cur), f'order ไม่ตรงกับหัวข้อที่มี: ขาด {sorted(set(cur) - set(want))} เกิน {sorted(set(want) - set(cur))}'
    if want != cur:
        byid = {x['id']: x for x in lists['topics']}
        lists['topics'][:] = [byid[i] for i in want]
        print('  เรียงหัวข้อใหม่:', ' → '.join(want))
alltop = {x['id']: x for x in lists['topics'] + lists['summary']}
for tid, p in CFG.get('deep', {}).items():
    assert tid in alltop, 'ไม่มีหัวข้อ ' + tid + ' ใน DEEP.' + SID
    for f in p.get('drop', []):
        if alltop[tid].pop(f, None) is not None: print(f'  DEEP {tid}: ลบ {f}')
    for f, v in p.get('set', {}).items():
        if alltop[tid].get(f) != v: print(f'  DEEP {tid}: {f} = {json.dumps(v, ensure_ascii=False)[:80]}')
        alltop[tid][f] = v
new = json.dumps(obj, ensure_ascii=False)
s2 = s[:j] + new + s[end:]
assert s2[:j] == s[:j] and s2[j + len(new):] == s[end:], 'ไบต์นอก entry เปลี่ยน'
if s2 != s:
    wr('app.js', s2)
else:
    print('  DEEP.' + SID + ': ไม่เปลี่ยน')

# ---------- 2. เนื้อหา ----------
for tid in CFG.get('tids', []):
    assert tid in alltop, f'{tid} ไม่อยู่ใน DEEP.{SID} (เพิ่มด้วย "insert" ก่อน)'
    h = rd(WD / 'out' / (tid + '.html')).strip()
    assert h.startswith('<div class="std2">') and h.endswith('</div>'), tid + ': ต้องครอบด้วย <div class="std2">…</div>'
    wr(f'data/t/{SID}__{tid}.json', json.dumps({'html': h}, ensure_ascii=False))
    print(f'  data/t/{SID}__{tid}.json ← out/{tid}.html ({len(h):,} ตัวอักษร)')

# ---------- 3. js/subj ----------
jsfiles = sorted(glob.glob(str(WD / 'demos' / '*.js'))) if CFG.get('js') else []
subj_js = ROOT / 'js' / 'subj' / (SID + '.js')
if jsfiles:
    head = (f'/* js/subj/{SID}.js — แบบจำลองของวิชา {SID} (STD2) · สร้างโดย tools/std2/tools/assemble.py จาก {CFG["dir"]}/demos/ — '
            'ห้ามแก้ไฟล์นี้ตรง ๆ แก้ที่ต้นฉบับแล้วประกอบใหม่ · โหลดโดย subjAssets() เมื่อเปิดวิชา · ห้ามแตะ document ที่ระดับบนสุด */\n')
    body = ''.join(f'/* --- {os.path.basename(f)} --- */\n' + rd(f).strip() + '\n' for f in jsfiles)
    wr(subj_js, head + body)
    print(f'  js/subj/{SID}.js ← {len(jsfiles)} ไฟล์')
if CFG.get('css'):
    wr(ROOT / 'js' / 'subj' / (SID + '.css'), rd(WD / CFG['css']))
    print(f'  js/subj/{SID}.css ← {CFG["css"]}')

# ---------- 4. รูป ----------
nf = 0
if CFG.get('figs'):
    from PIL import Image
    for f in sorted(glob.glob(str(WD / 'figs' / '*.webp'))):
        w = Image.open(f).width
        assert w <= 780, f'{os.path.basename(f)} กว้าง {w} px (> 780)'
        if not DRY: shutil.copy(f, ROOT / 'figs' / os.path.basename(f))
        nf += 1
print('  รูปที่คัดลอก:', nf)

if DRY:
    sys.exit(0)
# ---------- 5. ตรวจ ----------
for f in ['app.js'] + ([str(subj_js)] if jsfiles else []):
    r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
    print('  node --check', os.path.basename(f), 'OK' if r.returncode == 0 else r.stderr[:400])
    assert r.returncode == 0
reg = json.loads(subprocess.run(['node', 'src/registry.cjs'], capture_output=True, text=True, encoding='utf8', check=True).stdout)
keys = set(reg['demoKeys'])
placed, figs_used = set(), set()
for f in glob.glob(f'data/t/{SID}__*.json'):
    h = json.loads(rd(f))['html']
    placed |= set(re.findall(r'data-demo="([^"]+)"', h)); figs_used |= set(re.findall(r'data-fig="([^"]+)"', h))
own = set()
if jsfiles:                                   # key ที่ไฟล์ของวิชานี้เพิ่ม = (app.js + ไฟล์นี้) − app.js
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / 'js' / 'subj').mkdir(parents=True)
        shutil.copy(subj_js, Path(td) / 'js' / 'subj' / subj_js.name)
        js = ("const r=require('./src/registry.cjs'),fs=require('fs'),s=fs.readFileSync('app.js','utf8');"
              "const a=new Set(r.sourceRegistry(s,process.argv[1]+'/none').demoKeys);"
              "process.stdout.write(JSON.stringify(r.sourceRegistry(s,process.argv[1]).demoKeys.filter(k=>!a.has(k))))")
        own = set(json.loads(subprocess.run(['node', '-e', js, td], capture_output=True, text=True, encoding='utf8', check=True).stdout))
    print('  key จาก js/subj/' + SID + '.js:', sorted(own))
print('  key ใน js/subj ที่ยังไม่ถูกวาง:', sorted(own - placed) or 'ไม่มี')
miss_k = sorted(placed - keys); miss_f = sorted(x for x in figs_used if not (ROOT / 'figs' / (x + '.webp')).exists())
print('  data-demo ที่ไม่มีใน DEMOS:', miss_k or 'ไม่มี'); print('  data-fig ที่ไม่มีไฟล์:', miss_f or 'ไม่มี')
assert not miss_k and not miss_f
print(subprocess.run(['git', 'status', '--short'], capture_output=True, text=True, encoding='utf8',
                     env=dict(os.environ, GIT_OPTIONAL_LOCKS='0')).stdout)
print('ต่อ: python src/build_data.py → python src/counts.py --update → node --test tests/*.test.cjs → python src/verify.py --subject', SID, '--mobile --timeout 240')
