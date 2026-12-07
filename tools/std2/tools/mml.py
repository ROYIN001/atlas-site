# -*- coding: utf-8 -*-
r"""Mini TeX-like -> MathML Core converter (no external libs) · มาตรฐานกลาง v2 (STD2).

Use from python (run from _work/navpilot/v2 or add it to sys.path):
    from mml import tex, convert
    tex(r'\Delta \vec{r} = A^{-1} \cdot \Delta \vec{F}')         # inline  <math>…</math>
    tex(r'\vec{r} = \vec{r}_0 + \Delta \vec{r}', True)            # block   <math display="block">…</math>
    convert(html)   # replaces $$…$$ (block) and $…$ (inline) inside an html string;
                    # also converts $…$ inside <script type="application/json"> safely (JSON-escaped)
Command line:
    python3 mml.py 'A^{-1}'            -> inline MathML
    python3 mml.py --block 'A^{-1}'    -> block MathML
    python3 mml.py --file in.html [out.html]   -> convert $…$ / $$…$$ in a file

Syntax (subset):
  a_b a^b a_{..}^{..}   sub/superscripts attach to the previous atom
  {..}                  group
  \frac{a}{b} \sqrt{a} \vec{r} (bar, as in the department's notation) \til{F} (tilde)
  \dot{x} \ddot{x} (time derivatives) \hat{x} (estimate) \bar{x} (= \vec)   [added 8 Oct 2026]
  \mat{a & b \\ c & d}  bracket matrix · \pmat parentheses · \vmat bars
  \t{text}  mtext      \op{cos} upright multi-letter identifier (cos, det, grad, arccos …)
  \, \; \quad \qquad  spaces
  \vbar                stretchy vertical bar (for |_{r=r0})
  \ph{KEY}             placeholder <mn>@KEY@</mn> filled later by JS (animation numbers)
  \alpha … \omega, \Delta, \partial, \cdot, \times, \ne, \approx, \le, \ge, \to, \pm, \infty, \ll, \gg
                        (or type the Unicode character directly: Δ ∂ · ≠ ≈ → …)
Numbers use decimal comma: 0,50769. '-' becomes U+2212, '*' becomes middle dot.
Upper-case Greek is upright (mathvariant="normal"), latin letters are italic.
"""
import html as _html
import json as _json
import re as _re

GREEK_UP = set('ΓΔΘΛΞΠΣΥΦΨΩ')
LETTERS = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
              'αβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΥΦΨΩ∂ϑϕϵ')
DIGITS = set('0123456789')
STRETCH = {'(': ')', '[': ']', '|': '|'}
SYMS = {'partial': '∂', 'Delta': 'Δ', 'Gamma': 'Γ', 'Theta': 'Θ', 'Lambda': 'Λ', 'Sigma': 'Σ',
        'Phi': 'Φ', 'Psi': 'Ψ', 'Omega': 'Ω', 'alpha': 'α', 'beta': 'β', 'gamma': 'γ',
        'delta': 'δ', 'epsilon': 'ε', 'varepsilon': 'ε', 'zeta': 'ζ', 'eta': 'η', 'theta': 'θ',
        'kappa': 'κ', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ', 'pi': 'π', 'rho': 'ρ',
        'sigma': 'σ', 'tau': 'τ', 'phi': 'φ', 'varphi': 'φ', 'vartheta': 'ϑ', 'chi': 'χ', 'psi': 'ψ', 'omega': 'ω',
        'cdot': '·', 'times': '×', 'ne': '≠', 'neq': '≠', 'approx': '≈', 'le': '≤', 'leq': '≤',
        'ge': '≥', 'geq': '≥', 'to': '→', 'pm': '±', 'infty': '∞', 'll': '≪', 'gg': '≫',
        'deg': '°', 'prime': '′', 'sum': '∑', 'int': '∫', 'ldots': '…', 'dots': '…',
        'equiv': '≡', 'propto': '∝', 'sim': '∼', 'rightarrow': '→', 'Rightarrow': '⇒', 'Leftrightarrow': '⇔',
        'prod': '∏', 'in': '∈', 'notin': '∉', 'leftarrow': '←', 'Leftarrow': '⇐', 'mp': '∓', 'circ': '∘',
        'nabla': '∇', 'cdots': '⋯', 'forall': '∀', 'exists': '∃', 'Pi': 'Π', 'Xi': 'Ξ', 'Upsilon': 'Υ',
        'upsilon': 'υ', 'iota': 'ι'}   # เพิ่ม 10 ต.ค. 2026 (ТАУ ทั้งวิชา: \prod \in ทำ build ล้ม)
