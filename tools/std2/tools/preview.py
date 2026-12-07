#!/usr/bin/env python3
"""ดูหัวข้อ .std2 บนเว็บจริงก่อนประกอบ (ไม่แตะ data/t, app.js, app.css)
ใช้:  python3 tools/std2/tools/preview.py <ไฟล์ html ที่แปลงแล้ว> [--demos <โฟลเดอร์เดโมของวิชา> ...] [--tag ชื่อ] [--out โฟลเดอร์]
- เสิร์ฟ repo · app.js = ของจริง + บล็อก STD2 ล่าสุดจาก tools/std2/js + ไฟล์เดโมของวิชา · app.css = ของจริง + บล็อก STD2 ล่าสุด
- ใส่ html ลงหน้า ติดตั้ง [data-demo] ทุกตัว + รูป figs/ พับ details ทั้งหมด
- --figs <โฟลเดอร์>: เสิร์ฟรูป .webp ของวิชาที่ยังไม่คัดลอกเข้า figs/ แทนที่ figs/<ชื่อ>
- ถ่ายภาพเต็มหน้า 390 px สว่าง และ 1280 px มืด ตัดเป็นชิ้นละ 2400 px → <out>/<tag>-390-light-pN.png, <tag>-1280-dark-pN.png
- พิมพ์ page error · การล้นแนวนอน · จำนวน canvas/data-demo · ความสูงหน้า
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, STD2, rd, with_css, app_with_demos, serve, route_app
from playwright.sync_api import sync_playwright
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

args = sys.argv[1:]
def opt(name, many=False):
    vals = []
    while name in args:
        i = args.index(name); vals.append(args[i + 1]); del args[i:i + 2]
    return vals if many else (vals[0] if vals else None)
demos = opt('--demos', many=True)
figdirs = opt('--figs', many=True)   # โฟลเดอร์รูปของวิชาที่ยังไม่อยู่ใน figs/ (เพิ่ม 8 ต.ค. 2026)
tag = opt('--tag')
out = opt('--out') or str(STD2 / 'shots')
if not args:
    print(__doc__); sys.exit(2)
fn = args[0]
tag = tag or os.path.basename(fn).split('.')[0]
body = rd(fn)
appjs = app_with_demos(demos)
appcss = with_css(rd(ROOT / 'app.css'))
os.makedirs(out, exist_ok=True)
srv, port = serve()
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, theme in ((390, 'light'), (1280, 'dark')):
        ctx = b.new_context(viewport={'width': w, 'height': 900})
        route_app(ctx, appjs, appcss)
        for fd in figdirs or []:
            for fp in __import__('glob').glob(os.path.join(fd, '*.webp')):
                data = open(fp, 'rb').read()
                ctx.route('**/figs/' + os.path.basename(fp), (lambda d: (lambda r: r.fulfill(status=200, content_type='image/webp', body=d)))(data))
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{port}/index.html', wait_until='domcontentloaded'); time.sleep(1.5)
        pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
        info = pg.evaluate("""(html) => {
            const v = document.getElementById('view') || document.querySelector('main') || document.body;
            v.innerHTML = '<div class="topic" style="padding:0 12px">' + html + '</div>';
            v.querySelectorAll('[data-demo]').forEach(d => { try { DEMOS[d.dataset.demo] && DEMOS[d.dataset.demo](d); } catch (e) { console.error(e); } });
            v.querySelectorAll('figure.ifig[data-fig] img').forEach(img => { img.src = 'figs/' + img.closest('figure').dataset.fig + '.webp'; });
            v.querySelectorAll('details').forEach(d => d.open = false);
            window.scrollTo(0, 0);
            return {demos: v.querySelectorAll('[data-demo]').length, canvas: v.querySelectorAll('canvas').length,
                    missing: [...v.querySelectorAll('[data-demo]')].filter(d => !DEMOS[d.dataset.demo]).map(d => d.dataset.demo),
                    over: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                    h: document.documentElement.scrollHeight};
        }""", body)
        time.sleep(1.5)
        full = os.path.join(out, f'{tag}-{w}-{theme}.png')
        pg.screenshot(path=full, full_page=True)
        im = Image.open(full); n = 0
        for y in range(0, im.height, 2400):
            n += 1; im.crop((0, y, im.width, min(im.height, y + 2400))).save(full.replace('.png', f'-p{n}.png'))
        os.remove(full)
        print(f'[{w} {theme}] demos={info["demos"]} canvas={info["canvas"]} missing={info["missing"]} overflow={info["over"]}px '
              f'height={info["h"]} pieces={n} → {os.path.join(out, tag)}-{w}-{theme}-pN.png')
        for e in errs[:8]: print('   ! ', e[:300])
        ctx.close()
    b.close()
srv.shutdown()
