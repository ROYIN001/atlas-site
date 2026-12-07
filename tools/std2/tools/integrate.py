#!/usr/bin/env python3
"""ประกอบชุดกลาง STD2 เข้า repo (รันซ้ำได้ — แทนที่เฉพาะบล็อกของตัวเอง ไบต์นอกบล็อกไม่เปลี่ยน)
ใช้:  python3 tools/std2/tools/integrate.py [--check]
- app.css: บล็อก /* ===== STD2 CSS BEGIN … END */ จาก tools/std2/std2.css
           (ถ้ายังเป็นบล็อกชื่อเดิม «СН ЛА v2 CSS» จะถูกแทนที่ในตำแหน่งเดิม)
- app.js : บล็อก /* ===== STD2 JS BEGIN … END */ จาก tools/std2/js/core.js + quiz.js + Object.assign(DEMOS, window.STD2DEMOS)
           วางก่อน /* ================= APP ================= */
- --check: ไม่เขียนไฟล์ แค่บอกว่าบล็อกใน repo ตรงกับต้นฉบับหรือไม่
แก้ CSS/JS กลางแล้ว ทุกวิชาที่ใช้ .std2 ได้ผลพร้อมกัน — ตรวจทุกวิชานั้นด้วย src/verify.py
"""
import sys, subprocess
from _common import ROOT, rd, with_css, with_js, CSS_A, CSS_B, JS_A, JS_B

check = '--check' in sys.argv
changed = []
for name, fn, a, b in (('app.css', with_css, CSS_A, CSS_B), ('app.js', with_js, JS_A, JS_B)):
    p = ROOT / name
    s = rd(p)
    t = fn(s)
    # ไบต์นอกบล็อกต้องเหมือนเดิม
    i = t.index(a); j = t.index(b, i) + len(b)
    outside_new = t[:i] + t[j:]
    pre = a.split(' (')[0]
    if pre in s:
        i0 = s.index(pre); j0 = s.index(b, i0) + len(b)
    elif name == 'app.css' and '/* ===== СН ЛА v2 CSS BEGIN' in s:
        i0 = s.index('/* ===== СН ЛА v2 CSS BEGIN'); j0 = s.index('/* ===== СН ЛА v2 CSS END ===== */') + len('/* ===== СН ЛА v2 CSS END ===== */')
    else:
        i0 = j0 = None
    if i0 is not None:
        assert outside_new == s[:i0] + s[j0:], name + ': ไบต์นอกบล็อกเปลี่ยน'
    if t != s:
        changed.append(name)
        if not check:
            p.write_text(t, encoding='utf8')
print(('ต่างจากต้นฉบับ: ' if check else 'เขียนแล้ว: ') + (', '.join(changed) or 'ไม่มี (ตรงกับต้นฉบับแล้ว)'))
if not check:
    r = subprocess.run(['node', '--check', str(ROOT / 'app.js')], capture_output=True, text=True)
    print('node --check app.js', 'OK' if r.returncode == 0 else r.stderr[:600])
    sys.exit(r.returncode)
sys.exit(1 if changed else 0)