# ชื่อฟังก์ชันตั้งตรง = เหมือน \op{…} (เพิ่ม 10 ต.ค. 2026 — ผู้เขียนใช้ \sin \cos \lg \arcsin เองบ่อย)
OPSP = '<mspace width="0.17em"/>'
OPS = {'sin', 'cos', 'tg', 'ctg', 'tan', 'cot', 'arctg', 'arcctg', 'arctan', 'arcsin', 'arccos', 'sh', 'ch', 'th',
       'sinh', 'cosh', 'tanh', 'lg', 'ln', 'log', 'exp', 'lim', 'max', 'min', 'sup', 'inf', 'det', 'arg', 'sign', 'Re', 'Im'}


def esc(s):
    return _html.escape(s, quote=False)


class P:
    def __init__(self, s):
        self.s = s
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else None

    def skip_ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' \t\n':
            self.i += 1

    def read_group(self):
        """read {...} and return parsed list, or a single atom."""
        self.skip_ws()
        if self.peek() == '{':
            self.i += 1
            items = self.seq(stop='}')
            self.i += 1  # consume }
            return row(items)
        a = self.atom()
        return a

    def read_raw(self):
        self.skip_ws()
        assert self.peek() == '{', self.s[self.i:]
        depth = 0
        start = self.i + 1
        while True:
            c = self.s[self.i]
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    break
            self.i += 1
        raw = self.s[start:self.i]
        self.i += 1
        return raw

    def cmd(self):
        self.i += 1  # backslash
        c = self.peek()
        if c in ',;!':
            self.i += 1
            w = {',': '0.17em', ';': '0.28em', '!': '0'}[c]
            return '<mspace width="%s"/>' % w
        if c == '\\':
            self.i += 1
            return ('ROWSEP',)
        # \  (ช่องว่าง) · \{ \} (ปีกกาจริง — คำขอของเซสชัน C) · \% \_ \| (เพิ่ม 10 ต.ค. 2026)
        if c == ' ':
            self.i += 1
            return '<mspace width="0.28em"/>'
        if c in '{}':
            self.i += 1
            return '<mo stretchy="false">%s</mo>' % c
        if c in '%_':
            self.i += 1
            return '<mo>%s</mo>' % c
        if c == '|':
            self.i += 1
            return '<mo stretchy="false">‖</mo>'
        j = self.i
        while self.i < len(self.s) and self.s[self.i].isalpha():
            self.i += 1
        name = self.s[j:self.i]
        if name == 'frac':
            a = self.read_group(); b = self.read_group()
            return '<mfrac>%s%s</mfrac>' % (a, b)
        if name == 'sqrt':
            a = self.read_group()
            return '<msqrt>%s</msqrt>' % a
        if name == 'vec':
            a = self.read_group()
            return '<mover accent="true">%s<mo stretchy="false">&#x00AF;</mo></mover>' % a
        if name == 'til':
            a = self.read_group()
            return '<mover accent="true">%s<mo stretchy="false">&#x02DC;</mo></mover>' % a
        if name in ('dot', 'ddot', 'hat', 'bar'):
            a = self.read_group()
            mk = {'dot': '&#x02D9;', 'ddot': '&#x00A8;', 'hat': '&#x005E;', 'bar': '&#x00AF;'}[name]
            # จุดอนุพันธ์ขนาดปกติแทบมองไม่เห็นใน Chromium + Noto Sans Math (เซสชัน B ทดสอบ 8 ต.ค.) → ขยาย 1,6 เท่า
            big = ' style="font-size:1.6em"' if name in ('dot', 'ddot') else ''
            return '<mover accent="true">%s<mo stretchy="false"%s>%s</mo></mover>' % (a, big, mk)
        if name == 't':
            raw = self.read_raw()
            return '<mtext>%s</mtext>' % esc(raw)
        if name == 'op':
            raw = self.read_raw()
            return '<mi>%s</mi><mspace width="0.17em"/>' % esc(raw)
        if name == 'ph':
            raw = self.read_raw()
            return '<mn>@%s@</mn>' % esc(raw)
        if name == 'quad':
            return '<mspace width="1em"/>'
        if name == 'qquad':
            return '<mspace width="2em"/>'
        if name == 'vbar':
            return '<mo stretchy="true" symmetric="true">|</mo>'
        if name in OPS:
            return '<mi>%s</mi><mspace width="0.17em"/>' % esc(name)
        if name in SYMS:
            ch = SYMS[name]
            if ch in LETTERS:
                if ch in GREEK_UP:
                    return '<mi mathvariant="normal">%s</mi>' % ch
                return '<mi>%s</mi>' % ch
            return '<mo>%s</mo>' % esc(ch)
        if name in ('mat', 'pmat', 'vmat'):
            raw = self.read_raw()
            return matrix(raw, {'mat': '[]', 'pmat': '()', 'vmat': '||'}[name])
        raise ValueError('unknown cmd ' + name)

    def atom(self):
        self.skip_ws()
        c = self.peek()
        if c is None:
            return ''
        if c == '\\':
            return self.cmd()
        if c == '{':
            return self.read_group()
        if c in DIGITS:
            j = self.i
            while self.i < len(self.s) and self.s[self.i] in DIGITS:
                self.i += 1
            if (self.i + 1 < len(self.s) and self.s[self.i] == ','
                    and self.s[self.i + 1] in DIGITS):
                self.i += 1
                while self.i < len(self.s) and self.s[self.i] in DIGITS:
                    self.i += 1
            return '<mn>%s</mn>' % self.s[j:self.i]
        if c in LETTERS:
            self.i += 1
            if c in GREEK_UP:
                return '<mi mathvariant="normal">%s</mi>' % c
            return '<mi>%s</mi>' % c
        self.i += 1
        m = {'-': '−', '*': '·'}.get(c, c)
        if m in '()[]':
            return '<mo stretchy="false">%s</mo>' % esc(m)
        return '<mo>%s</mo>' % esc(m)

    def seq(self, stop=None):
        items = []
        while True:
            self.skip_ws()
            c = self.peek()
            if c is None or (stop and c in stop):
                return items
            if c in '_^':
                self.i += 1
                arg = self.read_group()
                base = items.pop() if items else '<mrow></mrow>'
                if isinstance(base, tuple):
                    raise ValueError('script after rowsep')
                # ชื่อฟังก์ชันตั้งตรง (\op{} · \sin \cos …) ลงท้ายด้วยช่องว่าง — ยกกำลัง/ตัวห้อยต้องติดชื่อ ไม่ใช่ช่องว่าง
                # (เดิม \cos^2 ได้ <msup> ลูก 3 ตัว = MathML ผิด · แก้ 10 ต.ค. 2026)
                trail = ''
                if base == OPSP and items and not isinstance(items[-1], tuple) and items[-1].startswith(('<msub>', '<msup>')):
                    base, trail = items.pop(), OPSP
                elif base.endswith(OPSP) and base != OPSP:
                    base, trail = base[:-len(OPSP)], OPSP
                if c == '_':
                    if base.startswith('<msup>') and base.endswith('</msup>'):
                        inner = base[len('<msup>'):-len('</msup>')]
                        # split first child: we stored msup with two children; rebuild
                        b, sup = split2(inner)
                        items.append('<msubsup>%s%s%s</msubsup>' % (b, arg, sup))
                    else:
                        items.append('<msub>%s%s</msub>' % (base, arg))
                else:
                    if base.startswith('<msub>') and base.endswith('</msub>'):
                        inner = base[len('<msub>'):-len('</msub>')]
                        b, sub = split2(inner)
                        items.append('<msubsup>%s%s%s</msubsup>' % (b, sub, arg))
                    else:
                        items.append('<msup>%s%s</msup>' % (base, arg))
                if trail:
                    items.append(trail)
                continue
            if c == '&':
                items.append(('CELLSEP',))
                self.i += 1
                continue
            a = self.atom()
            if a == '<mo>−</mo>':
                prev = items[-1] if items else None
                if prev is None or isinstance(prev, tuple) or (prev.startswith('<mo') and not prev.endswith(')</mo>') and not prev.endswith(']</mo>')):
                    a = '<mo form="prefix">−</mo>'
            items.append(a)


