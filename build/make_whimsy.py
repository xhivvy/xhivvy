"""Whimsical storybook artwork for the page banners.
Each scene is an SVG (watercolour nebulae, sparkles, hand-drawn planets) rendered to JPG with headless Chrome.
Run:  python3 make_whimsy.py            (all scenes)
      python3 make_whimsy.py home latex (just some)
Output: site/assets/art/<name>.jpg"""
import asyncio, math, random, sys
from pathlib import Path
from PIL import Image

ART = Path(__file__).resolve().parent.parent / "site" / "assets" / "art"
CREAM, INK = "#fff4e2", "#1d1745"
ACC = {"home": "#f5c56b", "dissertation": "#ff9e5e", "research": "#ff7eb6", "latex": "#5ee6a8",
       "python": "#6cb8ff", "coding": "#b5e853", "animation": "#b18cff", "medical": "#ff6b6b"}
SEC = {"home": "#b18cff", "dissertation": "#ff6b81", "research": "#b18cff", "latex": "#6cb8ff",
       "python": "#5ee6a8", "coding": "#4fd1c5", "animation": "#ff7eb6", "medical": "#b18cff"}


# ------------------------------------------------------------------ shared pieces
def defs(seed):
    return f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0.3" y2="1">
  <stop offset="0" stop-color="#080c2a"/><stop offset=".55" stop-color="#15123f"/><stop offset="1" stop-color="#0a0b26"/>
</linearGradient>
<radialGradient id="vig" cx=".62" cy=".5" r=".75">
  <stop offset=".55" stop-color="#05061a" stop-opacity="0"/><stop offset="1" stop-color="#05061a" stop-opacity=".55"/>
</radialGradient>
<filter id="wc" x="-40%" y="-40%" width="180%" height="180%">
  <feTurbulence type="fractalNoise" baseFrequency="0.006" numOctaves="4" seed="{seed}" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="170" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feGaussianBlur in="d" stdDeviation="14" result="b"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="{seed + 7}" result="t"/>
  <feColorMatrix in="t" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1.9 -0.35" result="m"/>
  <feComposite in="b" in2="m" operator="in"/>
</filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>
<filter id="wob" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="turbulence" baseFrequency="0.025" numOctaves="2" seed="{seed + 3}" result="w"/>
  <feDisplacementMap in="SourceGraphic" in2="w" scale="5" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%">
  <feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="bigglow" x="-100%" y="-100%" width="300%" height="300%">
  <feGaussianBlur stdDeviation="14" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="{seed + 11}" stitchTiles="stitch"/>
  <feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer><feFuncA type="table" tableValues="0 0.16"/></feComponentTransfer>
</filter>
</defs>'''


def sparkle(x, y, s, col, op=1.0, rot=0, glow=False):
    k = 0.16
    d = (f"M0,-1 C{k},-{k} {k},-{k} 1,0 C{k},{k} {k},{k} 0,1 C-{k},{k} -{k},{k} -1,0 C-{k},-{k} -{k},-{k} 0,-1Z")
    f = ' filter="url(#glow)"' if glow else ""
    return (f'<path d="{d}" transform="translate({x:.1f},{y:.1f}) rotate({rot:.0f}) scale({s:.2f})" fill="{col}" '
            f'opacity="{op:.2f}"{f}/>')


def star5(x, y, r, col, op=1.0, rot=0):
    pts = []
    for i in range(10):
        a = math.pi / 5 * i - math.pi / 2 + math.radians(rot)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{col}" stroke="{col}" stroke-width="{r * 0.35:.1f}" '
            f'stroke-linejoin="round" opacity="{op:.2f}"/>')


def nebula(blobs):
    """blobs: (cx, cy, rx, ry, colour, opacity, rotation)"""
    out = ['<g filter="url(#wc)">']
    for cx, cy, rx, ry, col, op, rot in blobs:
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col}" opacity="{op}" transform="rotate({rot} {cx} {cy})"/>')
    out.append("</g>")
    return "".join(out)


def starfield(W, H, rng, acc, n=420, focus_x=0.62):
    out = []
    for _ in range(n):
        x = rng.uniform(0, W) if rng.random() < .55 else rng.gauss(W * focus_x, W * 0.22)
        y = rng.uniform(0, H)
        r = rng.choice([0.5, 0.6, 0.7, 0.9, 1.1, 1.4, 1.8])
        col = rng.choice(["#ffffff"] * 7 + ["#ffe6b0", "#cfe0ff", acc])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" opacity="{rng.uniform(.35, .95):.2f}"/>')
    for _ in range(30):
        out.append(sparkle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2.5, 6.5),
                           rng.choice(["#ffffff", "#ffeec4", acc]), rng.uniform(.6, 1), rng.choice([0, 0, 45])))
    for _ in range(7):
        out.append(sparkle(rng.uniform(W * .45, W), rng.uniform(H * .05, H * .95), rng.uniform(8, 14),
                           rng.choice(["#ffffff", "#fff1cc", acc]), 1, 0, glow=True))
    for _ in range(6):
        out.append(star5(rng.uniform(W * .4, W), rng.uniform(0, H), rng.uniform(3, 5.5),
                         rng.choice(["#ffe9a8", acc, "#ffffff"]), rng.uniform(.7, 1), rng.uniform(0, 70)))
    return "".join(out)


def constellation(pts, col, op=.45):
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    out = [f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.6" stroke-dasharray="1 7" stroke-linecap="round" opacity="{op}"/>']
    for x, y in pts:
        out.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{col}" opacity="{min(1, op + .4):.2f}" filter="url(#glow)"/>')
    return "".join(out)


def planet(pid, cx, cy, r, base, b1, b2, rng, light=(-0.55, -0.55), nb=6, craters=0, band_op=.55):
    lx, ly = light
    out = [f'<clipPath id="cp{pid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>',
           f'<radialGradient id="sh{pid}" cx="{0.5 + lx * 0.55:.2f}" cy="{0.5 + ly * 0.55:.2f}" r="0.95">'
           '<stop offset="0" stop-color="#ffffff" stop-opacity=".38"/><stop offset=".32" stop-color="#ffffff" stop-opacity="0"/>'
           '<stop offset=".72" stop-color="#0b0830" stop-opacity=".42"/><stop offset="1" stop-color="#05041a" stop-opacity=".88"/>'
           '</radialGradient>',
           f'<circle cx="{cx}" cy="{cy}" r="{r + 10}" fill="{base}" opacity=".18" filter="url(#bigglow)"/>',
           f'<g clip-path="url(#cp{pid})"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{base}"/>']
    for k in range(nb):
        y0 = cy - r + (k + 0.5) * 2 * r / nb + rng.uniform(-r * .06, r * .06)
        amp, ph, w = rng.uniform(r * .02, r * .06), rng.uniform(0, 6.3), rng.uniform(r * .07, r * .2)
        pts = [f"{x:.1f},{y0 + amp * math.sin(x / (r * .35) + ph):.1f}" for x in range(int(cx - r - 10), int(cx + r + 12), 6)]
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{b1 if k % 2 else b2}" stroke-width="{w:.1f}" '
                   f'stroke-linecap="round" opacity="{band_op}"/>')
    for _ in range(craters):
        a, d = rng.uniform(0, 6.3), rng.uniform(0, r * .7)
        x, y, cr = cx + d * math.cos(a), cy + d * math.sin(a), rng.uniform(r * .08, r * .18)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cr:.1f}" fill="{b2}" opacity=".55"/>'
                   f'<path d="M{x - cr * .8:.1f},{y + cr * .3:.1f} A{cr:.1f},{cr:.1f} 0 0 0 {x + cr * .8:.1f},{y + cr * .3:.1f}" '
                   f'fill="none" stroke="{b1}" stroke-width="{max(1.2, cr * .2):.1f}" opacity=".6"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#sh{pid})"/></g>')
    # lit rim, drawn as a wobbly hand-drawn arc
    a0 = math.atan2(ly, lx)
    x1, y1 = cx + (r - 3) * math.cos(a0 - 1.0), cy + (r - 3) * math.sin(a0 - 1.0)
    x2, y2 = cx + (r - 3) * math.cos(a0 + 1.0), cy + (r - 3) * math.sin(a0 + 1.0)
    out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r - 3},{r - 3} 0 0 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{CREAM}" '
               f'stroke-width="{max(2, r * .03):.1f}" stroke-linecap="round" opacity=".75" filter="url(#wob)"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-width="{max(1.5, r * .02):.1f}" opacity=".6" filter="url(#wob)"/>')
    return "".join(out)


def ring(pid, cx, cy, rx, ry, ang, cols, half):
    """Planet ring. half='back' draws the far half (behind the planet), 'front' the near half."""
    y, h = (cy - ry - 40, ry + 40) if half == "back" else (cy, ry + 40)
    out = [f'<g transform="rotate({ang} {cx} {cy})"><clipPath id="rc{pid}{half}"><rect x="{cx - rx - 40}" y="{y}" width="{2 * rx + 80}" height="{h}"/></clipPath>'
           f'<g clip-path="url(#rc{pid}{half})">']
    for i, (col, w, op) in enumerate(cols):
        f = 1 - i * 0.075
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * f:.1f}" ry="{ry * f:.1f}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}"/>')
    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * 1.03:.1f}" ry="{ry * 1.03:.1f}" fill="none" stroke="{CREAM}" stroke-width="1.5" opacity=".5" filter="url(#wob)"/>')
    out.append("</g></g>")
    return "".join(out)


def rocket(x, y, rot, s, fin):
    return f'''<g transform="translate({x},{y}) rotate({rot}) scale({s})">
