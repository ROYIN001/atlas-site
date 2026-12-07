"""สรุปสถานะ workflow СУ КА จาก journal.jsonl: python wfstate.py <journal> [...] [--dump out.json]
พิมพ์ต่อหัวข้อ: label ที่จบ (มีผล) / เริ่มแต่ไม่จบ · --dump เขียนผลที่มีโครงสร้าง (plan/build/tech/refute/lang) รวมทุก journal (รอบหลังทับรอบก่อน)"""
import json, sys, collections, re, os
sys.stdout.reconfigure(encoding='utf-8')
args = sys.argv[1:]
dump = None
if '--dump' in args:
    i = args.index('--dump'); dump = args[i + 1]; del args[i:i + 2]
lab, res, started = {}, {}, collections.OrderedDict()
got = {}
for J in args:
    L, Rs = {}, {}
    for l in open(J, encoding='utf-8'):
        o = json.loads(l)
        if o['type'] == 'started': L[o['agentId']] = o['label']
        elif o['type'] == 'result': Rs[o['agentId']] = o.get('result')
    for k, v in L.items():
        r = Rs.get(k, '<<none>>')
        prev = got.get(v)
        if r != '<<none>>' and r is not None:
            got[v] = r
        elif v not in got:
            got[v] = r
by = collections.defaultdict(dict)
for v, r in got.items():
    m = re.match(r'([a-z0-9]+):([a-z]+-[a-z0-9]+)(?:[.:](.*))?$', v)
    if not m: print('?', v); continue
    kind, tid, part = m.group(1), m.group(2), m.group(3) or ''
    st = 'ok' if (r not in ('<<none>>', None)) else ('null' if r is None else 'run')
    by[tid][kind + (('.' + part) if part else '')] = st
for tid in sorted(by, key=lambda x: (len(x), x)):
    d = by[tid]
    print(tid, ' '.join(f'{k}={v}' for k, v in sorted(d.items())))
if dump:
    json.dump({k: v for k, v in got.items() if isinstance(v, (dict, str))}, open(dump, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('dump', dump)
