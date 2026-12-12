#!/usr/bin/env python3
"""Click Cabs illustration engine.

Draws every illustration on the site as original, layered flat-vector art
(no stock photos). Run:  python3 tools/art.py   ->  images/art/*.svg

Each scene is composed from small primitives (sky, sun, mountains, skyline,
sea, sea link, palms, airport, temple, dunes, cars ...). Elements that the
site animates carry a class (cc-car, cc-plane, cc-twinkle, cc-cloud, cc-wheel)
so css/cc.css can move them; the files also look complete when static.
"""
import math, os, random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'images', 'art')
W, H = 1200, 800

INK = '#0b0b0b'
SUN = '#f5a200'

# ---------------------------------------------------------------- helpers
class S:
    """A tiny SVG builder."""
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.defs, self.body, self.n = [], [], 0
    def id(self, p='g'):
        self.n += 1
        return f'{p}{self.n}'
    def lin(self, stops, x1=0, y1=0, x2=0, y2=1):
        i = self.id('l')
        st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a != 1 else '') + '/>' for o, c, a in
                     [(s + (1,))[:3] for s in stops])
        self.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>')
        return f'url(#{i})'
    def rad(self, stops, cx=.5, cy=.5, r=.5):
        i = self.id('r')
        st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a != 1 else '') + '/>' for o, c, a in
                     [(s + (1,))[:3] for s in stops])
        self.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{st}</radialGradient>')
        return f'url(#{i})'
    def add(self, s): self.body.append(s)
    def svg(self, title=''):
        t = f'<title>{title}</title>' if title else ''
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'preserveAspectRatio="xMidYMid slice" role="img">{t}<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')

def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')

def smooth(points, close=True):
    """Catmull-Rom through points -> cubic path."""
    p = points
    d = f'M{f(p[0][0])} {f(p[0][1])}'
    for i in range(len(p) - 1):
        p0 = p[i - 1] if i > 0 else p[i]
        p1, p2 = p[i], p[i + 1]
        p3 = p[i + 2] if i + 2 < len(p) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f' C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}'
    return d

# ---------------------------------------------------------------- primitives
def sky(s, top, bottom, mid=None):
    stops = [(0, top), (1, bottom)] if not mid else [(0, top), (.55, mid), (1, bottom)]
    s.add(f'<rect width="{s.w}" height="{s.h}" fill="{s.lin(stops)}"/>')

def stars(s, n=70, ymax=380, seed=1):
    r = random.Random(seed)
    for _ in range(n):
        x, y, rr = r.uniform(0, s.w), r.uniform(0, ymax), r.choice([.8, 1, 1.2, 1.6])
        cls = ' class="cc-twinkle"' if r.random() < .3 else ''
        s.add(f'<circle{cls} cx="{f(x)}" cy="{f(y)}" r="{rr}" fill="#fff" opacity="{r.uniform(.35, .9):.2f}" style="animation-delay:{r.uniform(0, 4):.1f}s"/>')

def sun(s, x, y, r, c=SUN, glow=True):
    if glow:
        s.add(f'<circle cx="{x}" cy="{y}" r="{r * 3.2}" fill="{s.rad([(0, c, .45), (1, c, 0)])}"/>')
    s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

def moon(s, x, y, r=26):
    s.add(f'<circle cx="{x}" cy="{y}" r="{r * 2.6}" fill="{s.rad([(0, "#fff", .18), (1, "#fff", 0)])}"/>')
    s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fdf6e3"/><circle cx="{x + r * .45}" cy="{y - r * .25}" r="{r * .9}" fill="none"/>')

def cloud(s, x, y, sc=1, c='#fff', o=.85, anim=True):
    cls = ' class="cc-cloud"' if anim else ''
    s.add(f'<g{cls} opacity="{o}" transform="translate({x} {y}) scale({sc})">'
          f'<rect x="0" y="18" width="190" height="34" rx="17" fill="{c}"/>'
          f'<circle cx="62" cy="22" r="30" fill="{c}"/><circle cx="112" cy="14" r="38" fill="{c}"/><circle cx="150" cy="28" r="22" fill="{c}"/></g>')

def ridge(s, base, amp, color, seed, peaks=7, sharp=False, jag=.35, top=None):
    r = random.Random(seed)
    pts = [(-40, base)]
    n = peaks * 2
    for i in range(n + 1):
        x = -40 + (s.w + 80) * i / n
        y = base - (amp * r.uniform(.55, 1) if i % 2 else amp * r.uniform(0, jag))
        pts.append((x, y))
    if sharp:
        d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts)
    else:
        d = smooth(pts)
    bottom = s.h if top is None else top
    d += f' L{s.w + 40} {bottom} L-40 {bottom} Z'
    s.add(f'<path d="{d}" fill="{color}"/>')

def hills(s, base, amp, color, seed, n=4):
    ridge(s, base, amp, color, seed, peaks=n, sharp=False, jag=.6)

def skyline(s, base, color, seed, hmin=60, hmax=260, lit=None, x0=-20, x1=None, wmin=34, wmax=90, density=.5, antenna=.2):
    r = random.Random(seed)
    x1 = s.w + 20 if x1 is None else x1
    x = x0
    out = []
    win = []
    while x < x1:
        bw = r.uniform(wmin, wmax)
        bh = r.uniform(hmin, hmax)
        top = base - bh
        kind = r.random()
        if kind < .12:   # stepped tower
            out.append(f'M{f(x)} {base} V{f(top + 30)} H{f(x + bw * .2)} V{f(top)} H{f(x + bw * .8)} V{f(top + 30)} H{f(x + bw)} V{base} Z')
        elif kind < .22:  # slanted roof
            out.append(f'M{f(x)} {base} V{f(top + 24)} L{f(x + bw)} {f(top)} V{base} Z')
        else:
            out.append(f'M{f(x)} {base} V{f(top)} H{f(x + bw)} V{base} Z')
        if r.random() < antenna:
            out.append(f'M{f(x + bw / 2 - 1.5)} {f(top)} v-{r.randint(18, 40)} h3 V{f(top)} Z')
        if lit:
            for wy in range(int(top + 14), int(base - 10), 16):
                for wx in range(int(x + 7), int(x + bw - 8), 12):
                    if r.random() < density:
                        cls = 'cc-twinkle ' if r.random() < .04 else ''
                        win.append(f'<rect class="{cls}w" x="{wx}" y="{wy}" width="5" height="7" style="animation-delay:{r.uniform(0, 5):.1f}s"/>')
        x += bw + r.uniform(-4, 6)
    s.add(f'<path d="{" ".join(out)}" fill="{color}"/>')
    if win:
        s.add(f'<g fill="{lit}" opacity=".9">{"".join(win)}</g>')

def water(s, y, top, bottom, shine='#fff', seed=3, lines=26):
    s.add(f'<rect x="0" y="{y}" width="{s.w}" height="{s.h - y}" fill="{s.lin([(0, top), (1, bottom)])}"/>')
    r = random.Random(seed)
    g = []
    for _ in range(lines):
        yy = r.uniform(y + 8, s.h - 10)
        ww = r.uniform(30, 160) * (0.4 + (yy - y) / (s.h - y))
        xx = r.uniform(0, s.w)
        g.append(f'<rect x="{f(xx)}" y="{f(yy)}" width="{f(ww)}" height="2" rx="1"/>')
    s.add(f'<g fill="{shine}" opacity=".22">{"".join(g)}</g>')