<path d="M-6,22 Q0,52 6,22 Z" fill="#ffd36e" filter="url(#glow)"/><path d="M-3,22 Q0,38 3,22 Z" fill="#fff6d8"/>
<path d="M-10,6 L-22,24 L-9,19 Z" fill="{fin}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>
<path d="M10,6 L22,24 L9,19 Z" fill="{fin}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>
<path d="M0,-32 C13,-19 14,5 10,20 L-10,20 C-14,5 -13,-19 0,-32 Z" fill="{CREAM}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M0,-32 C6,-26 9,-20 10,-14 L-10,-14 C-9,-20 -6,-26 0,-32 Z" fill="{fin}"/>
<circle cx="0" cy="-2" r="6.5" fill="#8cc8ff" stroke="{INK}" stroke-width="2.2"/><circle cx="-2" cy="-4" r="2" fill="#fff" opacity=".8"/>
<rect x="-7" y="19" width="14" height="5" rx="2" fill="#a99ad6" stroke="{INK}" stroke-width="2"/>
</g>'''


def trail(d, col=CREAM, op=.7, w=3):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="0.1 11" stroke-linecap="round" opacity="{op}"/>'


def crescent(cx, cy, r, col, mid):
    return (f'<mask id="cm{mid}"><circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff"/><circle cx="{cx + r * .45}" cy="{cy - r * .25}" r="{r * .92}" fill="#000"/></mask>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" mask="url(#cm{mid})" filter="url(#glow)"/>')


def comet(x, y, ang, L, col):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)          # direction the tail points
    px, py = -uy, ux
    out = [f'<linearGradient id="ct" gradientUnits="userSpaceOnUse" x1="{x}" y1="{y}" x2="{x + ux * L}" y2="{y + uy * L}">'
           f'<stop offset="0" stop-color="{col}" stop-opacity=".95"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>']
    for k, (off, w) in enumerate([(0, 10), (14, 5), (-12, 4)]):
        ex, ey = x + ux * L * (1 - .2 * abs(off) / 14) + px * off * 3, y + uy * L * (1 - .2 * abs(off) / 14) + py * off * 3
        cx_, cy_ = x + ux * L * .5 + px * (off * 1.6 + 18), y + uy * L * .5 + py * (off * 1.6 + 18)
        out.append(f'<path d="M{x},{y} Q{cx_:.1f},{cy_:.1f} {ex:.1f},{ey:.1f}" fill="none" stroke="url(#ct)" stroke-width="{w}" stroke-linecap="round" opacity="{.9 - k * .25}"/>')
    out.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#fffbe8" filter="url(#glow)"/>')
    return "".join(out)


def ell_point(cx, cy, rx, ry, ang, t):
    a = math.radians(ang)
    x, y = rx * math.cos(t), ry * math.sin(t)
    return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)


def orbit(cx, cy, rx, ry, ang, col=CREAM, op=.35):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({ang} {cx} {cy})" fill="none" '
            f'stroke="{col}" stroke-width="2" stroke-dasharray="0.1 9" stroke-linecap="round" opacity="{op}"/>')


def frame(W, H, name, seed, blobs, body, focus=0.62):
    rng = random.Random(seed)
    acc = ACC[name]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs(seed)}'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{nebula(blobs)}{starfield(W, H, rng, acc, focus_x=focus)}'
            f'{body}<rect width="{W}" height="{H}" fill="url(#vig)"/>'
            f'<rect width="{W}" height="{H}" filter="url(#grain)" style="mix-blend-mode:overlay"/></svg>')


# ------------------------------------------------------------------ scenes
def home():
    W, H, rng = 1600, 720, random.Random(1)
    a, s = ACC["home"], SEC["home"]
    blobs = [(1180, 330, 420, 230, s, .55, -10), (1380, 470, 300, 150, a, .32, 8), (880, 180, 280, 120, "#4fd1c5", .28, -15),
             (520, 600, 420, 140, s, .25, 0), (1480, 110, 240, 120, "#ff7eb6", .32, 0), (980, 560, 220, 110, "#ff7eb6", .18, 0)]
    cx, cy, r = 1230, 365, 148
    ringcols = [("#fff0d0", 10, .85), (a, 7, .8), ("#c6b4ff", 9, .7), ("#ffb38a", 5, .75), ("#fff0d0", 3, .6)]
    mx, my = ell_point(cx, cy, 330, 120, -14, -2.3)
    b = [orbit(cx, cy, 330, 120, -14),
         ring("h", cx, cy, 275, 64, -14, ringcols, "back"),
         planet("h", cx, cy, r, "#f0ae6a", "#ffd9a2", "#d9825a", rng, nb=7),
         ring("h", cx, cy, 275, 64, -14, ringcols, "front"),
         planet("hm", round(mx), round(my), 34, "#c9b8ff", "#e6dcff", "#9c86e6", rng, nb=0, craters=4),
         planet("h2", 930, 175, 26, "#7fe3c4", "#b6f5e0", "#4fb89c", rng, nb=3),
         planet("h3", 1530, 590, 20, "#8cc8ff", "#cfe6ff", "#5b8fd6", rng, nb=2),
         planet("h4", 1075, 625, 13, "#ff9cc4", "#ffd0e3", "#d9709a", rng, nb=0),
         crescent(1515, 95, 30, "#ffe3a0", "h"),
         comet(820, 95, 205, 260, "#fff1c8"),
         trail("M520,712 C610,650 680,705 745,660 C810,615 760,548 715,585 C680,615 745,668 830,636 C862,624 884,610 902,597"),
         rocket(912, 590, 62, 1.15, "#ff8fa8")]
    for x, y in [(990, 520), (1060, 470), (845, 640)]:
        b.append(sparkle(x, y, 7, "#fff1c8", .9, 0, glow=True))
    b.append(constellation([(1380, 70), (1420, 110), (1460, 96), (1490, 140)], "#fff1c8"))
    return W, H, frame(W, H, "home", 1, blobs, "".join(b), focus=.68)


def dissertation():
    W, H, rng = 1600, 560, random.Random(2)
    a, s = ACC["dissertation"], SEC["dissertation"]
    blobs = [(1460, 260, 330, 230, a, .5, 0), (1120, 330, 300, 160, s, .35, -10), (880, 160, 260, 110, "#b18cff", .3, 0),
             (600, 480, 380, 120, "#b18cff", .2, 0), (1300, 520, 300, 90, a, .25, 0)]
    sx, sy = 1555, 245
    rays = []
    for k in range(20):
        t = 2 * math.pi * k / 20
        r1, r2, w = 158, 196 + 26 * (k % 2), .07
        tip = (sx + r2 * math.cos(t), sy + r2 * math.sin(t))
        b1 = (sx + r1 * math.cos(t - w), sy + r1 * math.sin(t - w))
        b2 = (sx + r1 * math.cos(t + w), sy + r1 * math.sin(t + w))
        rays.append(f'<path d="M{b1[0]:.1f},{b1[1]:.1f} Q{(b1[0] + tip[0]) / 2 + 4:.1f},{(b1[1] + tip[1]) / 2:.1f} {tip[0]:.1f},{tip[1]:.1f} '
                    f'Q{(b2[0] + tip[0]) / 2 - 4:.1f},{(b2[1] + tip[1]) / 2:.1f} {b2[0]:.1f},{b2[1]:.1f} Z" fill="#ffe3a0" opacity=".6"/>')
    sun = (f'<radialGradient id="sun"><stop offset="0" stop-color="#fffdf0"/><stop offset=".45" stop-color="#ffe7a8"/>'
           f'<stop offset=".8" stop-color="{a}"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>'
           f'<circle cx="{sx}" cy="{sy}" r="330" fill="{a}" opacity=".22" filter="url(#soft)"/>'
           f'<g filter="url(#glow)">{"".join(rays)}</g><circle cx="{sx}" cy="{sy}" r="150" fill="url(#sun)"/>'
           f'<circle cx="{sx}" cy="{sy}" r="128" fill="none" stroke="#fff6d8" stroke-width="3" opacity=".6" filter="url(#wob)"/>')
    px, py, pr = 1078, 268, 78
    locked = (f'<clipPath id="cpl"><circle cx="{px}" cy="{py}" r="{pr}"/></clipPath>'
              f'<linearGradient id="dn" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1b2466"/><stop offset=".42" stop-color="#2d2f86"/>'
              f'<stop offset=".55" stop-color="#9a4f8c"/><stop offset=".72" stop-color="#ff9a62"/><stop offset="1" stop-color="#ffe2a4"/></linearGradient>'
              f'<circle cx="{px}" cy="{py}" r="{pr + 8}" fill="{a}" opacity=".12" filter="url(#soft)"/>'
              f'<g clip-path="url(#cpl)"><circle cx="{px}" cy="{py}" r="{pr}" fill="url(#dn)"/>'
              f'<circle cx="{px + 42}" cy="{py - 8}" r="30" fill="#fff1c0" opacity=".55" filter="url(#glow)"/>'
              + "".join(f'<path d="M{px + 5 + 9 * k},{py - 60 + 28 * k} q14,-9 28,0 t28,0" fill="none" stroke="#fff4e2" stroke-width="3" stroke-linecap="round" opacity=".45"/>' for k in range(4))
              + "".join(f'<circle cx="{px - 60 + rng.uniform(0, 45):.0f}" cy="{py - 50 + rng.uniform(0, 100):.0f}" r="{rng.uniform(1, 2.2):.1f}" fill="#cfe0ff" opacity=".8"/>' for _ in range(14))
              + f'</g><path d="M{px + 6},{py - pr + 2} A{pr},{pr} 0 0 1 {px + 6},{py + pr - 2}" fill="none" stroke="{CREAM}" stroke-width="3.5" opacity=".8" filter="url(#wob)"/>'
              f'<circle cx="{px}" cy="{py}" r="{pr}" fill="none" stroke="{INK}" stroke-width="2" opacity=".6" filter="url(#wob)"/>')
    # a light curve doodle along the bottom: transit dip, phase-curve hump, secondary eclipse
    pts = []
    for i in range(0, 381):
        x = 820 + i * 2
        ph = (x - 820) / 760 * 1.4 + 0.15
        pf = ph % 1
        f = 0.5 - 0.5 * math.cos(2 * math.pi * ph)            # phase curve: brightest near the eclipse
        d = min(pf, 1 - pf)
        if d < .035: f -= 1.6 * math.cos(math.pi * d / .07)   # rounded transit dip
        if abs(pf - .5) < .03: f -= (f + .05) * math.cos(math.pi * abs(pf - .5) / .06)   # eclipse: planet's light vanishes
        pts.append((x, 498 - 30 * f))
    curve = "M" + " L".join(f"{x:.0f},{y:.1f}" for x, y in pts)
    data = "".join(f'<circle cx="{x + rng.uniform(-2, 2):.1f}" cy="{y + rng.gauss(0, 6):.1f}" r="2.2" fill="{a}" opacity=".55"/>' for x, y in pts[::7])
    lc = f'{data}<path d="{curve}" fill="none" stroke="{CREAM}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" opacity=".8" filter="url(#wob)"/>'
    # a little telescope on an asteroid, pointed at the planet
    tx, ty = 960, 425
    ang = math.degrees(math.atan2(py - ty, px - tx))
    scope = (f'<ellipse cx="{tx + 5}" cy="{ty + 52}" rx="70" ry="26" fill="#5b4a8a" stroke="{INK}" stroke-width="2.5" filter="url(#wob)"/>'
             f'<ellipse cx="{tx - 15}" cy="{ty + 46}" rx="10" ry="4" fill="#3e3170"/><ellipse cx="{tx + 30}" cy="{ty + 55}" rx="7" ry="3" fill="#3e3170"/>'
             f'<path d="M{tx - 22},{ty + 40} L{tx},{ty} L{tx + 22},{ty + 42} M{tx},{ty} L{tx + 2},{ty + 44}" stroke="{CREAM}" stroke-width="3.5" stroke-linecap="round" fill="none"/>'
             f'<g transform="translate({tx},{ty}) rotate({ang:.1f})"><rect x="-38" y="-10" width="96" height="20" rx="7" fill="{CREAM}" stroke="{INK}" stroke-width="2.4"/>'
             f'<rect x="38" y="-13" width="22" height="26" rx="5" fill="{a}" stroke="{INK}" stroke-width="2.4"/>'
             f'<rect x="-6" y="-11" width="9" height="22" fill="{s}" opacity=".85"/></g>'
             f'<path d="M{tx + 60},{ty - 30} Q{(tx + px) / 2},{ty - 110} {px - 85},{py - 10}" fill="none" stroke="#fff1c8" stroke-width="2" stroke-dasharray="0.1 8" stroke-linecap="round" opacity=".55"/>')
    b = [sun, orbit(sx, sy, 478, 150, 4, "#ffe3a0", .4), locked, lc, scope,
         sparkle(1190, 150, 10, "#fff1c8", 1, 0, True), sparkle(980, 390, 7, a, 1, 0, True)]
    return W, H, frame(W, H, "dissertation", 2, blobs, "".join(b), focus=.7)


def paper_plane(x, y, rot, s, shade):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M0,0 L64,16 L0,30 L14,17 Z" fill="{CREAM}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M14,17 L64,16 L4,40 Z" fill="{shade}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')


def research():
    W, H, rng = 1600, 560, random.Random(3)
    a, s = ACC["research"], SEC["research"]
    blobs = [(1250, 300, 380, 200, s, .5, -8), (1450, 140, 240, 140, a, .4, 0), (1000, 420, 280, 120, a, .28, 0),
             (650, 200, 300, 110, "#6cb8ff", .2, 0), (1300, 500, 260, 80, "#ffb38a", .2, 0)]
    bx, by = 1180, 430
    lines = "".join(f'<path d="M{bx - 160 + 6 * k},{by - 36 + 13 * k} q70,-16 140,8" fill="none" stroke="{s}" stroke-width="2.4" opacity=".6"/>'
                    f'<path d="M{bx + 22 - 6 * k},{by - 28 + 13 * k} q70,-26 140,-10" fill="none" stroke="{s}" stroke-width="2.4" opacity=".6"/>' for k in range(4))
    book = (f'<g transform="rotate(-6 {bx} {by})" filter="url(#wob)">'
            f'<path d="M{bx},{by + 26} C{bx - 70},{by - 4} {bx - 140},{by} {bx - 200},{by + 20} L{bx - 205},{by + 52} C{bx - 140},{by + 34} {bx - 70},{by + 36} {bx},{by + 64} '
            f'C{bx + 70},{by + 36} {bx + 140},{by + 30} {bx + 205},{by + 44} L{bx + 200},{by + 12} C{bx + 140},{by - 6} {bx + 70},{by - 6} {bx},{by + 26}Z" fill="{a}" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M{bx},{by + 14} C{bx - 70},{by - 30} {bx - 130},{by - 30} {bx - 190},{by - 6} L{bx - 190},{by + 34} C{bx - 130},{by + 14} {bx - 70},{by + 16} {bx},{by + 54}Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M{bx},{by + 14} C{bx + 70},{by - 36} {bx + 130},{by - 38} {bx + 190},{by - 22} L{bx + 190},{by + 22} C{bx + 130},{by + 6} {bx + 70},{by + 10} {bx},{by + 54}Z" fill="#fff8ec" stroke="{INK}" stroke-width="3"/>'
            f'{lines}<path d="M{bx},{by + 14} L{bx},{by + 54}" stroke="{INK}" stroke-width="3"/></g>')
    swirl = trail(f"M{bx},{by - 10} C{bx - 40},{by - 120} {bx + 120},{by - 140} {bx + 90},{by - 220} C{bx + 70},{by - 280} {bx + 200},{by - 300} {bx + 230},{by - 330}", "#ffe0f0", .75)
    swirl2 = trail(f"M{bx - 40},{by - 20} C{bx - 120},{by - 110} {bx - 40},{by - 190} {bx - 150},{by - 250}", "#ffe0f0", .55)
    # a spiral galaxy under a magnifying glass
    gx, gy = 1468, 128
    arms = []
    for arm in range(2):
        for i in range(70):
            t = i / 70 * 3.4
            rr = 6 + 16 * t
            ang = t * 1.7 + arm * math.pi
            x, y = gx + rr * math.cos(ang), gy + 0.55 * rr * math.sin(ang)
            arms.append(f'<circle cx="{x + rng.gauss(0, 2):.1f}" cy="{y + rng.gauss(0, 2):.1f}" r="{rng.uniform(.8, 2.4):.1f}" fill="{rng.choice(["#ffe0f0", "#ffffff", s])}" opacity="{rng.uniform(.5, 1):.2f}"/>')
    galaxy = (f'<ellipse cx="{gx}" cy="{gy}" rx="70" ry="36" fill="{a}" opacity=".35" filter="url(#bigglow)"/><g filter="url(#glow)">{"".join(arms)}</g>'
              f'<circle cx="{gx}" cy="{gy}" r="9" fill="#fff6e8" filter="url(#glow)"/>')
    mag = (f'<circle cx="{gx - 22}" cy="{gy + 12}" r="66" fill="#bfe3ff" opacity=".1"/>'
           f'<g filter="url(#wob)"><circle cx="{gx - 22}" cy="{gy + 12}" r="66" fill="none" stroke="{CREAM}" stroke-width="9"/>'
           f'<circle cx="{gx - 22}" cy="{gy + 12}" r="66" fill="none" stroke="{INK}" stroke-width="2" opacity=".7"/>'
           f'<path d="M{gx - 70},{gy + 60} L{gx - 120},{gy + 112}" stroke="{a}" stroke-width="18" stroke-linecap="round"/>'
           f'<path d="M{gx - 70},{gy + 60} L{gx - 120},{gy + 112}" stroke="{INK}" stroke-width="2" stroke-linecap="round" opacity=".6"/></g>'
           f'<path d="M{gx - 60},{gy - 20} A50,50 0 0 1 {gx - 20},{gy - 42}" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>')
    # a quill writing a trail of sparkles
    qx, qy = 1010, 200
    quill = (f'<g transform="translate({qx},{qy}) rotate(35)" filter="url(#wob)"><path d="M0,0 C-26,-40 -18,-110 10,-150 C26,-110 30,-40 0,0Z" fill="{CREAM}" stroke="{INK}" stroke-width="2.4"/>'
             + "".join(f'<path d="M{2 + k * .3:.1f},{-20 - k * 14} l{-10 + k * .4:.1f},{-9}" stroke="{s}" stroke-width="2" opacity=".7"/>' for k in range(8))
             + f'<path d="M0,0 L6,-130" stroke="{INK}" stroke-width="2"/><path d="M0,0 L-3,14" stroke="{INK}" stroke-width="3" stroke-linecap="round"/></g>')
    qtrail = trail(f"M{qx - 8},{qy + 12} C{qx - 60},{qy + 40} {qx - 40},{qy + 90} {qx - 110},{qy + 110} C{qx - 160},{qy + 125} {qx - 170},{qy + 90} {qx - 220},{qy + 120}", "#ffe0f0", .6)
    b = [swirl, swirl2, qtrail, book, paper_plane(1250, 290, -28, 1.0, "#ffd1e6"), paper_plane(1305, 215, -40, .8, "#e4d6ff"),
         paper_plane(1080, 225, -60, .7, "#ffd1e6"), galaxy, mag, quill,
         planet("r1", 1530, 470, 22, "#ffb38a", "#ffe0c8", "#e0845a", rng, nb=3),
         sparkle(1310, 110, 9, "#fff", 1, 0, True), sparkle(1150, 330, 6, "#ffe0f0", 1, 0, True), sparkle(1420, 330, 8, a, 1, 0, True)]
    return W, H, frame(W, H, "research", 3, blobs, "".join(b), focus=.7)


def latex():
    W, H, rng = 1600, 560, random.Random(4)
    a, s = ACC["latex"], SEC["latex"]
    blobs = [(1250, 280, 400, 200, s, .45, -6), (1100, 420, 260, 120, a, .35, 0), (1460, 150, 240, 120, a, .3, 0),
             (700, 140, 300, 110, "#b18cff", .22, 0), (600, 470, 300, 110, s, .2, 0)]
    syms = [("∫", 1290, 400, 300, -8, a), ("Σ", 1060, 200, 110, -10, "#bdf7dc"), ("∂", 1478, 220, 112, 12, "#8cc8ff"),
            ("∇", 1120, 470, 76, 6, "#ffe3a0"), ("π", 1525, 470, 96, -8, a), ("ħ", 1030, 370, 74, 8, "#c6b4ff"),
            ("∞", 1395, 120, 78, -6, "#bdf7dc"), ("λ", 1185, 110, 64, 10, "#ffb38a"), ("√", 1170, 300, 58, -6, "#8cc8ff")]
    out = [constellation([(1060, 185), (1185, 95), (1395, 100), (1478, 190)], "#cfeee0", .4),
           constellation([(1030, 355), (1120, 450), (1290, 440), (1525, 455)], "#cfeee0", .35)]
    for ch, x, y, size, rot, col in syms:
        out.append(f'<text x="{x}" y="{y}" font-family="Latin Modern Math, DejaVu Serif" font-size="{size}" text-anchor="middle" '
                   f'fill="{col}" opacity=".18" transform="rotate({rot} {x} {y})" filter="url(#bigglow)">{ch}</text>'
                   f'<g filter="url(#wob)"><text x="{x}" y="{y}" font-family="Latin Modern Math, DejaVu Serif" font-size="{size}" text-anchor="middle" '
                   f'fill="{col}" stroke="{INK}" stroke-width="{max(1.5, size / 70):.1f}" paint-order="stroke" transform="rotate({rot} {x} {y})" filter="url(#glow)">{ch}</text></g>')
    out.append(sparkle(1345, 150, 9, "#fff", 1, 0, True))
    out.append(sparkle(1238, 205, 7, a, 1, 0, True))
    out.append(planet("l1", 1560, 330, 20, "#7fe3c4", "#c3f7e4", "#3ea886", rng, nb=3))
    # a little pen leaving a dotted trail
    out.append(trail("M640,500 C720,450 760,520 840,470 C900,432 930,470 980,450", "#cfeee0", .6))
    out.append(f'<g transform="translate(990,445) rotate(-55)" filter="url(#wob)"><rect x="-9" y="-80" width="18" height="70" rx="5" fill="{s}" stroke="{INK}" stroke-width="2.4"/>'
               f'<path d="M-9,-12 L9,-12 L0,14 Z" fill="{CREAM}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/><circle cx="0" cy="-2" r="2" fill="{INK}"/></g>')
    return W, H, frame(W, H, "latex", 4, blobs, "".join(out), focus=.7)


def python():
    W, H, rng = 1600, 560, random.Random(5)
    a, s = ACC["python"], SEC["python"]
    blobs = [(1260, 290, 380, 210, a, .45, -8), (1460, 430, 260, 120, s, .35, 0), (1000, 150, 260, 120, "#b18cff", .3, 0),
             (650, 450, 320, 110, s, .2, 0), (1500, 110, 200, 100, "#ff7eb6", .25, 0)]
    cx, cy, r = 1255, 285, 98
    body = "M860,500 C960,520 1010,420 1080,385 C1140,355 1180,410 1255,410 C1340,410 1400,380 1420,320 C1440,255 1390,215 1420,160 C1440,128 1480,118 1500,128"
    snake = (f'<linearGradient id="sn" gradientUnits="userSpaceOnUse" x1="860" y1="500" x2="1500" y2="128"><stop offset="0" stop-color="{s}"/>'
             f'<stop offset="1" stop-color="{a}"/></linearGradient>'
             f'<path d="{body}" fill="none" stroke="{a}" stroke-width="44" stroke-linecap="round" opacity=".18" filter="url(#bigglow)"/>'
             f'<g filter="url(#wob)"><path d="{body}" fill="none" stroke="{INK}" stroke-width="32" stroke-linecap="round"/>'
             f'<path d="{body}" fill="none" stroke="url(#sn)" stroke-width="26" stroke-linecap="round"/></g>'
             f'<path d="{body}" fill="none" stroke="#e8f6ff" stroke-width="7" stroke-dasharray="0.1 22" stroke-linecap="round" opacity=".95" filter="url(#glow)"/>'
             f'<path d="{body}" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-dasharray="40 30" stroke-linecap="round" opacity=".35" transform="translate(-4,-6)"/>')
    hx, hy = 1512, 126
    head = (f'<g filter="url(#wob)"><ellipse cx="{hx}" cy="{hy}" rx="30" ry="22" fill="{a}" stroke="{INK}" stroke-width="3" transform="rotate(-12 {hx} {hy})"/></g>'
            f'<circle cx="{hx + 6}" cy="{hy - 8}" r="6" fill="{INK}"/><circle cx="{hx + 8}" cy="{hy - 10}" r="2.2" fill="#fff"/>'
            f'<ellipse cx="{hx + 14}" cy="{hy + 6}" rx="5" ry="3" fill="#ff9cc4" opacity=".8"/>'
            f'<path d="M{hx + 28},{hy + 2} l18,4 m-6,-1.5 l8,-6 m-8,6 l8,5" stroke="#ff7eb6" stroke-width="3" stroke-linecap="round" fill="none"/>')
    chev = f'<text x="1000" y="150" font-family="DejaVu Sans Mono" font-weight="bold" font-size="46" fill="{a}" opacity=".7" filter="url(#glow)">&gt;&gt;&gt;</text>'
    b = [orbit(cx, cy, 200, 70, -12, "#cfe6ff", .35),
         planet("p", cx, cy, r, "#5d8fe0", "#9ccaff", "#3a5fb0", rng, nb=6),
         planet("p2", 1560, 430, 18, "#ffd36e", "#fff0c0", "#d8a040", rng, nb=2),
         snake, head, chev, sparkle(1545, 75, 8, "#fff", 1, 0, True), sparkle(1050, 300, 7, s, 1, 0, True),
         constellation([(980, 120), (1040, 90), (1110, 110)], "#cfe6ff", .35)]
    return W, H, frame(W, H, "python", 5, blobs, "".join(b), focus=.7)


def coding():
    W, H, rng = 1600, 560, random.Random(6)
    a, s = ACC["coding"], SEC["coding"]
    blobs = [(1260, 270, 380, 200, s, .4, -8), (1450, 430, 280, 120, a, .32, 0), (1000, 140, 260, 110, "#6cb8ff", .3, 0),
             (650, 450, 300, 110, a, .18, 0)]
    sx, sy = 1260, 250
    panel = lambda x0: (f'<rect x="{x0}" y="-24" width="120" height="48" rx="4" fill="#3d6fb8" stroke="{INK}" stroke-width="2.4"/>'
                        + "".join(f'<path d="M{x0 + 30 * k},-24 L{x0 + 30 * k},24" stroke="#9fd0ff" stroke-width="1.6" opacity=".7"/>' for k in range(1, 4))
                        + f'<path d="M{x0},0 L{x0 + 120},0" stroke="#9fd0ff" stroke-width="1.6" opacity=".7"/>')
    sat = (f'<g transform="translate({sx},{sy}) rotate(-18)" filter="url(#wob)">{panel(-178)}{panel(58)}'
           f'<path d="M-58,0 L-36,0 M36,0 L58,0" stroke="{CREAM}" stroke-width="4"/>'
           f'<rect x="-36" y="-32" width="72" height="64" rx="9" fill="#ffd36e" stroke="{INK}" stroke-width="2.6"/>'
           f'<rect x="-24" y="-18" width="48" height="10" rx="3" fill="{a}" opacity=".8"/><circle cx="-12" cy="12" r="5" fill="{s}"/><circle cx="6" cy="12" r="5" fill="#ff7eb6"/>'
           f'<path d="M0,32 L0,46" stroke="{CREAM}" stroke-width="4"/><path d="M-30,62 Q0,34 30,62 Z" fill="{CREAM}" stroke="{INK}" stroke-width="2.4"/>'
           f'<path d="M0,-32 L0,-56" stroke="{CREAM}" stroke-width="3"/><circle cx="0" cy="-60" r="5" fill="{a}"/></g>')
    arcs = "".join(f'<path d="M{sx - 60 - 34 * k},{sy + 120 + 28 * k} a{50 + 30 * k},{50 + 30 * k} 0 0 1 {60 + 40 * k},{30 + 20 * k}" fill="none" stroke="{a}" stroke-width="3" '
                   f'stroke-dasharray="0.1 9" stroke-linecap="round" opacity="{.8 - k * .2:.2f}"/>' for k in range(3))
    br = []
    for txt, x, y, size, rot, col in [("{ }", 1500, 150, 84, 12, a), ("&lt;/&gt;", 1065, 445, 62, -10, "#8cc8ff"), ("( )", 1490, 450, 62, -6, "#ffd36e"),
                                      ("#", 1000, 120, 54, 8, s), ("[ ]", 1150, 500, 46, 6, "#ff9cc4"), ("=", 1375, 85, 50, 0, "#c6b4ff")]:
        br.append(f'<g filter="url(#wob)"><text x="{x}" y="{y}" font-family="DejaVu Sans Mono" font-weight="bold" font-size="{size}" text-anchor="middle" '
                  f'fill="{col}" stroke="{INK}" stroke-width="3" paint-order="stroke" transform="rotate({rot} {x} {y})" filter="url(#glow)">{txt}</text></g>')
    circuit = []
    nodes = [(1330, 420), (1380, 420), (1380, 470), (1440, 470), (1440, 520), (1560, 520), (1560, 300), (1500, 300)]
    circuit.append(f'<path d="M' + " L".join(f"{x},{y}" for x, y in nodes) + f'" fill="none" stroke="{a}" stroke-width="2.2" opacity=".45"/>')
    circuit += [f'<circle cx="{x}" cy="{y}" r="4" fill="{a}" filter="url(#glow)"/>' for x, y in nodes[::2]]
    bits = "".join(f'<text x="{rng.uniform(900, 1580):.0f}" y="{rng.uniform(40, 540):.0f}" font-family="DejaVu Sans Mono" font-size="{rng.choice([14, 16, 18])}" '
                   f'fill="{a}" opacity="{rng.uniform(.25, .5):.2f}">{rng.choice(["0", "1"])}</text>' for _ in range(28))
    b = [bits, "".join(circuit), arcs, sat, "".join(br), planet("c1", 960, 470, 22, "#c8f07a", "#e8ffc0", "#8ab83e", rng, nb=3),
         planet("c2", 1560, 220, 16, "#8cc8ff", "#cfe6ff", "#5b8fd6", rng, nb=0, craters=2),
         sparkle(1120, 180, 9, "#fff", 1, 0, True), sparkle(1400, 330, 7, a, 1, 0, True)]
    return W, H, frame(W, H, "coding", 6, blobs, "".join(b), focus=.7)


def animation():
    W, H, rng = 1600, 560, random.Random(7)
    a, s = ACC["animation"], SEC["animation"]
    blobs = [(1270, 280, 400, 210, a, .5, -12), (1450, 120, 240, 120, s, .35, 0), (1000, 450, 300, 110, s, .25, 0),
             (650, 160, 300, 110, "#6cb8ff", .2, 0)]
    # film strip: frames placed along a wavy curve, each showing the moon at a later phase
    curve = lambda t: (985 + 640 * t, 600 - 560 * t + 70 * math.sin(2 * math.pi * 1.15 * t))
    pts = [curve(i / 2000) for i in range(2001)]
    cum = [0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.dist(pts[i], pts[i - 1]))
    frames, defs_, k, target = [], [], 0, 30.0
    for i in range(1, len(pts)):
        if cum[i] >= target:
            x, y = pts[i]
            ang = math.degrees(math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]))
            ph = (k % 12) / 12
            mr = 19
            off = 2 * mr * (1 - abs(2 * ph - 1)) if ph else 2 * mr       # shadow disc offset: full -> crescent -> new
            defs_.append(f'<clipPath id="mf{k}"><circle cx="0" cy="0" r="{mr}"/></clipPath>')
            holes = "".join(f'<rect x="{-38 + 13 * j}" y="-35" width="7" height="6" rx="1.5" fill="#efe6ff" opacity=".85"/>'
                            f'<rect x="{-38 + 13 * j}" y="29" width="7" height="6" rx="1.5" fill="#efe6ff" opacity=".85"/>' for j in range(6))
            frames.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang + 90:.1f})"><rect x="-41" y="-40" width="82" height="80" fill="#241c48" stroke="{INK}" stroke-width="2"/>'
                          f'{holes}<rect x="-32" y="-24" width="64" height="48" rx="3" fill="#120f2e"/>'
                          f'<g clip-path="url(#mf{k})"><circle r="{mr}" fill="#ffe3a0"/><circle cx="{off if ph < .5 else -off:.1f}" r="{mr}" fill="#2a2458"/></g>'
                          f'<circle r="{mr}" fill="none" stroke="#fff4e2" stroke-width="1.2" opacity=".5"/></g>')
            k += 1
            target += 86
    strip = "".join(defs_) + f'<g filter="url(#wob)">{"".join(frames)}</g>'
    # a bouncing ball, like the first animation in the course
    gy, xs, hts = 300, [985, 1065, 1130, 1180, 1218], [110, 70, 42, 22]
    arcs, balls = [], []
    for i in range(4):
        x0, x1, h = xs[i], xs[i + 1], hts[i]
        arcs.append(f'<path d="M{x0},{gy} Q{(x0 + x1) / 2},{gy - 2 * h} {x1},{gy}" fill="none" stroke="{CREAM}" stroke-width="2.5" stroke-dasharray="0.1 9" stroke-linecap="round" opacity=".6"/>')
    for i, (arc, f, op) in enumerate([(0, .5, .35), (1, .45, .55), (2, .6, .75), (3, 1.0, 1)]):
        x0, x1, h = xs[arc], xs[arc + 1], hts[arc]
        x, y = x0 + f * (x1 - x0), gy - 4 * h * f * (1 - f) - 14
        balls.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{s}" stroke="{INK}" stroke-width="2.4" opacity="{op}" filter="url(#wob)"/>'
                     f'<circle cx="{x - 5:.1f}" cy="{y - 5:.1f}" r="4" fill="#fff" opacity="{op * .8:.2f}"/>')
    ground = f'<path d="M960,{gy + 1} L1240,{gy + 1}" stroke="{CREAM}" stroke-width="2.5" opacity=".35" filter="url(#wob)"/>'
    b = [orbit(1300, 270, 260, 90, -20, "#e6dcff", .3), strip, ground, "".join(arcs), "".join(balls),
         planet("a1", 1500, 420, 36, "#c9b8ff", "#e6dcff", "#8f78dd", rng, nb=4),
         crescent(1450, 275, 24, "#ffe3a0", "a"), sparkle(1420, 220, 9, "#fff", 1, 0, True), sparkle(1150, 330, 7, s, 1, 0, True)]
    return W, H, frame(W, H, "animation", 7, blobs, "".join(b), focus=.7)


def medical():
    W, H, rng = 1600, 560, random.Random(8)
    a, s = ACC["medical"], SEC["medical"]
    blobs = [(1290, 280, 380, 210, s, .45, -6), (1100, 420, 280, 120, a, .32, 0), (1480, 120, 220, 110, a, .3, 0),
             (700, 160, 280, 110, "#6cb8ff", .22, 0), (650, 470, 300, 100, s, .18, 0)]
    # heartbeat line along the bottom
    ecg, x = [], 600
    pts = [(600, 500)]
    for beat in (880, 1120, 1360):
        pts += [(beat - 40, 500), (beat - 28, 488), (beat - 16, 500), (beat - 6, 506), (beat, 440), (beat + 8, 522), (beat + 16, 500), (beat + 40, 500), (beat + 56, 486), (beat + 72, 500)]
    pts.append((1600, 500))
    ecg = (f'<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + f'" fill="none" stroke="{a}" stroke-width="4" stroke-linejoin="round" opacity=".85" filter="url(#glow)"/>')
    # DNA helix rising diagonally
    ax0, ay0, ax1, ay1 = 960, 470, 1080, 60
    L = math.dist((ax0, ay0), (ax1, ay1))
    ux, uy = (ax1 - ax0) / L, (ay1 - ay0) / L
    px, py = -uy, ux
    s1, s2, rungs = [], [], []
    for i in range(0, 241):
        t = i / 240
        cx_, cy_ = ax0 + ux * L * t, ay0 + uy * L * t
        w = 46 * math.sin(2 * math.pi * 2.6 * t)
        s1.append((cx_ + px * w, cy_ + py * w)); s2.append((cx_ - px * w, cy_ - py * w))
        if i % 10 == 5:
            rungs.append(f'<path d="M{s1[-1][0]:.1f},{s1[-1][1]:.1f} L{s2[-1][0]:.1f},{s2[-1][1]:.1f}" stroke="{rng.choice([a, "#ffe3a0", "#8cc8ff", "#7fe3c4"])}" stroke-width="5" stroke-linecap="round" opacity=".75"/>')
    strand = lambda P, col: (f'<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in P) + f'" fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round" opacity=".95"/>')
    dna = (f'<g filter="url(#wob)">{"".join(rungs)}{strand(s1, CREAM)}{strand(s2, "#ffc2d4")}</g>'
           + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#fff" filter="url(#glow)"/>' for x, y in s1[::30]))
    # CT gantry ring with a small planet being scanned
    gx, gy, R1, R2 = 1310, 270, 178, 112
    gantry = (f'<radialGradient id="gr" cx=".5" cy=".42" r=".6"><stop offset=".6" stop-color="#fff4e2"/><stop offset=".85" stop-color="#e6dcff"/><stop offset="1" stop-color="#b9a8ee"/></radialGradient>'
              f'<mask id="gm"><circle cx="{gx}" cy="{gy}" r="{R1}" fill="#fff"/><circle cx="{gx}" cy="{gy}" r="{R2}" fill="#000"/></mask>'
              f'<circle cx="{gx}" cy="{gy}" r="{R1 + 6}" fill="{a}" opacity=".22" filter="url(#bigglow)"/>'
              f'<path d="M{gx},{gy - R2 + 6} L{gx - 92},{gy + 70} L{gx + 92},{gy + 70} Z" fill="{a}" opacity=".16"/>'
              + "".join(f'<path d="M{gx},{gy - R2 + 6} L{gx + dx},{gy + 74}" stroke="{a}" stroke-width="1.6" stroke-dasharray="3 6" opacity=".6"/>' for dx in (-80, -40, 0, 40, 80))
              + planet("m1", gx, gy + 12, 48, "#ff9c9c", "#ffd0d0", "#d96a7a", rng, nb=4)
              + f'<g filter="url(#wob)"><circle cx="{gx}" cy="{gy}" r="{R1}" fill="url(#gr)" mask="url(#gm)"/>'
              f'<circle cx="{gx}" cy="{gy}" r="{R1}" fill="none" stroke="{INK}" stroke-width="3"/><circle cx="{gx}" cy="{gy}" r="{R2}" fill="none" stroke="{INK}" stroke-width="3"/>'
              f'<circle cx="{gx}" cy="{gy}" r="{R2 + 12}" fill="none" stroke="{a}" stroke-width="6" stroke-dasharray="10 8" opacity=".8"/></g>'
              f'<rect x="{gx - 22}" y="{gy - R1 + 18}" width="44" height="18" rx="5" fill="{a}" stroke="{INK}" stroke-width="2.4"/>'
              f'<circle cx="{gx + 120}" cy="{gy + 100}" r="7" fill="#7fe3c4" stroke="{INK}" stroke-width="2"/>'
              f'<path d="M{gx - 140},{gy - 70} A160,160 0 0 1 {gx - 70},{gy - 140}" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".6"/>')
    heart = lambda x, y, sc, col, op: (f'<path d="M0,6 C-12,-6 -6,-16 0,-8 C6,-16 12,-6 0,6Z" transform="translate({x},{y}) scale({sc})" fill="{col}" opacity="{op}" filter="url(#glow)"/>')
    b = [ecg, dna, gantry, heart(1530, 110, 2.2, a, .9), heart(1100, 160, 1.6, "#ffc2d4", .8), heart(1540, 420, 1.4, s, .8),
         sparkle(1180, 420, 8, "#fff", 1, 0, True), sparkle(1520, 300, 7, a, 1, 0, True),
         planet("m2", 1560, 210, 16, "#8cc8ff", "#cfe6ff", "#5b8fd6", rng, nb=2)]
    return W, H, frame(W, H, "medical", 8, blobs, "".join(b), focus=.72)


SCENES = {"home": home, "dissertation": dissertation, "research": research, "latex": latex, "python": python,
          "coding": coding, "animation": animation, "medical": medical}


async def render(names):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for n in names:
            W, H, svg = SCENES[n]()
            page = await (await b.new_context(viewport={"width": W, "height": H})).new_page()
            await page.set_content(f'<html><body style="margin:0;background:#080c2a">{svg}</body></html>')
            await page.wait_for_timeout(300)
            tmp = Path(f"/tmp/whimsy_{n}.png")
            await page.screenshot(path=str(tmp), clip={"x": 0, "y": 0, "width": W, "height": H})
            Image.open(tmp).convert("RGB").save(ART / f"{n}.jpg", quality=88, optimize=True, progressive=True)
            (Path("/tmp") / f"whimsy_{n}.svg").write_text(svg)
            print(n, (ART / f"{n}.jpg").stat().st_size // 1024, "KB")
        await b.close()


if __name__ == "__main__":
    asyncio.run(render(sys.argv[1:] or list(SCENES)))
