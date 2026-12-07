#!/usr/bin/env python3
"""ภาพจากหน้าเว็บจริงที่ประกอบแล้ว (#s=<วิชา> โหมดฉบับเต็ม) ของหัวข้อ .std2
ใช้:  python3 tools/std2/tools/siteshot.py --subject nav --prefix n7- [--prefix n12- ...] [--out โฟลเดอร์]
- หา <div class="std2"> ที่มี id ขึ้นต้นด้วย prefix · เลื่อนผ่านทีละ 700 px ให้เดโม/รูปโหลด · ถ่ายเฉพาะกล่องนั้น
- 390 px สว่าง และ 1280 px มืด → <out>/site-<prefix>-<w>-<theme>-pN.png (ชิ้นละ 2400 px)
- พิมพ์ canvas/data-demo · การล้นแนวนอน · page error
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import STD2, serve, route_app
from playwright.sync_api import sync_playwright
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

args = sys.argv[1:]
def opt(name, many=False):
    vals = []
    while name in args:
        i = args.index(name); vals.append(args[i + 1]); del args[i:i + 2]
    return vals if many else (vals[0] if vals else None)
subject = opt('--subject'); prefixes = opt('--prefix', many=True); out = opt('--out') or str(STD2 / 'shots')
if not subject or not prefixes:
    print(__doc__); sys.exit(2)
os.makedirs(out, exist_ok=True)
srv, port = serve()
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, theme in ((390, 'light'), (1280, 'dark')):
        ctx = b.new_context(viewport={'width': w, 'height': 900})
        route_app(ctx)
        ctx.add_init_script('try{localStorage.setItem("atlas-mode-v1","full")}catch(e){}')
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{port}/index.html#s={subject}', wait_until='domcontentloaded'); time.sleep(2)
        pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
        for pre in prefixes:
            found = None
            for _ in range(160):                       # เลื่อนลงจนกล่องของหัวข้อถูกเติม (IntersectionObserver)
                found = pg.evaluate("""pre => { const s = [...document.querySelectorAll('.std2')].find(x => x.querySelector('[id^="' + pre + '"]'));
                    if (s) { s.scrollIntoView(); return true; } window.scrollBy(0, 700); return false; }""", pre)
                if found: break
                time.sleep(0.25)
            if not found:
                print(f'{pre} [{w} {theme}] ไม่พบกล่อง .std2 ที่มี id ขึ้นต้นด้วย {pre}'); continue
            time.sleep(2)
            info = pg.evaluate("""pre => { const s = [...document.querySelectorAll('.std2')].find(x => x.querySelector('[id^="' + pre + '"]'));
                const r = s.getBoundingClientRect(); return {top: r.top + scrollY, h: r.height, canvas: s.querySelectorAll('canvas').length,
                demos: s.querySelectorAll('[data-demo]').length, over: document.documentElement.scrollWidth - document.documentElement.clientWidth}; }""", pre)
            for y in range(int(info['top']), int(info['top'] + info['h']), 700):
                pg.evaluate(f'scrollTo(0,{y})'); time.sleep(0.15)
            time.sleep(1.5)
            el = [e for e in pg.query_selector_all('.std2') if e.query_selector(f'[id^="{pre}"]')][0]
            fn = os.path.join(out, f'site-{pre.rstrip("-")}-{w}-{theme}.png'); el.screenshot(path=fn)
            im = Image.open(fn); n = 0
            for y0 in range(0, im.height, 2400):
                n += 1; im.crop((0, y0, im.width, min(im.height, y0 + 2400))).save(fn.replace('.png', f'-p{n}.png'))
            os.remove(fn)
            print(f'{pre} [{w} {theme}] canvas={info["canvas"]}/{info["demos"]} overflow={info["over"]}px height={int(info["h"])} pieces={n} errors={errs[:3]}')
        ctx.close()
    b.close()
srv.shutdown()
