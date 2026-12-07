"""ตัวช่วยร่วมของเครื่องมือมาตรฐานกลาง v2 (STD2) — ใช้ได้ทั้งบนคลาวด์และเครื่องเจ้าของงาน (หา repo จากตำแหน่งไฟล์นี้)"""
import glob, os, re, threading, http.server, socketserver, functools, subprocess, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]          # <repo>/tools/std2/tools/_common.py → <repo>
STD2 = ROOT / 'tools' / 'std2'
APPM = '/* ================= APP ================= */'
CSS_A = '/* ===== STD2 CSS BEGIN (มาตรฐานกลาง v2 · namespace .std2 · ต้นฉบับ tools/std2/std2.css — แก้ที่นั่นแล้วรัน tools/std2/tools/integrate.py) ===== */'
CSS_B = '/* ===== STD2 CSS END ===== */'
JS_A = '/* ===== STD2 JS BEGIN (มาตรฐานกลาง v2: window.STEPS2 · quiz2 · data-jump2 · ต้นฉบับ tools/std2/js/ — แก้ที่นั่นแล้วรัน tools/std2/tools/integrate.py) ===== */'
JS_B = '/* ===== STD2 JS END ===== */'
OLD_CSS = ('/* ===== СН ЛА v2 CSS BEGIN', '/* ===== СН ЛА v2 CSS END ===== */')   # ชื่อบล็อกก่อนยกเป็นมาตรฐานกลาง


def rd(p):
    return Path(p).read_text(encoding='utf8')


def css_block():
    return CSS_A + '\n' + rd(STD2 / 'std2.css').strip() + '\n' + CSS_B


def js_block():
    parts = [JS_A]
    for f in ('core.js', 'quiz.js'):
        parts.append('/* --- tools/std2/js/' + f + ' --- */\n' + rd(STD2 / 'js' / f).strip())
    parts.append('Object.assign(DEMOS, window.STD2DEMOS || {});')
    parts.append(JS_B)
    return '\n'.join(parts)


def _span(s, a_prefix, b):
    """คืน (i, j) ของบล็อกที่ขึ้นต้นด้วย a_prefix และจบที่ b (รวม b) หรือ None"""
    if a_prefix not in s:
        return None
    assert s.count(a_prefix) == 1, 'พบจุดเริ่มบล็อกมากกว่าหนึ่ง: ' + a_prefix
    i = s.index(a_prefix)
    j = s.index(b, i) + len(b)
    return i, j


def with_css(s):
    """app.css เดิม → app.css ที่มีบล็อก STD2 ล่าสุด (แทนที่ในตำแหน่งเดิม · ถ้ายังไม่มีต่อท้ายไฟล์)"""
    blk = css_block()
    for a, b in ((CSS_A.split(' (')[0], CSS_B), OLD_CSS):
        sp = _span(s, a, b)
        if sp:
            return s[:sp[0]] + blk + s[sp[1]:]
    return s.rstrip('\n') + '\n' + blk + '\n'


def with_js(s):
    """app.js เดิม → app.js ที่มีบล็อก STD2 ล่าสุด (แทนที่ในตำแหน่งเดิม · ถ้ายังไม่มีวางก่อน APP marker)"""
    blk = js_block()
    sp = _span(s, JS_A.split(' (')[0], JS_B)
    if sp:
        return s[:sp[0]] + blk + s[sp[1]:]
    assert s.count(APPM) == 1
    k = s.index(APPM)
    return s[:k] + blk + '\n' + s[k:]


def demo_files(dirs):
    out = []
    for d in dirs or []:
        out += sorted(glob.glob(os.path.join(d, '*.js')))
    return out


def app_with_demos(dirs):
    """app.js สำหรับพรีวิว: บล็อก STD2 ล่าสุด + ไฟล์เดโมของวิชาจากโฟลเดอร์ที่ให้ (ทับ key เดิม)"""
    s = with_js(rd(ROOT / 'app.js'))
    extra = ''.join('\n/* --- ' + os.path.basename(f) + ' --- */\n' + rd(f) + '\n' for f in demo_files(dirs))
    extra += '\nObject.keys(window).filter(k => /^[A-Z0-9_]+DEMOS$/.test(k)).forEach(k => Object.assign(DEMOS, window[k]));\n'
    k = s.index(APPM)
    return s[:k] + extra + s[k:]


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def route_app(ctx, appjs=None, appcss=None):
    """ดัก fonts (ไม่งั้นช้า 13 วินาที) และแทน app.js / app.css ด้วยฉบับพรีวิว"""
    ctx.route('**/fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    if appjs is not None:
        ctx.route('**/app.js*', lambda r: r.fulfill(status=200, content_type='application/javascript', body=appjs))
    if appcss is not None:
        ctx.route('**/app.css*', lambda r: r.fulfill(status=200, content_type='text/css', body=appcss))


def demo_keys(dirs=()):
    """key ที่ลงทะเบียนได้ทั้งหมด: DEMOS ของ app.js + บล็อก STD2 ล่าสุด + ไฟล์เดโมของวิชา (รันใน node vm เหมือน tests/audit-integrity)"""
    src = with_js(rd(ROOT / 'app.js'))
    src = src[:src.index(APPM)] + ''.join('\n' + rd(f) + '\n' for f in demo_files(dirs))
    js = r'''
const vm = require('vm'); const fs = require('fs');
const src = fs.readFileSync(0, 'utf8');
const ctx = vm.createContext({ window: { matchMedia: () => ({ matches: false }) } });
const r = vm.runInContext(src + '\n;(() => { const k = new Set(Object.keys(DEMOS));' +
  ' for (const n of Object.keys(window)) if (/^[A-Z0-9_]+DEMOS$/.test(n)) Object.keys(window[n]).forEach(x => k.add(x));' +
  ' return JSON.stringify([...k]); })()', ctx, { timeout: 5000 });
process.stdout.write(r);'''
    out = subprocess.run(['node', '-e', js], input=src, capture_output=True, text=True, encoding='utf8')
    if out.returncode:
        raise RuntimeError('demo_keys: ' + out.stderr[-600:])
    return set(json.loads(out.stdout))
