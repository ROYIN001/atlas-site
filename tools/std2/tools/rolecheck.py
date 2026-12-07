"""ตรวจ «หนึ่งสี = หนึ่งความหมาย»: วาดกล่องละบทบาทด้วย app.css จริง แล้วอ่านสีป้ายกับพื้นที่ป้ายอยู่ ทั้งโหมดสว่างและมืด
พิมพ์ JSON บรรทัดสุดท้าย {light:{บทบาท:{color,bg,text,mode}}, dark:{…}}
  mode "text" = สีบทบาทคือสีตัวอักษรของป้าย (ป้ายพื้นโปร่ง/พื้นอ่อน) · mode "chip" = ป้ายพื้นทึบตัวอักษรขาว/ดำ → สีบทบาทคือสีพื้นป้าย"""
import json, sys
sys.path.insert(0, __file__.rsplit('tools', 1)[0] + 'tools')
from _common import serve, route_app
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print(json.dumps({"skip": "no playwright"})); sys.exit(0)

HTML = '''
<div class="std2 lay-on" id="rc" style="max-width:900px;margin:0 auto">
  <div class="blk k-sum" id="r-core"><div class="blk-l">สรุป</div><p>x</p></div>
  <div class="ru-box" id="r-src"><div class="ru-l">นิยาม</div><p lang="ru">x</p></div>
  <section class="sub" id="r-sub"><header class="sub-h"><span class="sub-no">1.1</span><h4 class="sub-t">x</h4></header>
    <p class="lead">x</p><div class="blk k-exp" id="r-exp"><p>x</p></div>
    <details class="deep" id="r-deep"><summary><span class="deep-l">เจาะลึก</span><span class="deep-t">x</span></summary><div class="deep-b"><p>x</p></div></details></section>
  <section class="sub prac"><header class="sub-h"><span class="sub-no"></span><h4 class="sub-t">x</h4></header>
    <div class="blk k-prac" id="r-prac"><div class="blk-l">ก</div><p>x</p></div></section>
  <div class="blk k-trap" id="r-trap"><div class="blk-l">กับดัก</div><p>x</p></div>
  <div class="add" id="r-ed"><div class="add-l">ผู้เรียบเรียง</div><p>x</p></div>
  <div class="ansline" id="r-ok"><span class="ans-k">คำตอบ</span><span class="ans-v">x</span></div>
  <div class="add lay-intl" id="r-subj"><div class="add-l">มุมมองสากล</div><p>x</p></div>
</div>'''

# บทบาท: (องค์ประกอบที่ป้ายอยู่, ตัวเลือกป้าย, pseudo, mode)
ROLES = {
    'core': ('#r-core', '.blk-l', None, 'text'),
    'src':  ('#r-src', '.ru-l', '::before', 'chip'),
    'exp':  ('#r-exp', None, '::before', 'text'),
    'deep': ('#r-deep', '.deep-l', None, 'chip'),
    'prac': ('#r-prac', '.blk-l', None, 'text'),
    'trap': ('#r-trap', '.blk-l', None, 'text'),
    'ed':   ('#r-ed', '.add-l', None, 'text'),
    'ok':   ('#r-ok', '.ans-k', None, 'chip'),
    'subj': ('#r-subj', '.add-l', None, 'text'),
}

JS = '''(roles) => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const rgba = c => { cx.clearRect(0,0,1,1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0,0,1,1);
    const d = cx.getImageData(0,0,1,1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (f, b) => { const a = f[3]; return [0,1,2].map(i => Math.round(f[i]*a + b[i]*(1-a))).concat([1]); };
  const bgOf = (el, pseudo) => {   // พื้นหลังจริงที่ป้ายอยู่ (ซ้อนทับจากพื้นหน้าขึ้นมา)
    const stack = [];
    if (pseudo) stack.push(rgba(getComputedStyle(el, pseudo).backgroundColor));
    for (let e = el; e; e = e.parentElement) stack.push(rgba(getComputedStyle(e).backgroundColor));
    let acc = [255,255,255,1];
    for (let i = stack.length - 1; i >= 0; i--) acc = over(stack[i], acc);
    return acc;
  };
  const out = {};
  for (const [k, [box, sel, pseudo, mode]] of Object.entries(roles)) {
    const root = document.querySelector(box);
    const el = sel ? root.querySelector(sel) : root;
    const cs = getComputedStyle(el, pseudo || undefined);
    const text = over(rgba(cs.color), bgOf(el, pseudo));
    const bg = bgOf(el, pseudo);
    out[k] = { border: getComputedStyle(root).borderLeftStyle, mode, text: text.slice(0,3), bg: bg.slice(0,3), color: (mode === 'chip' ? bg : text).slice(0,3) };
  }
  const t = document.querySelector('#rc'); cx.clearRect(0,0,1,1); cx.fillStyle = '#000'; cx.fillStyle = getComputedStyle(t).getPropertyValue('--s2-exp').trim(); cx.fillRect(0,0,1,1);
  out._exp_token = Array.from(cx.getImageData(0,0,1,1).data).slice(0,3);
  return out;
}'''


def main():
    srv, port = serve()
    res = {}
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception as e:
            print(json.dumps({"skip": "no chromium: " + str(e)[:100]})); return
        for scheme in ('light', 'dark'):
            ctx = b.new_context(viewport={'width': 1200, 'height': 900}, color_scheme=scheme)
            route_app(ctx)
            pg = ctx.new_page()
            pg.goto(f'http://127.0.0.1:{port}/index.html')
            pg.wait_for_selector('#view', state='attached')
            pg.evaluate("h => { document.body.innerHTML = h; }", HTML)
            pg.add_style_tag(content='html,body{background:var(--bg)}')
            pg.wait_for_timeout(200)
            res[scheme] = pg.evaluate(JS, {k: list(v) for k, v in ROLES.items()})
            ctx.close()
        b.close()
    srv.shutdown()
    print(json.dumps(res))


if __name__ == '__main__':
    main()
