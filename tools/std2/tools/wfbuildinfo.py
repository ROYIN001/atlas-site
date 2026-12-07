"""พิมพ์ผล build ของหัวข้อจาก journal: python buildinfo.py <journal> <tid>"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
J, tid = sys.argv[1], sys.argv[2]
lab = {}
for l in open(J, encoding='utf-8'):
    o = json.loads(l)
    if o['type'] == 'started': lab[o['agentId']] = o['label']
    elif o['type'] == 'result' and lab.get(o['agentId']) in (f'build:{tid}', f'build2:{tid}'):
        r = o['result']
        if not isinstance(r, dict): print(lab[o['agentId']], 'ไม่มีผล'); continue
        print('==', lab[o['agentId']], 'check', r['check_pass'], '| errors:', (r.get('errors') or '')[:200])
        for x in r['check_lines'][-3:]: print('  ', x[:250])
        print(r['vis'][:700]); print('cov:', r['coverage'][:500]); print('demo:', r['demotest'][:160]); print('txt', r['txt_lines'], 'b@', r['file_b_line'])