def reflection(s, x, y, w, c=SUN, h=260):
    s.add(f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" fill="{s.lin([(0, c, .55), (1, c, 0)])}"/>')
    r = random.Random(x)
    for i in range(14):
        yy = y + 8 + i * h / 16
        ww = w * r.uniform(.3, 1) * (1 - i / 18)
        s.add(f'<rect x="{f(x - ww / 2)}" y="{f(yy)}" width="{f(ww)}" height="3" rx="1.5" fill="{c}" opacity="{.7 - i * .04:.2f}"/>')

def sealink(s, x0, x1, deck, color, cable=None):
    cable = cable or color
    s.add(f'<rect x="{x0}" y="{deck}" width="{x1 - x0}" height="9" fill="{color}"/>')
    for px in range(x0 + 40, x1, 70):
        s.add(f'<rect x="{px}" y="{deck + 9}" width="6" height="40" fill="{color}" opacity=".8"/>')
    for pyl in (x0 + (x1 - x0) * .38, x0 + (x1 - x0) * .7):
        top = deck - 170
        s.add(f'<path d="M{f(pyl - 16)} {deck} L{f(pyl - 3)} {top} h6 L{f(pyl + 16)} {deck} h-7 L{f(pyl)} {top + 60} L{f(pyl - 9)} {deck} Z" fill="{color}"/>')
        lines = []
        for k in range(1, 10):
            for sgn in (-1, 1):
                lines.append(f'M{f(pyl)} {f(top + 10 + k * 5)} L{f(pyl + sgn * k * 22)} {deck}')
        s.add(f'<path d="{" ".join(lines)}" stroke="{cable}" stroke-width="1.4" fill="none" opacity=".75"/>')

def palm(s, x, y, h=220, c='#0f2a1f', lean=1, sc=1):
    tx, ty = x + lean * 40 * sc, y - h * sc
    trunk = f'M{x - 7 * sc} {y} Q{x + lean * 10 * sc} {y - h * .5 * sc} {tx - 3 * sc} {ty} L{tx + 4 * sc} {ty} Q{x + lean * 22 * sc} {y - h * .5 * sc} {x + 7 * sc} {y} Z'
    fr = []
    for a in (-160, -125, -95, -60, -25, 10, 35):
        rad = math.radians(a)
        L = 95 * sc
        ex, ey = tx + math.cos(rad) * L, ty + math.sin(rad) * L * .55 + 30 * sc
        mx, my = tx + math.cos(rad) * L * .5, ty + math.sin(rad) * L * .5 - 18 * sc
        fr.append(f'M{f(tx)} {f(ty)} Q{f(mx)} {f(my)} {f(ex)} {f(ey)} Q{f(mx + 6 * sc)} {f(my + 14 * sc)} {f(tx)} {f(ty + 6 * sc)} Z')
    s.add(f'<path d="{trunk}" fill="{c}"/><path d="{" ".join(fr)}" fill="{c}"/>')

def tree(s, x, y, r=40, c='#1f6f3f', trunk='#3b2a1a'):
    s.add(f'<rect x="{x - 4}" y="{y - r * .6}" width="8" height="{r * .6 + 2}" fill="{trunk}"/>'
          f'<circle cx="{x}" cy="{y - r * 1.2}" r="{r}" fill="{c}"/><circle cx="{x - r * .55}" cy="{y - r * .85}" r="{r * .62}" fill="{c}"/>'
          f'<circle cx="{x + r * .55}" cy="{y - r * .85}" r="{r * .62}" fill="{c}"/>')

def pine(s, x, y, h=90, c='#174d33'):
    s.add(f'<path d="M{x} {y - h} L{x + h * .32} {y - h * .25} H{x + 4} V{y} H{x - 4} V{y - h * .25} H{x - h * .32} Z" fill="{c}"/>')

def flat_road(s, y, h=110, c='#2a2a2a', dash='#f5f5f5', curb='#555'):
    s.add(f'<rect x="0" y="{y}" width="{s.w}" height="{h}" fill="{c}"/>'
          f'<rect x="0" y="{y}" width="{s.w}" height="6" fill="{curb}"/>'
          f'<path class="cc-lane" d="M0 {y + h / 2} H{s.w}" stroke="{dash}" stroke-width="5" stroke-dasharray="46 34" opacity=".75"/>')

def winding_road(s, horizon, c='#2b2b2b', edge='#e9e9e9', dash=SUN, x_far=640, bend=1):
    """A road that winds from the bottom of the frame to the horizon."""
    cx = [s.w * .5, s.w * .5 + 220 * bend, s.w * .5 - 120 * bend, x_far]
    ys = [s.h + 20, s.h - (s.h - horizon) * .35, s.h - (s.h - horizon) * .72, horizon]
    ws = [520, 260, 110, 10]
    left = [(cx[i] - ws[i] / 2, ys[i]) for i in range(4)]
    right = [(cx[i] + ws[i] / 2, ys[i]) for i in range(4)][::-1]
    d = smooth(left, close=False) + ' L' + smooth(right, close=False)[1:] + ' Z'
    s.add(f'<path d="{d}" fill="{c}"/>')
    mid = [(cx[i], ys[i]) for i in range(4)]
    s.add(f'<path class="cc-lane" d="{smooth(mid, False)}" stroke="{dash}" stroke-width="5" fill="none" stroke-dasharray="26 22" opacity=".9"/>')
    s.add(f'<path d="{smooth(left, False)}" stroke="{edge}" stroke-width="3" fill="none" opacity=".55"/>'
          f'<path d="{smooth(right[::-1], False)}" stroke="{edge}" stroke-width="3" fill="none" opacity=".55"/>')
    return mid

# ---------------------------------------------------------------- cars (side view, facing right)
# 420 x 170 canvas, ground at y=152
CARS = {
    # body silhouette, window outline, wheel x positions, b-pillars, lamp y
    'sedan': dict(
        body='M392 134 C399 128 400 114 396 104 C392 96 380 92 300 86 L286 84 C270 70 252 52 232 48 C210 44 170 44 156 47 C136 52 120 66 104 80 C80 82 52 84 40 90 C30 96 26 110 28 132 Z',
        win='M280 86 C266 74 250 58 232 54 C212 50 176 50 162 53 C148 58 136 70 124 84 Z', wheels=(96, 318), pillars=(200,), lamp=100, hood=300),
    'hatch': dict(
        body='M384 134 C390 126 390 110 386 100 C382 92 370 88 330 84 L316 82 C300 62 280 40 264 34 C240 28 140 28 112 30 C88 34 72 44 62 60 C56 74 52 100 52 132 Z',
        win='M308 84 C294 66 276 46 262 40 C242 35 150 35 122 37 C104 40 92 50 86 62 L80 84 Z', wheels=(110, 314), pillars=(170, 232), lamp=98, hood=330),
    'mpv': dict(
        body='M394 134 C400 126 401 112 396 100 C392 92 378 88 312 84 L298 82 C282 64 262 46 244 42 C218 36 110 36 76 40 C56 44 44 56 38 74 C34 92 32 112 34 132 Z',
        win='M292 84 C278 68 260 52 244 48 C222 43 118 43 88 46 C72 49 62 58 58 70 L54 84 Z', wheels=(98, 322), pillars=(150, 214), lamp=98, hood=312),
    'suv': dict(
        body='M396 136 C402 126 404 110 399 96 C394 86 380 82 316 78 L302 76 C288 56 270 38 252 33 C226 26 106 26 70 30 C50 34 38 46 34 64 C30 86 30 112 32 134 Z',
        win='M296 78 C282 60 266 44 250 40 C228 34 116 34 84 37 C66 40 56 50 52 62 L48 78 Z', wheels=(100, 326), pillars=(146, 212), lamp=92, hood=316),
    'van': dict(
        body='M400 134 C404 124 404 104 400 92 C396 82 388 76 380 72 L366 34 C362 24 354 20 344 20 L40 20 C26 20 18 28 18 42 L18 134 Z',
        win='M362 72 L346 34 C344 30 340 28 336 28 L314 28 L314 72 Z', wheels=(86, 334), pillars=(), lamp=90, hood=380,
        side='M46 36 H296 V70 H46 Z'),
}

def car_group(kind, color='#ffffff', shade='#d9d9d9', glass='#1d2733', accent=SUN, plate=True):
    c = CARS[kind]
    w1, w2 = c['wheels']
    parts = []
    parts.append(f'<ellipse cx="210" cy="156" rx="200" ry="9" fill="#000" opacity=".22"/>')
    # wheel wells (dark) behind body
    parts.append(f'<path d="{c["body"]}" fill="{color}"/>')
    # lower body shade
    parts.append(f'<clipPath id="cb-{kind}"><path d="{c["body"]}"/></clipPath>')
    parts.append(f'<rect clip-path="url(#cb-{kind})" x="0" y="112" width="420" height="40" fill="{shade}"/>')
    parts.append(f'<rect clip-path="url(#cb-{kind})" x="0" y="108" width="420" height="5" fill="{accent}"/>')
    # highlight
    parts.append(f'<rect clip-path="url(#cb-{kind})" x="0" y="{c["lamp"] - 14}" width="420" height="3" fill="#fff" opacity=".55"/>')
    parts.append(f'<path d="{c["win"]}" fill="{glass}"/>')
    if 'side' in c:
        xs = [46, 96, 146, 196, 246]
        parts.append(''.join(f'<rect x="{x}" y="36" width="44" height="32" rx="5" fill="{glass}"/>' for x in xs))
    for p in c['pillars']:
        parts.append(f'<rect clip-path="url(#cb-{kind})" x="{p - 4}" y="20" width="8" height="70" fill="{color}"/>')
    # door seams + handles
    if kind != 'van':
        seams = c['pillars'] or (200,)
        for p in seams:
            parts.append(f'<path d="M{p} 88 V128" stroke="#000" stroke-opacity=".18" stroke-width="2"/>')
            parts.append(f'<rect x="{p + 14}" y="96" width="18" height="4" rx="2" fill="#000" opacity=".3"/>')
    else:
        parts.append('<path d="M314 74 V128 M250 74 V128" stroke="#000" stroke-opacity=".18" stroke-width="2"/>')
    # lights
    parts.append(f'<path d="M{388 if kind != "van" else 396} {c["lamp"]} q10 2 10 10 h-12 z" fill="#fff8d6"/>')
    parts.append(f'<rect x="{30 if kind not in ("hatch",) else 52}" y="{c["lamp"] - 2}" width="8" height="14" rx="3" fill="#e0453a"/>')
    # mirror
    # plate (brand yellow)
    if plate:
        parts.append(f'<rect x="{(30 if kind != "hatch" else 52) - 2}" y="118" width="6" height="10" fill="{accent}"/>')
    # wheels
    for wx in (w1, w2):
        parts.append(f'<circle cx="{wx}" cy="128" r="31" fill="#121212"/>')
        parts.append(f'<g class="cc-wheel"><circle cx="{wx}" cy="128" r="25" fill="#1f1f1f"/>'
                     f'<circle cx="{wx}" cy="128" r="15" fill="#bdbdbd"/>'
                     f'<path d="M{wx - 15} 128 H{wx + 15} M{wx} 113 V143 M{wx - 10.6} 117.4 L{wx + 10.6} 138.6 M{wx + 10.6} 117.4 L{wx - 10.6} 138.6" stroke="#7a7a7a" stroke-width="3"/>'
                     f'<circle cx="{wx}" cy="128" r="4" fill="#555"/></g>')
    return ''.join(parts)

def car(s, x, y, kind='mpv', sc=1, color='#ffffff', shade='#d9d9d9', flip=False, cls='cc-car', glass='#1d2733'):
    """Place a car with its ground line at y."""
    fx = f' translate({420 * sc} 0) scale(-1 1)' if flip else ''
    s.add(f'<g class="{cls}"><g transform="translate({x} {y - 156 * sc}) scale({sc}){fx}">{car_group(kind, color, shade, glass)}</g></g>')

def write_car(name, kind, color='#ffffff', shade='#dcdcdc'):
    s = S(420, 170)
    s.add(car_group(kind, color, shade))
    save(name, s, f'Illustration of a {name.replace("-", " ")}', viewbox_fit=True, still=True)

# ---------------------------------------------------------------- landmarks
def plane(s, x, y, sc=1, c='#ffffff', cls='cc-plane', rot=-12):
    s.add(f'<g class="{cls}"><g transform="translate({x} {y}) rotate({rot}) scale({sc})">'
          f'<path d="M0 0 C40 -8 180 -10 220 -6 C238 -4 246 4 238 10 C230 14 200 14 180 14 L30 14 C14 14 2 8 0 0 Z" fill="{c}"/>'
          f'<path d="M120 2 L70 -56 H92 L160 2 Z M110 12 L70 58 H92 L150 12 Z" fill="{c}"/>'
          f'<path d="M18 2 L4 -34 H18 L44 0 Z" fill="{c}"/>'
          f'<path d="M210 -2 h14 l6 6 h-20z" fill="#1d2733"/>'
          + ''.join(f'<circle cx="{60 + i * 14}" cy="2" r="2.6" fill="#1d2733"/>' for i in range(10)) +
          f'<rect x="20" y="9" width="200" height="2" fill="{SUN}"/></g></g>')

def control_tower(s, x, base, h=300, c='#e8e8e8', glass='#2b3b4d'):
    s.add(f'<path d="M{x - 14} {base} L{x - 9} {base - h + 60} H{x + 9} L{x + 14} {base} Z" fill="{c}"/>'
          f'<path d="M{x - 46} {base - h + 60} L{x - 36} {base - h + 20} H{x + 36} L{x + 46} {base - h + 60} Z" fill="{c}"/>'
          f'<path d="M{x - 38} {base - h + 52} L{x - 31} {base - h + 26} H{x + 31} L{x + 38} {base - h + 52} Z" fill="{glass}"/>'
          f'<rect x="{x - 28}" y="{base - h + 6}" width="56" height="14" rx="4" fill="{c}"/>'
          f'<rect x="{x - 2}" y="{base - h - 26}" width="4" height="32" fill="{c}"/><circle cx="{x}" cy="{base - h - 28}" r="4" fill="#e0453a" class="cc-blink"/>')

def terminal(s, x0, x1, base, h=120, c='#f2f2f2', glass='#22384d', roof='#d6d6d6'):
    s.add(f'<path d="M{x0} {base} V{base - h} Q{(x0 + x1) / 2} {base - h - 70} {x1} {base - h} V{base} Z" fill="{roof}"/>')
    s.add(f'<rect x="{x0 + 14}" y="{base - h + 6}" width="{x1 - x0 - 28}" height="{h - 6}" fill="{glass}"/>')
    g = []
    for gx in range(int(x0 + 14), int(x1 - 14), 34):
        g.append(f'M{gx} {base - h + 6} V{base}')
    for gy in range(int(base - h + 30), int(base), 28):
        g.append(f'M{x0 + 14} {gy} H{x1 - 14}')
    s.add(f'<path d="{" ".join(g)}" stroke="{c}" stroke-width="2" opacity=".5"/>')
    s.add(f'<rect x="{x0 - 10}" y="{base - 16}" width="{x1 - x0 + 20}" height="16" fill="{c}"/>')

def temple(s, x, base, sc=1, c='#7a2f12', light='#ffcf6b'):
    def p(*a): return ' '.join(f(v * sc) for v in a)
    s.add(f'<g transform="translate({x} {base})">'
          f'<rect x="{f(-150 * sc)}" y="{f(-120 * sc)}" width="{f(300 * sc)}" height="{f(120 * sc)}" fill="{c}"/>'
          f'<path d="M{p(-110, -120)} C{p(-110, -220, 110, -220, 110, -120)} Z" fill="{c}"/>'
          f'<rect x="{f(-6 * sc)}" y="{f(-260 * sc)}" width="{f(12 * sc)}" height="{f(70 * sc)}" fill="{c}"/>'
          f'<path d="M{p(0, -300)} L{p(28, -282)} L{p(0, -264)} Z" fill="{SUN}"/>'
          f'<path d="M{p(-36, 0)} V{p(0, -70)} Q{p(0, -100, 36, -70)} V0 Z" fill="{light}" opacity=".95"/>'
          + ''.join(f'<rect x="{f((-140 + i * 40) * sc)}" y="{f(-100 * sc)}" width="{f(14 * sc)}" height="{f(28 * sc)}" rx="{f(7 * sc)}" fill="{light}" opacity=".85"/>' for i in range(8) if i not in (3, 4)) +
          '</g>')

def fort(s, x0, x1, base, h=120, c='#9c5a2c'):
    d = f'M{x0} {base} V{base - h}'
    x = x0
    while x < x1:
        d += f' H{x + 14} V{base - h - 14} H{x + 28} V{base - h}'
        x += 28
    d += f' H{x1} V{base} Z'
    s.add(f'<path d="{d}" fill="{c}"/>')
    for tx in (x0 + 30, (x0 + x1) / 2, x1 - 30):
        s.add(f'<rect x="{tx - 26}" y="{base - h - 70}" width="52" height="{h + 70}" fill="{c}"/>'
              f'<path d="M{tx - 32} {base - h - 70} Q{tx} {base - h - 130} {tx + 32} {base - h - 70} Z" fill="{c}"/>')
    for wx in range(int(x0 + 60), int(x1 - 40), 46):
        s.add(f'<path d="M{wx} {base - 30} v-28 q8 -12 16 0 v28 z" fill="#3b1e0d" opacity=".55"/>')

def houseboat(s, x, y, sc=1):
    s.add(f'<g transform="translate({x} {y}) scale({sc})">'
          f'<path d="M-180 0 Q-200 -10 -210 -30 H210 Q200 -10 180 0 Z" fill="#4a2b14"/>'
          f'<path d="M-160 -30 Q-160 -110 0 -112 Q160 -110 160 -30 Z" fill="#c9a36a"/>'
          f'<path d="M-160 -30 Q-160 -110 0 -112 Q160 -110 160 -30" fill="none" stroke="#8a6a3c" stroke-width="6"/>'
          + ''.join(f'<path d="M{-120 + i * 50} -32 v-34 q20 -14 40 0 v34 z" fill="#3b2410" opacity=".7"/>' for i in range(5)) +
          '</g>')

def arch_gate(s, x, base, sc=1, c='#c9b089'):
    s.add(f'<g transform="translate({x} {base}) scale({sc})">'
          f'<path d="M-170 0 V-230 H170 V0 H90 V-120 Q0 -200 -90 -120 V0 Z" fill="{c}"/>'
          f'<rect x="-190" y="-250" width="380" height="24" fill="{c}"/>'
          + ''.join(f'<path d="M{-170 + i * 85} -250 v-46 q8 -20 16 0 v46 z" fill="{c}"/>' for i in range(5)) +
          f'<path d="M-140 -200 h40 v60 h-40 z M100 -200 h40 v60 h-40 z" fill="#000" opacity=".15"/></g>')

def office(s, x, base, w, h, c='#1f3a52', glass='#8fb6d6', seed=1):
    r = random.Random(seed)
    s.add(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{c}"/>')
    g = []
    for gy in range(int(base - h + 12), int(base - 8), 18):
        for gx in range(int(x + 8), int(x + w - 10), 14):
            if r.random() < .85:
                g.append(f'<rect x="{gx}" y="{gy}" width="9" height="12"/>')
    s.add(f'<g fill="{glass}" opacity=".55">{"".join(g)}</g>')

def string_lights(s, x0, x1, y, sag=40, n=18):
    d = f'M{x0} {y} Q{(x0 + x1) / 2} {y + sag * 2} {x1} {y}'
    s.add(f'<path d="{d}" stroke="#222" stroke-width="2" fill="none"/>')
    for i in range(1, n):
        t = i / n
        bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1
        by = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + sag * 2) + t * t * y
        s.add(f'<circle class="cc-twinkle" cx="{f(bx)}" cy="{f(by + 6)}" r="5" fill="#ffd36b" style="animation-delay:{i * .2:.1f}s"/>')

def awning_street(s, base, seed=4):
    r = random.Random(seed)
    cols = ['#e86f4f', '#2f6f8f', '#f5a200', '#5b8c5a', '#b8473a', '#3f5a87']
    x = -10
    while x < s.w:
        w = r.uniform(130, 200)
        h = r.uniform(230, 360)
        bc = r.choice(['#efe6d8', '#e9dccb', '#f3ede4', '#dcd3c6', '#e6ddd2'])
        s.add(f'<rect x="{f(x)}" y="{f(base - h)}" width="{f(w)}" height="{f(h)}" fill="{bc}"/>')
        for wy in range(int(base - h + 26), int(base - 140), 56):
            for wx in (x + 22, x + w / 2 + 6):
                s.add(f'<rect x="{f(wx)}" y="{wy}" width="{f(w / 2 - 30)}" height="34" rx="3" fill="#2b3b4d" opacity=".85"/>')
        ac = r.choice(cols)
        stripes = ''.join(f'<rect x="{f(x + 8 + i * 20)}" y="{base - 118}" width="10" height="30" fill="#fff" opacity=".55"/>' for i in range(int((w - 16) / 20)))
        s.add(f'<path d="M{f(x + 6)} {base - 118} H{f(x + w - 6)} L{f(x + w - 18)} {base - 88} H{f(x + 18)} Z" fill="{ac}"/>{stripes}')
        s.add(f'<rect x="{f(x + 20)}" y="{base - 84}" width="{f(w - 40)}" height="84" fill="#1d2733" opacity=".8"/>')
        x += w + 4

def dunes(s, base, colors, seed=9):
    for i, c in enumerate(colors):
        ridge(s, base + i * 60, 70 - i * 10, c, seed + i, peaks=3, jag=.8)

def vineyard(s, top, c='#3f7a3a', soil='#8a6a3c'):
    s.add(f'<rect x="0" y="{top}" width="{s.w}" height="{s.h - top}" fill="{soil}"/>')
    rows = []
    for i in range(14):
        y = top + 6 + i * i * 2.4 + i * 6
        if y > s.h: break
        rows.append(f'<path d="M-20 {f(y)} Q{s.w / 2} {f(y - 10 - i)} {s.w + 20} {f(y)}" stroke="{c}" stroke-width="{2 + i * 1.3:.1f}" stroke-linecap="round" stroke-dasharray="{2 + i},{1 + i * .6:.1f}" fill="none"/>')
    s.add(''.join(rows))

def mist(s, y, o=.5, c='#ffffff'):
    s.add(f'<rect x="0" y="{y - 90}" width="{s.w}" height="180" fill="{s.lin([(0, c, 0), (.5, c, o * .7), (1, c, 0)])}"/>')

def waterfall(s, x, y0, y1, w=14):
    s.add(f'<rect x="{x}" y="{y0}" width="{w}" height="{y1 - y0}" fill="#e8f4ff" opacity=".9"/>'
          f'<rect class="cc-fall" x="{x + 3}" y="{y0}" width="3" height="{y1 - y0}" fill="#fff"/>'
          f'<ellipse cx="{x + w / 2}" cy="{y1}" rx="{w * 2.4}" ry="8" fill="#fff" opacity=".7"/>')

def light_trails(s, y, n=10, seed=5):
    r = random.Random(seed)
    for i in range(n):
        yy = y + r.uniform(-30, 30)
        c = r.choice(['#ff4b3e', '#ffd36b', '#ffffff', SUN])
        s.add(f'<rect class="cc-trail" x="{f(r.uniform(-200, s.w))}" y="{f(yy)}" width="{f(r.uniform(160, 420))}" height="{r.choice([2, 3, 4])}" rx="2" fill="{c}" opacity="{r.uniform(.5, .95):.2f}" style="animation-delay:{r.uniform(0, 3):.1f}s"/>')

# ---------------------------------------------------------------- output
ANIM = ('<style>@media (prefers-reduced-motion:no-preference){'
        '.cc-wheel{transform-box:fill-box;transform-origin:center;animation:w 1s linear infinite}'
        '@keyframes w{to{transform:rotate(360deg)}}'
        '.cc-car{animation:b 2.4s ease-in-out infinite}@keyframes b{50%{transform:translateY(-2px)}}'
        '.cc-lane{animation:l 1s linear infinite}@keyframes l{to{stroke-dashoffset:-80}}'
        '.cc-cloud{animation:c 30s ease-in-out infinite alternate}@keyframes c{to{transform:translateX(70px)}}'
        '.cc-plane{animation:p 12s cubic-bezier(.3,.1,.3,1) infinite}'
        '@keyframes p{0%{transform:translate(-160px,80px);opacity:0}10%,82%{opacity:1}100%{transform:translate(420px,-180px);opacity:0}}'
        '.cc-twinkle{animation:t 3.6s ease-in-out infinite}.cc-blink{animation:t 1.4s steps(2) infinite}@keyframes t{50%{opacity:.12}}'
        '.cc-trail{animation:r 2.8s linear infinite}@keyframes r{from{transform:translateX(-400px)}to{transform:translateX(1000px)}}'
        '.cc-wave{animation:v 4s ease-in-out infinite alternate}@keyframes v{to{transform:translateY(7px)}}'
        '}</style>')

def save(name, s, title, viewbox_fit=False, still=False):
    os.makedirs(OUT, exist_ok=True)
    data = s.svg(title)
    if not still:
        data = data.replace('<defs>', ANIM + '<defs>', 1)
    if viewbox_fit:
        data = data.replace(' preserveAspectRatio="xMidYMid slice"', '')
    with open(os.path.join(OUT, name + '.svg'), 'w') as fh:
        fh.write(data)
    return data

# ---------------------------------------------------------------- scenes
def sc_mumbai_dusk(name='hero', title='Mumbai at dusk: the sea link, the skyline and a Click Cabs MPV on the coastal road'):
    s = S()
    sky(s, '#1b1d3a', '#ffb36b', '#c9577a')
    stars(s, 40, 220, seed=2)
    sun(s, 860, 470, 54, '#ffcf6b')
    cloud(s, 120, 120, 1.1, '#fff', .22); cloud(s, 760, 200, .8, '#ffd9c2', .35)
    skyline(s, 500, '#3b2a4f', 11, 40, 160, lit=None, wmin=30, wmax=70)
    skyline(s, 520, '#241a36', 12, 60, 250, lit='#ffd36b', density=.25, wmin=36, wmax=80)
    sealink(s, -20, 1220, 560, '#1a1326', '#40304f')
    water(s, 560, '#5a3a5f', '#1a1326', '#ffcf6b', seed=8)
    reflection(s, 860, 570, 120, '#ffcf6b', 200)
    flat_road(s, 690, 110, '#141414', '#ffffff', '#2a2a2a')
    car(s, 380, 742, 'suv', 1.05, '#ffffff', '#cfcfcf')
    return save(name, s, title)

def sc_ghats(name, title, bend=1, time='morning', kind='suv'):
    s = S()
    if time == 'morning':
        sky(s, '#7fb8e6', '#fde7c4', '#cfe3f1'); sun(s, 300, 300, 48, '#ffd36b')
        layers = ['#9bb9a6', '#6f9a7f', '#3f7458', '#24563d']; road_c = '#2b2b2b'
    elif time == 'sunset':
        sky(s, '#3a2a5f', '#ffb36b', '#e0705a'); sun(s, 820, 330, 56, '#ffd36b')
        layers = ['#a05a6a', '#6e3f5e', '#43284a', '#24162e']; road_c = '#1a1a1a'
    else:
        sky(s, '#8ec5ff', '#e9f6ff'); sun(s, 980, 140, 40, '#fff2b8')
        layers = ['#b4cfe0', '#7fa7bf', '#4d7f6a', '#2d5e46']; road_c = '#2b2b2b'
    cloud(s, 140, 110, 1, '#fff', .8); cloud(s, 820, 70, .7, '#fff', .7)
    ridge(s, 380, 150, layers[0], 21, 6)
    mist(s, 380, .35)
    ridge(s, 440, 170, layers[1], 22, 5, sharp=True, jag=.5)
    mist(s, 450, .25)
    ridge(s, 520, 120, layers[2], 23, 4)
    hills(s, 600, 70, layers[3], 24)
    for i, x in enumerate([60, 120, 1040, 1110, 1160]):
        pine(s, x, 640 + (i % 2) * 20, 110 + (i % 3) * 20, '#173d2a')
    winding_road(s, 470, road_c, '#ffffff', SUN, x_far=700, bend=bend)
    car(s, 420, 760, kind, 1.05, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_beach(name, title, time='day'):
    s = S()
    if time == 'day':
        sky(s, '#6ec3ff', '#e8f7ff'); sun(s, 940, 150, 46, '#fff2b8')
        sea_top, sea_bot, sand = '#18a3c9', '#0b6e95', '#f2d9a6'
    else:
        sky(s, '#2c2357', '#ffb36b', '#e0705a'); sun(s, 760, 380, 60, '#ffcf6b')
        sea_top, sea_bot, sand = '#6a3f6e', '#2a1f45', '#d9a679'
    cloud(s, 120, 130, 1, '#fff', .9); cloud(s, 560, 80, .7, '#fff', .8)
    water(s, 420, sea_top, sea_bot, '#fff', seed=12, lines=40)
    if time != 'day':
        reflection(s, 760, 425, 130, '#ffcf6b', 160)
    s.add(f'<path d="M0 560 Q300 520 600 548 T1200 530 V800 H0 Z" fill="{sand}"/>')
    s.add(f'<path class="cc-wave" d="M0 556 Q300 516 600 544 T1200 526" stroke="#fff" stroke-width="6" fill="none" opacity=".75"/>')
    palm(s, 90, 640, 300, '#143d2b', 1, 1.1); palm(s, 210, 660, 220, '#1d5238', 1, .85)
    palm(s, 1110, 650, 280, '#143d2b', -1, 1.05)
    flat_road(s, 700, 100, '#262626', '#fff', '#3a3a3a')
    car(s, 600, 748, 'mpv', 1, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_airport(name, title, time='day', seed=1):
    s = S()
    if time == 'day':
        sky(s, '#7cc4ff', '#eaf6ff'); sun(s, 1040, 120, 38, '#fff2b8')
        roof, glass, tw = '#e5e5e5', '#2a4a66', '#f2f2f2'
    elif time == 'dusk':
        sky(s, '#2b2f5c', '#ffb07a', '#c96a7c'); sun(s, 180, 380, 50, '#ffcf6b')
        roof, glass, tw = '#c9b8c7', '#2b1f3a', '#e8dbe5'
    else:
        sky(s, '#08132b', '#2c3e6b'); stars(s, 70, 360, seed)
        moon(s, 1000, 140); roof, glass, tw = '#9aa4b8', '#ffcf6b', '#c7cede'
    cloud(s, 140, 120, 1, '#fff', .55 if time != 'night' else .12); cloud(s, 760, 200, .7, '#fff', .45 if time != 'night' else .1)
    plane(s, 520 if seed % 2 else 260, 230 + (seed % 3) * 30, 1.2, '#ffffff')
    control_tower(s, 180 if seed % 2 else 1020, 560, 320, tw, glass if time == 'night' else '#22384d')
    terminal(s, 300 if seed % 2 else 160, 1100 if seed % 2 else 920, 560, 140, '#ffffff', glass, roof)
    s.add(f'<rect x="0" y="560" width="{s.w}" height="240" fill="#3a3a3a"/>')
    s.add('<rect x="0" y="560" width="1200" height="40" fill="#cfcfcf"/>')
    flat_road(s, 640, 120, '#222', '#fff', '#555')
    car(s, 360 if seed % 2 else 560, 708, 'suv' if seed % 3 else 'sedan', 1.05, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_city_night(name, title, seed=7, trails=True):
    s = S()
    sky(s, '#050914', '#1d2a4a')
    stars(s, 60, 300, seed); moon(s, 980, 130, 24)
    skyline(s, 560, '#162238', seed, 80, 300, lit='#ffd36b', density=.35)
    skyline(s, 600, '#0d1626', seed + 1, 120, 380, lit='#ffe7a3', density=.3, wmin=50, wmax=110, antenna=.35)
    flat_road(s, 600, 200, '#0b0b0b', '#555', '#1a1a1a')
    if trails:
        light_trails(s, 690, 14, seed)
    car(s, 420, 760, 'sedan', 1.1, '#ffffff', '#c8c8c8')
    return save(name, s, title)

def sc_street(name, title, seed=4, kind='hatch'):
    s = S()
    sky(s, '#9fd3ff', '#f3fbff'); sun(s, 1080, 110, 36, '#fff2b8')
    cloud(s, 80, 90, .9, '#fff', .95); cloud(s, 600, 60, .6, '#fff', .9)
    skyline(s, 470, '#cfdbe6', seed + 3, 120, 260, wmin=60, wmax=120)
    awning_street(s, 640, seed)
    s.add('<rect x="0" y="640" width="1200" height="20" fill="#bdbdbd"/>')
    flat_road(s, 660, 140, '#2a2a2a', '#fff', '#8a8a8a')
    tree(s, 980, 650, 46, '#2f8a4f'); tree(s, 160, 650, 38, '#3c9a5c')
    car(s, 430, 760, kind, 1.05, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_corporate(name, title, time='dusk', seed=3):
    s = S()
    if time == 'dusk':
        sky(s, '#14213d', '#f6b48f', '#6a4f7a'); stars(s, 25, 200, seed)
        tower, glass = '#1b2a44', '#ffd9a3'
    else:
        sky(s, '#7cc4ff', '#eef8ff'); tower, glass = '#2d4a66', '#bfe1ff'
        cloud(s, 120, 120, 1, '#fff', .85)
    skyline(s, 560, '#3a4766' if time == 'dusk' else '#a9c1d6', seed, 100, 260, wmin=50, wmax=90)
    office(s, 120, 640, 200, 520, tower, glass, seed); office(s, 360, 640, 150, 400, tower, glass, seed + 1)
    office(s, 800, 640, 240, 580, tower, glass, seed + 2); office(s, 1060, 640, 160, 360, tower, glass, seed + 3)
    s.add('<rect x="0" y="640" width="1200" height="16" fill="#9a9a9a"/>')
    flat_road(s, 656, 144, '#1c1c1c', '#fff', '#3a3a3a')
    car(s, 470, 760, 'suv', 1.05, '#111111', '#000000', glass='#3a4a5c')
    return save(name, s, title)

def sc_backwaters(name, title):
    s = S()
    sky(s, '#86c9f0', '#f4fbf1'); sun(s, 980, 150, 42, '#fff2b8')
    cloud(s, 100, 100, 1, '#fff', .9)
    ridge(s, 430, 40, '#5e9c72', 31, 8)
    for x in range(-20, 1240, 70):
        palm(s, x, 470, 150 + (x * 7 % 60), '#1e5a3b', 1 if x % 140 else -1, .7)
    water(s, 470, '#2aa6b8', '#0d6f80', '#fff', seed=33, lines=30)
    houseboat(s, 600, 590, 1.2)
    s.add('<rect x="0" y="690" width="1200" height="110" fill="#3f7a4a"/>')
    palm(s, 80, 760, 260, '#143d2b', 1, 1); palm(s, 1120, 770, 240, '#143d2b', -1, 1)
    return save(name, s, title)

def sc_lonavala(name, title):
    s = S()
    sky(s, '#a9c7d8', '#eef4f2')
    cloud(s, 200, 140, 1.4, '#fff', .9); cloud(s, 760, 90, 1, '#fff', .8)
    ridge(s, 360, 170, '#7fa38a', 41, 4, jag=.2)
    ridge(s, 470, 140, '#4f8a62', 42, 3, jag=.5)
    mist(s, 470, .55)
    hills(s, 600, 80, '#2f6e47', 43)
    winding_road(s, 520, '#2b2b2b', '#fff', SUN, x_far=520, bend=-1)
    car(s, 470, 770, 'mpv', 1, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_valley(name, title):
    s = S()
    sky(s, '#ffb36b', '#fff0d6', '#ffd29a'); sun(s, 600, 380, 64, '#fff2b8')
    ridge(s, 380, 60, '#c98a5e', 51, 6)
    s.add('<path d="M0 300 H360 L400 800 H0 Z" fill="#6b4a2f"/><path d="M1200 280 H820 L780 800 H1200 Z" fill="#5a3d26"/>')
    s.add('<path d="M0 300 H360 L370 340 H0 Z M1200 280 H820 L812 320 H1200 Z" fill="#3f7a3a"/>')
    mist(s, 520, .6, '#fff6e5')
    hills(s, 640, 60, '#2d5e3a', 52)
    car(s, 830, 760, 'suv', .9, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_desert(name, title):
    s = S()
    sky(s, '#ffb36b', '#ffe8c2', '#ffd29a'); sun(s, 300, 260, 60, '#fff2b8')
    fort(s, 560, 1060, 440, 110, '#b06a35')
    ridge(s, 440, 40, '#d49a5e', 61, 3, jag=.9)
    dunes(s, 520, ['#e2a764', '#d18e4c', '#bf783a'], 62)
    flat_road(s, 690, 110, '#3a2a1e', '#fff', '#5a4330')
    car(s, 280, 742, 'suv', 1, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_temple(name, title):
    s = S()
    sky(s, '#1a1838', '#f39a6a', '#8a4a6a'); stars(s, 30, 200, 71)
    sun(s, 980, 420, 40, '#ffcf6b')
    skyline(s, 560, '#3b2440', 72, 40, 110, lit='#ffd36b', density=.2)
    temple(s, 600, 560, 1.15, '#4a1e12', '#ffcf6b')
    string_lights(s, 120, 1080, 250, 30, 26)
    s.add('<rect x="0" y="560" width="1200" height="240" fill="#2a1a20"/>')
    flat_road(s, 650, 130, '#141414', '#fff', '#2a2a2a')
    car(s, 160, 730, 'mpv', 1, '#ffffff', '#c8c8c8')
    return save(name, s, title)

def sc_events(name, title):
    s = S()
    sky(s, '#120d2a', '#3a2a5f'); stars(s, 60, 300, 81)
    string_lights(s, -20, 600, 140, 60, 18); string_lights(s, 600, 1220, 150, 50, 18)
    s.add('<path d="M200 560 V300 Q600 150 1000 300 V560 Z" fill="#f3e3c3"/><path d="M260 560 V330 Q600 200 940 330 V560 Z" fill="#ffcf6b" opacity=".35"/>')
    for x in range(300, 920, 90):
        s.add(f'<path d="M{x} 560 v-150 q30 -40 60 0 v150 z" fill="#c0392b" opacity=".8"/>')
    s.add('<rect x="0" y="560" width="1200" height="240" fill="#1a1426"/>')
    flat_road(s, 640, 140, '#101010', '#fff', '#2a2a2a')
    car(s, 400, 740, 'suv', 1.05, '#111111', '#000000', glass='#3a4a5c')
    return save(name, s, title)

def sc_park(name, title):
    s = S()
    sky(s, '#8fd0ff', '#f4fbff'); sun(s, 1000, 130, 40, '#fff2b8')
    cloud(s, 100, 110, 1, '#fff', .95); cloud(s, 640, 70, .8, '#fff', .9)
    hills(s, 460, 70, '#9ccf8a', 91); hills(s, 540, 60, '#6fb36a', 92)
    for x, r in [(120, 60), (300, 44), (900, 56), (1080, 70)]:
        tree(s, x, 600, r, '#2f8a4f')
    s.add('<rect x="0" y="600" width="1200" height="200" fill="#5fa55a"/>')
    flat_road(s, 660, 120, '#2a2a2a', '#fff', '#8a8a8a')
    car(s, 470, 752, 'mpv', 1.05, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_monument(name, title):
    s = S()
    sky(s, '#ffb07a', '#fff1d9', '#ffd2a0'); sun(s, 300, 240, 50, '#fff2b8')
    water(s, 520, '#5d8fb0', '#2c5a7a', '#fff', seed=101)
    arch_gate(s, 640, 560, 1.15, '#d2b48c')
    s.add('<rect x="0" y="560" width="1200" height="240" fill="#bfa47e"/>')
    flat_road(s, 650, 150, '#2a2a2a', '#fff', '#8a8a8a')
    car(s, 160, 760, 'sedan', 1.05, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_vineyard(name, title):
    s = S()
    sky(s, '#7cc4ff', '#fff5dc'); sun(s, 220, 200, 46, '#fff2b8')
    cloud(s, 700, 100, 1, '#fff', .9)
    ridge(s, 400, 130, '#8aa6b8', 111, 4)
    hills(s, 460, 60, '#7aa35a', 112)
    vineyard(s, 470)
    flat_road(s, 690, 110, '#2a2a2a', '#fff', '#5a4330')
    car(s, 560, 742, 'sedan', 1, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_river_city(name, title):
    s = S()
    sky(s, '#ff9a6b', '#fff0d6', '#ffc28a'); sun(s, 860, 330, 56, '#ffe7a3')
    skyline(s, 470, '#c98a7a', 121, 60, 220)
    water(s, 470, '#d98a6a', '#6a3f4a', '#fff', seed=122)
    reflection(s, 860, 480, 110, '#ffe7a3', 150)
    # arch bridge
    s.add('<path d="M-20 560 H1220 V574 H-20 Z" fill="#3a2430"/><path d="M200 560 Q600 360 1000 560" stroke="#3a2430" stroke-width="12" fill="none"/>')
    s.add('<path d="' + ' '.join(f'M{x} 560 V{560 - 200 * (1 - ((x - 600) / 400) ** 2):.0f}' for x in range(240, 980, 40)) + '" stroke="#3a2430" stroke-width="3"/>')
    car(s, 560, 562, 'sedan', .55, '#ffffff', '#d4d4d4')
    s.add('<rect x="0" y="660" width="1200" height="140" fill="#2a1a20"/>')
    flat_road(s, 680, 120, '#151515', '#fff', '#2a2a2a')
    car(s, 160, 760, 'mpv', 1.05, '#ffffff', '#d4d4d4')
    return save(name, s, title)

def sc_partner(name, title):
    """Night garage-to-road: a driver's car ready, with a phone showing a booking."""
    s = S()
    sky(s, '#0b1020', '#22304f'); stars(s, 40, 260, 131)
    skyline(s, 560, '#16203a', 132, 80, 280, lit='#ffd36b', density=.3)
    s.add('<rect x="0" y="560" width="1200" height="240" fill="#111"/>')
    flat_road(s, 600, 200, '#0c0c0c', '#666', '#222')
    s.add(f'<path d="M820 800 L700 560 H900 L1200 800 Z" fill="{s.lin([(0, "#ffd36b", .35), (1, "#ffd36b", 0)])}"/>')
    car(s, 140, 770, 'suv', 1.15, '#ffffff', '#cfcfcf')
    # phone
    s.add('<g transform="translate(860 150) rotate(8)"><rect width="230" height="440" rx="34" fill="#0a0a0a" stroke="#333" stroke-width="4"/>'
          '<rect x="14" y="16" width="202" height="408" rx="24" fill="#f7f7f7"/>'
          '<rect x="34" y="50" width="120" height="14" rx="7" fill="#111"/><rect x="34" y="74" width="80" height="10" rx="5" fill="#999"/>'
          '<rect x="30" y="110" width="170" height="120" rx="14" fill="#e9e9e9"/>'
          '<path d="M52 200 C80 140 140 200 178 130" stroke="#111" stroke-width="5" fill="none" stroke-dasharray="10 8"/>'
          '<circle cx="52" cy="200" r="8" fill="#111"/><rect x="170" y="122" width="16" height="16" rx="3" fill="#111"/>'
          f'<rect x="30" y="250" width="170" height="16" rx="8" fill="#111"/><rect x="30" y="276" width="120" height="10" rx="5" fill="#aaa"/>'
          f'<rect x="30" y="340" width="170" height="52" rx="12" fill="{SUN}"/><rect x="70" y="360" width="90" height="12" rx="6" fill="#111"/></g>')
    return save(name, s, title)

def sc_contact(name, title):
    s = S()
    sky(s, '#f4f1ea', '#e7e1d6')
    skyline(s, 560, '#d9d2c4', 141, 120, 320, wmin=50, wmax=110)
    s.add('<rect x="0" y="560" width="1200" height="240" fill="#cfc6b5"/>')
    flat_road(s, 620, 160, '#2a2a2a', '#fff', '#8a8a8a')
    car(s, 160, 760, 'suv', 1.05, '#111111', '#000000', glass='#3a4a5c')
    # chat bubbles
    s.add('<g transform="translate(640 120)">'
          '<rect width="420" height="96" rx="24" fill="#ffffff"/><rect x="30" y="28" width="300" height="14" rx="7" fill="#111"/><rect x="30" y="54" width="200" height="12" rx="6" fill="#999"/>'
          f'<g transform="translate(90 130)"><rect width="330" height="86" rx="24" fill="#15803d"/><rect x="28" y="26" width="230" height="13" rx="6.5" fill="#fff"/><rect x="28" y="50" width="150" height="11" rx="5.5" fill="#bfe8cf"/></g>'
          '<g transform="translate(0 250)"><rect width="300" height="74" rx="24" fill="#ffffff"/><rect x="30" y="30" width="200" height="13" rx="6.5" fill="#111"/></g></g>')
    return save(name, s, title)

def build():
    random.seed(0)
    # cars
    write_car('car-dzire', 'sedan'); write_car('car-wagonr', 'hatch'); write_car('car-ertiga', 'mpv')
    write_car('car-innova-crysta', 'suv', '#f7f7f7'); write_car('car-tempo', 'van')
    # home / services
    sc_mumbai_dusk('hero')
    sc_ghats('mumbai-pune', 'The Mumbai–Pune expressway winding through the Western Ghats', 1, 'morning')
    sc_ghats('innova', 'An MPV on a mountain highway at sunset', -1, 'sunset')
    sc_ghats('tour', 'A road trip through green hills on a clear day', 1, 'day', 'mpv')
    sc_airport('airport', 'A cab at the airport kerb as a plane takes off', 'day', 1)
    sc_airport('mumbai-airport', 'Mumbai airport terminal with a plane overhead', 'dusk', 2)
    sc_airport('navi-airport', 'Navi Mumbai airport at night', 'night', 3)
    sc_airport('pune-airport', 'Pune airport terminal by day', 'day', 4)
    sc_airport('dmi-airport', 'An airport terminal and control tower', 'day', 5)
    sc_airport('occasion-airport', 'An airport pickup at dusk', 'dusk', 7)
    sc_street('hero-local', 'A city street with shops and a Click Cabs hatchback', 4, 'hatch')
    sc_street('shopping', 'A shopping street with colourful awnings', 9, 'sedan')
    sc_corporate('corporate', 'Office towers at dusk with an executive car', 'dusk', 3)
    sc_corporate('business', 'Office towers on a clear day', 'day', 5)
    sc_beach('mumbai-goa', 'A Goa beach with palm trees and a cab on the coastal road', 'day')
    sc_beach('goa-tour', 'Sunset over a Goa beach', 'sunset')
    sc_vineyard('mumbai-nashik', 'Nashik vineyards under the hills')
    sc_river_city('mumbai-surat', 'A river city at sunset with an arch bridge')
    sc_backwaters('kerla-tour', 'A Kerala houseboat on the palm-lined backwaters')
    sc_lonavala('lonavla-tour', 'Lonavala hills in the monsoon mist, with a waterfall')
    sc_valley('mahableshwar-tour', 'The Mahabaleshwar valley at sunrise')
    sc_desert('rajesthan-tour', 'A Rajasthan fort above the desert dunes')
    sc_temple('shirdi-tour', 'A temple lit up at dusk')
    sc_events('events', 'An evening event venue under string lights')
    sc_park('family', 'A family day out: a park and a cab')
    sc_monument('sightseeing', 'A sightseeing stop at a seafront monument')
    sc_city_night('app-strip1', 'The city at night with light trails', 7)
    sc_city_night('app-strip2', 'Night traffic on a city road', 17)
    sc_partner('partner', 'A partner car ready at night, with a booking on a phone')
    sc_contact('contact-hero', 'A city skyline with chat bubbles')
    print('wrote', len(os.listdir(OUT)), 'files to', OUT)

if __name__ == '__main__':
    build()