def split2(inner):
    """split concatenation of two MathML elements into (first, second)."""
    depth = 0
    i = 0
    n = len(inner)
    while i < n:
        if inner.startswith('</', i):
            depth -= 1
            i = inner.index('>', i) + 1
            if depth == 0:
                return inner[:i], inner[i:]
            continue
        if inner[i] == '<':
            j = inner.index('>', i)
            selfclose = inner[j - 1] == '/'
            if not selfclose:
                depth += 1
            i = j + 1
            if selfclose and depth == 0:
                return inner[:i], inner[i:]
            continue
        i += 1
    raise ValueError('split2 failed: ' + inner)


def row(items):
    items = [x for x in items if not isinstance(x, tuple)]
    if len(items) == 1:
        return items[0]
    return '<mrow>%s</mrow>' % ''.join(items)


def matrix(raw, br):
    p = P(raw)
    items = p.seq()
    rows = [[[]]]
    for it in items:
        if isinstance(it, tuple) and it[0] == 'ROWSEP':
            rows.append([[]])
        elif isinstance(it, tuple) and it[0] == 'CELLSEP':
            rows[-1].append([])
        else:
            rows[-1][-1].append(it)
    out = []
    for r in rows:
        if r == [[]]:
            continue
        out.append('<mtr>%s</mtr>' % ''.join('<mtd>%s</mtd>' % ''.join(c) for c in r))
    l, r_ = br[0], br[1]
    return ('<mrow><mo>%s</mo><mtable>%s</mtable><mo>%s</mo></mrow>'
            % (esc(l), ''.join(out), esc(r_)))


