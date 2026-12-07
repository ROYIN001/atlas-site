#!/usr/bin/env python3
"""ทดสอบเดโม/แอนิเมชัน/ควิซ ในกรอบ .std2 โดยไม่แตะ app.js
ใช้:  python3 tools/std2/tools/demotest.py <key> [<key> ...] [--demos <โฟลเดอร์เดโมของวิชา> ...] [--out โฟลเดอร์] [--steps]
- app.js = ของจริง + บล็อก STD2 ล่าสุด + ไฟล์เดโมของวิชา · app.css = ของจริง + บล็อก STD2 ล่าสุด
- ติดตั้งใน <div class="std2"> กว้าง 900 px และ 390 px ทั้งธีมสว่างและมืด → <out>/<key>-<w>-<theme>.png
- --steps: ถ่ายทุกขั้นของแอนิเมชัน STEPS2 (กด «ถัดไป» จนสุด) ที่ 900 px สว่าง → <out>/<key>-s<N>.png
- พิมพ์ readout · การล้น · page error · RESULT PASS/FAIL
(quiz2 ต้องมี <script type="application/json"> ในกล่อง จึงทดสอบผ่าน preview.py ของหัวข้อแทน)
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, STD2, rd, with_css, app_with_demos, serve, route_app
from playwright.sync_api import sync_playwright

args = sys.argv[1:]
def opt(name, many=False):
    vals = []
    while name in args:
        i = args.index(name); vals.append(args[i + 1]); del args[i:i + 2]
    return vals if many else (vals[0] if vals else None)
demos = opt('--demos', many=True); out = opt('--out') or str(STD2 / 'shots' / 'demos')
steps = '--steps' in args
keys = [a for a in args if a != '--steps']
if not keys:
    print(__doc__); sys.exit(2)
os.makedirs(out, exist_ok=True)
appjs = app_with_demos(demos); appcss = with_css(rd(ROOT / 'app.css'))
srv, port = serve()
bad = 0
MOUNT = """([k, w]) => {
    if (!DEMOS[k]) return 'MISSING';
    const wrap = document.createElement('div');
    wrap.className = 'std2'; wrap.id = 'T_' + k.replace(/[^a-z0-9]/gi, '_');
    wrap.style.cssText = 'width:' + w + 'px;margin:10px;background:var(--bg);position:relative;z-index:9999';
    const h = document.createElement('div'); wrap.appendChild(h); document.body.prepend(wrap);
    try { DEMOS[k](h); } catch (e) { return 'THROW ' + e; }
    return 'ok'; }"""
def tid(k): return 'T_' + ''.join(c if c.isalnum() else '_' for c in k)
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (900, 390):
        for theme in ('light', 'dark'):
            ctx = b.new_context(viewport={'width': w + 40, 'height': 1300}, device_scale_factor=1)
            route_app(ctx, appjs, appcss)
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None)
            pg.goto(f'http://127.0.0.1:{port}/index.html', wait_until='domcontentloaded'); time.sleep(1.2)
            pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
            for k in keys:
                ok = pg.evaluate(MOUNT, [k, w]); time.sleep(0.6)
                el = pg.query_selector('#' + tid(k))
                fn = os.path.join(out, f'{k}-{w}-{theme}.png')
                if el: el.screenshot(path=fn)
                ro = pg.evaluate("id => { const e = document.querySelector('#' + id + ' .readout, #' + id + ' .anim-nums'); return e ? e.innerText : ''; }", tid(k))
                over = pg.evaluate("id => { const e = document.querySelector('#' + id); return e ? e.scrollWidth - e.clientWidth : -1; }", tid(k))
                print(f'[{k} w={w} {theme}] mount={ok} overflow={over}px')
                if w == 900 and theme == 'light':
                    print('   readout:', ro.replace('\n', ' | ')[:600])
                    if steps and el:
                        for s in range(1, 16):
                            el.screenshot(path=os.path.join(out, f'{k}-s{s}.png'))
                            nb = el.query_selector("button.ab-next")
                            if not nb or nb.is_disabled(): break
                            nb.click(); time.sleep(1.6)
                        print(f'   steps: {s} ภาพ → {out}/{k}-sN.png')
                if ok != 'ok' or over > 2: bad += 1
            if errs:
                bad += len(errs)
                for e in errs[:8]: print('   ! ', e[:300])
            ctx.close()
    b.close()
srv.shutdown()
print('RESULT', 'PASS' if bad == 0 else f'FAIL ({bad})')
sys.exit(0 if bad == 0 else 1)