def tex(s, display=False):
    p = P(s)
    items = p.seq()
    body = ''.join(x for x in items if not isinstance(x, tuple))
    attr = ' display="block"' if display else ''
    return '<math%s>%s</math>' % (attr, body)


_JSON_SCRIPT = _re.compile(r'(<script type="application/json"[^>]*>)(.*?)(</script>)', _re.S)


def _conv_text(s):
    s = _re.sub(r'\$\$(.+?)\$\$', lambda m: tex(m.group(1), True), s, flags=_re.S)
    return _re.sub(r'\$(.+?)\$', lambda m: tex(m.group(1), False), s, flags=_re.S)


def _conv_obj(o):
    if isinstance(o, str):
        return _conv_text(o)
    if isinstance(o, list):
        return [_conv_obj(x) for x in o]
    if isinstance(o, dict):
        return {k: _conv_obj(v) for k, v in o.items()}
    return o


def convert_json(text):
    """JSON text -> JSON text with $…$ converted inside every string value (quotes escaped by json)."""
    data = _conv_obj(_json.loads(text))
    return _json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def convert(html):
    """Convert $$…$$ / $…$ in an html string. JSON blocks (<script type="application/json">)
    are parsed and re-serialised so the MathML quotes stay valid JSON."""
    keep = []

    def stash(m):
        keep.append(m.group(1) + convert_json(m.group(2)) + m.group(3))
        return '\x00%d\x00' % (len(keep) - 1)
    html = _JSON_SCRIPT.sub(stash, html)
    html = _conv_text(html)
    return _re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], html)


if __name__ == '__main__':
    import sys
    a = sys.argv[1:]
    if not a:
        print(tex(r'\Delta \vec{r} = \mat{\Delta X \\ \Delta Y \\ \Delta Z} = \vec{r} - \vec{r}_0', True))
        print(tex(r'\Delta F_i = \til{F}_i - F_i(X_0, Y_0, Z_0)'))
        print(tex(r'x_0^2 + \frac{\partial F}{\partial X}'))
    elif a[0] == '--file':
        src = open(a[1], encoding='utf-8').read()
        out = convert(src)
        if len(a) > 2:
            open(a[2], 'w', encoding='utf-8').write(out)
        else:
            sys.stdout.write(out)
    elif a[0] == '--block':
        print(tex(' '.join(a[1:]), True))
    else:
        print(tex(' '.join(a), False))
