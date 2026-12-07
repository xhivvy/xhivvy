"""Painterly banner art with cats: swirling brushstroke skies, chunky glowing stars, meteors, and a cat in every scene.
Rendered from SVG with headless Chrome.
Run:  python3 make_painterly.py            (all scenes)
      python3 make_painterly.py home latex (just some)
Output: site/assets/art/<name>.jpg"""
import asyncio, math, random, sys
from pathlib import Path
from PIL import Image

ART = Path(__file__).resolve().parent.parent / "site" / "assets" / "art"
INK = "#120f2c"
CREAM = "#fff3dc"
YEL = "#ffd84a"

PAL = {   # deep, mid, bright, highlight colours for the brushwork of each scene
    "home":         ["#1b2a6b", "#2f7f9a", "#3fc1c9", "#f6a04d", "#ff7eb6", "#ffe7a3"],
    "dissertation": ["#2a1f6b", "#7a3c8f", "#e0663d", "#ff9e5e", "#ffd36e", "#fff0c2"],
    "research":     ["#2a1c66", "#7b3fa0", "#c04f9e", "#ff7eb6", "#ffb38a", "#ffe6f2"],
    "latex":        ["#123a5c", "#1f7a80", "#3fc1a0", "#5ee6a8", "#ffb3d9", "#fff3c4"],
    "python":       ["#1a2a72", "#2a5fb8", "#3fa0e0", "#6cd4ff", "#5ee6a8", "#eaf8ff"],
    "coding":       ["#13324a", "#1f6b6b", "#4fb87a", "#b5e853", "#ff9cc4", "#fff3c4"],
    "animation":    ["#251a6b", "#5a2fa0", "#9a5ce0", "#ff7eb6", "#ffb3d9", "#f4e8ff"],
    "medical":      ["#2a1b5e", "#6a2f8a", "#c0466e", "#ff6b6b", "#ffb08a", "#fff0e6"],
}


# ------------------------------------------------------------------ texture and filters
def defs(seed):
    return f'''<defs>
<radialGradient id="vig" cx=".64" cy=".5" r=".8"><stop offset=".5" stop-color="#05061a" stop-opacity="0"/><stop offset="1" stop-color="#05061a" stop-opacity=".6"/></radialGradient>
<filter id="brush" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="{seed}" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="7" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="wob" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="turbulence" baseFrequency="0.03" numOctaves="2" seed="{seed + 3}" result="w"/>
  <feDisplacementMap in="SourceGraphic" in2="w" scale="4" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%">
  <feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="bigglow" x="-100%" y="-100%" width="300%" height="300%">
  <feGaussianBlur stdDeviation="16" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="haze" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="{seed + 11}" stitchTiles="stitch"/>
  <feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 0.22"/></feComponentTransfer>
</filter>
</defs>'''


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def flow(x, y, vortices, drift):
    vx, vy = drift[0], drift[1] + 0.45 * math.sin(x / 170 + y / 260)
    for cx, cy, sgn, R in vortices:
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy) + 1e-6
        f = math.exp(-(r / R) ** 2) * 1.6 + 0.25 * math.exp(-r / (2.5 * R))
        vx += (-dy / r * sgn - 0.28 * dx / r) * f
        vy += (dx / r * sgn - 0.28 * dy / r) * f
    n = math.hypot(vx, vy) + 1e-9
    return vx / n, vy / n


def brushwork(W, H, rng, pal, vortices, drift=(1, -0.15), n=3200, left=0.36):
    """Thousands of short curved strokes that follow a swirling flow field."""
    layers = [[], [], []]
    tries = 0
    while sum(map(len, layers)) < n and tries < n * 6:
        tries += 1
        x, y = rng.uniform(-40, W + 40), rng.uniform(-40, H + 40)
        dens = 0.07 + 0.93 * smooth(W * left, W * (left + 0.3), x)
        if rng.random() > dens:
            continue
        near = min((math.hypot(x - cx, y - cy) / R for cx, cy, _, R in vortices), default=3)
        if near < .5:   idx = rng.choice([3, 4, 5, 5, 4])
        elif near < 1.1: idx = rng.choice([2, 3, 4, 3, 1])
        else:           idx = rng.choice([0, 0, 1, 1, 2])
        if x < W * left:
            idx = min(idx, rng.choice([0, 0, 1]))
        col = pal[idx]
        L, step = rng.randint(3, 9), rng.uniform(4, 8)
        pts = [(x, y)]
        for _ in range(L):
            ux, uy = flow(x, y, vortices, drift)
            x, y = x + ux * step, y + uy * step
            pts.append((x, y))
        w = rng.uniform(2.5, 8) * (1.25 if idx <= 1 else 1)
        op = rng.uniform(.55, .95) if idx >= 2 else rng.uniform(.35, .7)
        d = "M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts)
        layer = 0 if idx <= 1 else (1 if idx <= 3 else 2)
        layers[layer].append(f'<path d="{d}" stroke="{col}" stroke-width="{w:.1f}" opacity="{op:.2f}"/>')
    g = '<g fill="none" stroke-linecap="round" stroke-linejoin="round" filter="url(#brush)">'
    return "".join(g + "".join(l) + "</g>" for l in layers)


def confetti(W, H, rng, pal, n=260, left=0.36):
    out = []
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if rng.random() > 0.15 + 0.85 * smooth(W * left, W * (left + 0.3), x):
            continue
        col = rng.choice([pal[3], pal[4], pal[5], YEL, "#ffffff", "#c6b4ff"])
        r = rng.uniform(1.2, 4.2)
        if rng.random() < .3:
            out.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r + 1.5:.1f}" ry="{r + .5:.1f}" fill="none" stroke="{col}" stroke-width="1.6" opacity="{rng.uniform(.6, 1):.2f}" transform="rotate({rng.uniform(0, 180):.0f} {x:.0f} {y:.0f})"/>')
        else:
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{col}" opacity="{rng.uniform(.6, 1):.2f}"/>')
    for _ in range(int(n * 1.4)):   # tiny distant stars everywhere
        out.append(f'<circle cx="{rng.uniform(0, W):.0f}" cy="{rng.uniform(0, H):.0f}" r="{rng.choice([.6, .8, 1, 1.3])}" fill="#fff" opacity="{rng.uniform(.3, .9):.2f}"/>')
    return "".join(out)


def chunky_star(x, y, r, rng, col=YEL, pts=None, ticks=True):
    n = pts or rng.choice([5, 5, 6, 7, 8])
    rot = rng.uniform(0, 360)
    P = []
    for i in range(2 * n):
        a = math.pi / n * i + math.radians(rot)
        rr = (r * rng.uniform(.85, 1.15)) if i % 2 == 0 else r * rng.uniform(.38, .5)
        P.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    out = [f'<polygon points="{" ".join(P)}" fill="{col}" stroke="#fff6c8" stroke-width="{r * .12:.1f}" stroke-linejoin="round" filter="url(#glow)"/>',
           f'<circle cx="{x}" cy="{y}" r="{r * .22:.1f}" fill="#fffbe8" opacity=".9"/>']
    if ticks:
        for k in range(rng.randint(3, 5)):
            a = rng.uniform(0, 2 * math.pi)
            r1, r2 = r * 1.35, r * rng.uniform(1.7, 2.1)
            out.append(f'<path d="M{x + r1 * math.cos(a):.1f},{y + r1 * math.sin(a):.1f} L{x + r2 * math.cos(a):.1f},{y + r2 * math.sin(a):.1f}" '
                       f'stroke="{col}" stroke-width="{max(1.5, r * .12):.1f}" stroke-linecap="round" opacity=".9"/>')
    return "".join(out)


def glint(x, y, s, col="#fff", op=1):
    k = .14
    d = f"M0,-1 C{k},-{k} {k},-{k} 1,0 C{k},{k} {k},{k} 0,1 C-{k},{k} -{k},{k} -1,0 C-{k},-{k} -{k},-{k} 0,-1Z"
    return f'<path d="{d}" transform="translate({x:.0f},{y:.0f}) scale({s:.1f})" fill="{col}" opacity="{op}" filter="url(#glow)"/>'


def stars(W, H, rng, pal, n_big=9, n_glint=22, left=0.4, avoid=()):
    out = []
    placed = 0
    while placed < n_big:
        x, y = rng.uniform(W * left, W - 20), rng.uniform(25, H - 25)
        if any(math.hypot(x - ax, y - ay) < ar for ax, ay, ar in avoid):
            continue
        out.append(chunky_star(x, y, rng.uniform(7, 16), rng, rng.choice([YEL, YEL, "#ffe98a", pal[4]])))
        placed += 1
    for _ in range(n_glint):
        out.append(glint(rng.uniform(W * .25, W), rng.uniform(10, H - 10), rng.uniform(3, 8), rng.choice(["#fff", "#fff3c4", pal[5]]), rng.uniform(.7, 1)))
    return "".join(out)


def meteor(x, y, ang, L, rng, cols):
    """A painterly shooting star: head at (x, y), tail pointing along `ang` (degrees)."""
    a = math.radians(ang)
    ux, uy, px, py = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    out = []
    for k in range(34):
        t0 = rng.uniform(0, .25)
        t1 = rng.uniform(.45, 1.0)
        off = rng.gauss(0, 1) * 7 * (1 + t1)
        col = cols[min(len(cols) - 1, int(t1 * len(cols)))]
        x0, y0 = x + ux * L * t0 + px * off * .4, y + uy * L * t0 + py * off * .4
        x1, y1 = x + ux * L * t1 + px * off, y + uy * L * t1 + py * off
        out.append(f'<path d="M{x0:.0f},{y0:.0f} L{x1:.0f},{y1:.0f}" stroke="{col}" stroke-width="{rng.uniform(2, 7) * (1.2 - t1 * .6):.1f}" '
                   f'stroke-linecap="round" opacity="{rng.uniform(.5, .9):.2f}"/>')
    out.append(f'<ellipse cx="{x}" cy="{y}" rx="11" ry="8" transform="rotate({ang} {x} {y})" fill="#fffbe8" filter="url(#glow)"/>')
    return '<g filter="url(#brush)">' + "".join(out) + "</g>"


def galaxy_core(x, y, r, col):
    return (f'<circle cx="{x}" cy="{y}" r="{r * 2.2:.0f}" fill="{col}" opacity=".28" filter="url(#haze)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r:.0f}" fill="#fff6dc" opacity=".85" filter="url(#bigglow)"/>')


def planet(pid, cx, cy, r, cols, rng, light=(-0.5, -0.55), ring=None):
    """Painterly planet: banded brushstrokes inside a circle, soft shading, glowing rim. cols = [base, band1, band2]."""
    lx, ly = light
    base, b1, b2 = cols
    out = [f'<clipPath id="pc{pid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>',
           f'<radialGradient id="ps{pid}" cx="{.5 + lx * .5:.2f}" cy="{.5 + ly * .5:.2f}" r=".95"><stop offset="0" stop-color="#fff" stop-opacity=".35"/>'
           '<stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset=".75" stop-color="#0a0726" stop-opacity=".45"/>'
           '<stop offset="1" stop-color="#05041a" stop-opacity=".85"/></radialGradient>',
           f'<circle cx="{cx}" cy="{cy}" r="{r * 1.25:.0f}" fill="{b1}" opacity=".25" filter="url(#haze)"/>']
    if ring:
        out.append(ring_half(pid, cx, cy, r, ring, "back"))
    out.append(f'<g clip-path="url(#pc{pid})"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{base}"/><g filter="url(#brush)" stroke-linecap="round" fill="none">')
    for _ in range(int(r * 1.6)):
        y0 = rng.uniform(cy - r, cy + r)
        x0 = rng.uniform(cx - r * 1.1, cx + r * .6)
        L = rng.uniform(r * .3, r * .9)
        bend = rng.uniform(-r * .05, r * .05)
        out.append(f'<path d="M{x0:.0f},{y0:.0f} q{L / 2:.0f},{bend:.0f} {L:.0f},0" stroke="{rng.choice([b1, b2, b1, base])}" stroke-width="{rng.uniform(r * .04, r * .12):.1f}" opacity="{rng.uniform(.5, .9):.2f}"/>')
    out.append(f'</g><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#ps{pid})"/></g>')
    a0 = math.atan2(ly, lx)
    x1, y1 = cx + (r - 2) * math.cos(a0 - 1.1), cy + (r - 2) * math.sin(a0 - 1.1)
    x2, y2 = cx + (r - 2) * math.cos(a0 + 1.1), cy + (r - 2) * math.sin(a0 + 1.1)
    out.append(f'<path d="M{x1:.0f},{y1:.0f} A{r - 2},{r - 2} 0 0 1 {x2:.0f},{y2:.0f}" fill="none" stroke="#fff6e0" stroke-width="{max(2.5, r * .045):.1f}" stroke-linecap="round" opacity=".8" filter="url(#wob)"/>')
    if ring:
        out.append(ring_half(pid, cx, cy, r, ring, "front"))
    return "".join(out)


def ring_half(pid, cx, cy, r, ring, half):
    ang, cols = ring
    rx, ry = r * 1.85, r * .42
    y, h = (cy - ry - 30, ry + 30) if half == "back" else (cy, ry + 30)
    out = [f'<g transform="rotate({ang} {cx} {cy})"><clipPath id="rh{pid}{half}"><rect x="{cx - rx - 30}" y="{y}" width="{2 * rx + 60}" height="{h}"/></clipPath>'
           f'<g clip-path="url(#rh{pid}{half})" filter="url(#brush)" fill="none">']
    for i, col in enumerate(cols):
        f = 1 - i * .07
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * f:.0f}" ry="{ry * f:.0f}" stroke="{col}" stroke-width="{7 - i}" opacity=".9"/>')
    out.append("</g></g>")
    return "".join(out)


# ------------------------------------------------------------------ cats
def cat_back(x, y, s, fur, stripe, glowcol, tail_side=1, look=-8):
    """A cat sitting with its back to us, gazing at the sky."""
    t = tail_side
    return f'''<g transform="translate({x},{y}) scale({s})">
<g opacity=".85" filter="url(#bigglow)"><path d="M-30,0 C-36,-30 -24,-58 0,-62 C24,-58 36,-30 30,0 Z" fill="{glowcol}"/><ellipse cx="0" cy="-78" rx="25" ry="22" fill="{glowcol}"/></g>
<path d="M{26 * t},-6 C{56 * t},-4 {66 * t},-26 {56 * t},-50 C{50 * t},-62 {40 * t},-58 {44 * t},-48" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>
<path d="M{26 * t},-6 C{56 * t},-4 {66 * t},-26 {56 * t},-50 C{50 * t},-62 {40 * t},-58 {44 * t},-48" fill="none" stroke="{fur}" stroke-width="8" stroke-linecap="round"/>
<path d="M-30,0 C-36,-30 -24,-58 0,-62 C24,-58 36,-30 30,0 Z" fill="{fur}" stroke="{INK}" stroke-width="3"/>
<path d="M-14,-40 q8,-5 16,0 M-18,-24 q10,-6 22,0 M-20,-10 q12,-5 26,0" fill="none" stroke="{stripe}" stroke-width="4" stroke-linecap="round" opacity=".8"/>
<g transform="rotate({look} 0 -78)">
<path d="M-21,-88 L-19,-114 L-3,-97 Z" fill="{fur}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
<path d="M21,-88 L19,-114 L3,-97 Z" fill="{fur}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
<ellipse cx="0" cy="-78" rx="25" ry="22" fill="{fur}" stroke="{INK}" stroke-width="3"/>
<path d="M-8,-96 q8,-4 16,0 M-6,-88 q6,-3 12,0" fill="none" stroke="{stripe}" stroke-width="3.5" stroke-linecap="round" opacity=".8"/>
</g>
<path d="M-26,-40 C-28,-20 -24,-8 -18,-2" fill="none" stroke="#fff6e0" stroke-width="3" stroke-linecap="round" opacity=".5"/>
</g>'''


def cat_front(x, y, s, fur, stripe, glowcol, paw_up=False, eyes="#2b2160", tail_side=1, extra=""):
    """A cat sitting facing us, big eyes and a little smile."""
    t = tail_side
    paw = ('<ellipse cx="33" cy="-50" rx="9" ry="7" fill="{f}" stroke="{k}" stroke-width="2.5" transform="rotate(-30 33 -50)"/>'
           '<path d="M22,-34 C28,-40 30,-44 31,-46" stroke="{k}" stroke-width="2.5" fill="none"/>').format(f=fur, k=INK) if paw_up else \
          f'<ellipse cx="12" cy="-3" rx="10" ry="6" fill="{fur}" stroke="{INK}" stroke-width="2.5"/>'
    return f'''<g transform="translate({x},{y}) scale({s})">
<g opacity=".8" filter="url(#bigglow)"><path d="M-30,0 C-38,-34 -22,-60 0,-60 C22,-60 38,-34 30,0 Z" fill="{glowcol}"/><ellipse cx="0" cy="-78" rx="30" ry="26" fill="{glowcol}"/></g>
<path d="M{-26 * t},-4 C{-60 * t},-2 {-64 * t},-30 {-50 * t},-44 C{-44 * t},-50 {-38 * t},-44 {-44 * t},-38" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>
<path d="M{-26 * t},-4 C{-60 * t},-2 {-64 * t},-30 {-50 * t},-44 C{-44 * t},-50 {-38 * t},-44 {-44 * t},-38" fill="none" stroke="{fur}" stroke-width="8" stroke-linecap="round"/>
<path d="M-30,0 C-38,-34 -22,-60 0,-60 C22,-60 38,-34 30,0 Z" fill="{fur}" stroke="{INK}" stroke-width="3"/>
<ellipse cx="0" cy="-30" rx="13" ry="20" fill="#fff6e6" opacity=".55"/>
<ellipse cx="-12" cy="-3" rx="10" ry="6" fill="{fur}" stroke="{INK}" stroke-width="2.5"/>{paw}
<path d="M-27,-86 L-25,-114 L-7,-99 Z" fill="{fur}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
<path d="M27,-86 L25,-114 L7,-99 Z" fill="{fur}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
<path d="M-22,-92 L-21,-106 L-12,-98 Z M22,-92 L21,-106 L12,-98 Z" fill="#ff9cc4" opacity=".8"/>
<ellipse cx="0" cy="-78" rx="30" ry="25" fill="{fur}" stroke="{INK}" stroke-width="3"/>
<path d="M-6,-100 l2,8 M0,-101 l0,8 M6,-100 l-2,8" stroke="{stripe}" stroke-width="3" stroke-linecap="round" opacity=".8"/>
<ellipse cx="-11" cy="-80" rx="6.5" ry="8" fill="{eyes}"/><ellipse cx="11" cy="-80" rx="6.5" ry="8" fill="{eyes}"/>
<circle cx="-9" cy="-83" r="2.6" fill="#fff"/><circle cx="13" cy="-83" r="2.6" fill="#fff"/>
<circle cx="-12" cy="-77" r="1.2" fill="#fff" opacity=".8"/><circle cx="10" cy="-77" r="1.2" fill="#fff" opacity=".8"/>
<path d="M-3,-71 L3,-71 L0,-68 Z" fill="#ff8fb0"/>
<path d="M-5,-66 Q-2.5,-63 0,-66 Q2.5,-63 5,-66" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>
<ellipse cx="-20" cy="-70" rx="5" ry="3" fill="#ff8fb0" opacity=".45"/><ellipse cx="20" cy="-70" rx="5" ry="3" fill="#ff8fb0" opacity=".45"/>
<path d="M-14,-70 L-34,-74 M-14,-67 L-33,-65 M14,-70 L34,-74 M14,-67 L33,-65" stroke="#fff6e0" stroke-width="1.4" opacity=".7"/>
{extra}</g>'''


def cat_curl(x, y, s, fur, stripe, glowcol):
    """A cat curled up asleep."""
    return f'''<g transform="translate({x},{y}) scale({s})">
<ellipse cx="0" cy="-26" rx="66" ry="34" fill="{glowcol}" opacity=".8" filter="url(#bigglow)"/>
<ellipse cx="4" cy="-26" rx="58" ry="28" fill="{fur}" stroke="{INK}" stroke-width="3"/>
<path d="M0,-50 q6,10 0,22 M18,-50 q6,10 0,22 M36,-44 q5,8 0,18" fill="none" stroke="{stripe}" stroke-width="4" stroke-linecap="round" opacity=".75"/>
<path d="M58,-18 C66,4 20,10 -20,2 C-34,0 -44,-4 -46,-10" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>
<path d="M58,-18 C66,4 20,10 -20,2 C-34,0 -44,-4 -46,-10" fill="none" stroke="{fur}" stroke-width="9" stroke-linecap="round"/>
<path d="M-56,-46 L-60,-70 L-42,-56 Z M-34,-54 L-26,-74 L-20,-52 Z" fill="{fur}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
<circle cx="-40" cy="-34" r="23" fill="{fur}" stroke="{INK}" stroke-width="3"/>
<path d="M-50,-36 q4,4 8,0 M-36,-36 q4,4 8,0" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>
<path d="M-42,-27 L-38,-27 L-40,-25 Z" fill="#ff8fb0"/>
<ellipse cx="-54" cy="-28" rx="4" ry="2.5" fill="#ff8fb0" opacity=".5"/><ellipse cx="-26" cy="-28" rx="4" ry="2.5" fill="#ff8fb0" opacity=".5"/>
<text x="-20" y="-70" font-family="DejaVu Sans" font-weight="bold" font-size="16" fill="{CREAM}" opacity=".85">z</text>
<text x="-6" y="-86" font-family="DejaVu Sans" font-weight="bold" font-size="22" fill="{CREAM}" opacity=".7">z</text>
</g>'''



# ------------------------------------------------------------------ painted cat silhouettes
CAT_SHAPES = {
    "sit": ('<path d="M-30,0 C-36,-30 -24,-58 0,-62 C24,-58 36,-30 30,0 Z"/>'
            '<ellipse cx="0" cy="-78" rx="25" ry="22"/>'
            '<path d="M-21,-88 L-19,-114 L-3,-97 Z M21,-88 L19,-114 L3,-97 Z" stroke-linejoin="round"/>',
            '<path d="M26,-6 C56,-4 66,-26 56,-50 C50,-62 40,-58 44,-48" fill="none" stroke-width="10" stroke-linecap="round"/>'),
    "curl": ('<ellipse cx="4" cy="-26" rx="58" ry="28"/><circle cx="-40" cy="-34" r="23"/>'
             '<path d="M-56,-46 L-60,-70 L-42,-56 Z M-34,-54 L-26,-74 L-20,-52 Z" stroke-linejoin="round"/>',
             '<path d="M58,-18 C66,4 20,10 -20,2 C-34,0 -44,-4 -46,-10" fill="none" stroke-width="11" stroke-linecap="round"/>'),
}


def painted_cat(uid, kind, x, y, s, accent, flip=1, tilt=0, seed=0):
    """A cat painted in brushstrokes: dark furry silhouette, glowing rim of the scene's colour."""
    rng = random.Random(seed)
    body, tail = CAT_SHAPES[kind]
    tr = f'translate({x},{y}) scale({s * flip},{s}) rotate({tilt})'
    shape = lambda fill, stroke, sw: f'<g fill="{fill}" stroke="{stroke}" stroke-width="{sw}">{body}</g><g stroke="{stroke if stroke != "none" else fill}">{tail}</g>'
    strokes = []
    for _ in range(170):
        sx, sy = rng.uniform(-70, 70), rng.uniform(-120, 6)
        ang = rng.uniform(-.6, .6) + (math.pi / 2 if rng.random() < .55 else 0)
        L = rng.uniform(6, 16)
        col = rng.choice(["#1a1640", "#221c4e", "#2c2563", "#362d74", "#1f1a48"])
        strokes.append(f'<path d="M{sx:.0f},{sy:.0f} l{L * math.cos(ang):.1f},{L * math.sin(ang):.1f}" stroke="{col}" stroke-width="{rng.uniform(3, 7):.1f}" opacity=".95"/>')
    for _ in range(26):   # rim light catching the fur on one side
        sx, sy = rng.uniform(-36, -14), rng.uniform(-110, -4)
        strokes.append(f'<path d="M{sx:.0f},{sy:.0f} l{rng.uniform(-3, 3):.1f},{rng.uniform(6, 12):.1f}" stroke="{accent}" stroke-width="{rng.uniform(2, 4):.1f}" opacity="{rng.uniform(.35, .7):.2f}"/>')
    return (f'<mask id="cm{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="2000" height="1000"><g transform="{tr}">{shape("#fff", "#fff", 2)}</g></mask>'
            f'<g transform="{tr}" opacity=".75" filter="url(#bigglow)">{shape(accent, accent, 8)}</g>'
            f'<g transform="{tr}" filter="url(#wob)">{shape("none", accent, 5)}</g>'
            f'<g mask="url(#cm{uid})"><g transform="{tr}"><rect x="-80" y="-130" width="160" height="145" fill="#1c1842"/>'
            f'<g fill="none" stroke-linecap="round" filter="url(#brush)">{"".join(strokes)}</g></g></g>')


# ------------------------------------------------------------------ assembly
def frame(W, H, seed, pal, vortices, body, drift=(1, -.15), left=.36, n=3200, avoid=(), n_big=9):
    rng = random.Random(seed)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs(seed)}'
            f'<rect width="{W}" height="{H}" fill="#0a0b22"/>'
            + brushwork(W, H, rng, pal, vortices, drift, n, left)
            + "".join(galaxy_core(cx, cy, R * .18, pal[4]) for cx, cy, _, R in vortices if R > 120)
            + confetti(W, H, rng, pal, left=left)
            + stars(W, H, rng, pal, n_big=n_big, avoid=avoid)
            + body
            + f'<rect width="{W}" height="{H}" fill="url(#vig)"/><rect width="{W}" height="{H}" filter="url(#grain)" style="mix-blend-mode:overlay"/></svg>')


def home():
    W, H, rng = 1600, 720, random.Random(11)
    pal = PAL["home"]
    vort = [(1290, 230, 1, 190), (960, 520, -1, 150), (1520, 560, 1, 120)]
    mx, my = 1240, 560   # the crescent moon the cat sits on
    moon = (f'<mask id="moonm"><circle cx="{mx}" cy="{my}" r="120" fill="#fff"/><circle cx="{mx + 52}" cy="{my - 44}" r="112" fill="#000"/></mask>'
            f'<circle cx="{mx}" cy="{my}" r="130" fill="{YEL}" opacity=".35" filter="url(#haze)"/>'
            f'<g mask="url(#moonm)"><circle cx="{mx}" cy="{my}" r="120" fill="#ffe28a"/>'
            + "".join(f'<path d="M{mx - 120 + rng.uniform(0, 160):.0f},{my - 120 + rng.uniform(0, 240):.0f} q20,{rng.uniform(-6, 6):.0f} 40,0" stroke="{rng.choice(["#ffd05a", "#fff2b8", "#f6b84d"])}" stroke-width="{rng.uniform(4, 10):.0f}" stroke-linecap="round" fill="none" opacity=".8"/>' for _ in range(70))
            + f'</g><circle cx="{mx - 80}" cy="{my + 40}" r="9" fill="#e8a83a" opacity=".6"/><circle cx="{mx - 60}" cy="{my + 80}" r="6" fill="#e8a83a" opacity=".6"/>')
    # cat sits on the top tip of the crescent and fishes for a star
    cat = painted_cat("h", "sit", mx - 46, my - 96, 1.35, "#ffd84a", flip=-1, seed=1)
    rod = (f'<path d="M{mx - 10},{my - 160} L{mx + 110},{my - 270}" stroke="#fff3dc" stroke-width="6" stroke-linecap="round"/>'
           f'<path d="M{mx + 110},{my - 270} C{mx + 125},{my - 190} {mx + 130},{my - 110} {mx + 128},{my - 60}" stroke="#fff3dc" stroke-width="2.2" fill="none" opacity=".85"/>'
           + chunky_star(mx + 128, my - 44, 17, rng, YEL, pts=5))
    b = [planet("h1", 1480, 180, 62, ["#e8875a", "#ffc48a", "#c25a5a"], rng, ring=(-16, ["#7fe3d4", "#ffe7a3", "#ff9cc4", "#7fe3d4"])),
         planet("h2", 1050, 140, 34, ["#3fa0c9", "#9fe8f0", "#2a6f9a"], rng),
         planet("h3", 1560, 470, 26, ["#ff6b6b", "#ffb08a", "#c0466e"], rng),
         meteor(880, 70, 200, 260, rng, ["#fffbe8", "#ffd84a", "#ff9e5e", "#ff7eb6", "#b18cff"]),
         moon, rod, cat]
    return W, H, frame(W, H, 11, pal, vort, "".join(b), avoid=[(mx, my, 160), (1480, 180, 130)])


def dissertation():
    W, H, rng = 1600, 560, random.Random(12)
    pal = PAL["dissertation"]
    vort = [(1520, 230, 1, 210), (1060, 300, -1, 120), (1250, 520, 1, 110)]
    sx, sy = 1540, 230
    rays = "".join(f'<path d="M{sx + 120 * math.cos(t):.0f},{sy + 120 * math.sin(t):.0f} L{sx + (175 + 30 * (k % 2)) * math.cos(t):.0f},{sy + (175 + 30 * (k % 2)) * math.sin(t):.0f}" '
                   f'stroke="{YEL}" stroke-width="{10 - 4 * (k % 2)}" stroke-linecap="round" opacity=".8"/>'
                   for k, t in enumerate([2 * math.pi * i / 16 for i in range(16)]))
    sun = (f'<circle cx="{sx}" cy="{sy}" r="260" fill="#ff9e5e" opacity=".35" filter="url(#haze)"/><g filter="url(#brush)">{rays}</g>'
           f'<circle cx="{sx}" cy="{sy}" r="122" fill="#ffd36e" filter="url(#bigglow)"/>'
           + "".join(f'<path d="M{sx - 110 + rng.uniform(0, 200):.0f},{sy - 100 + rng.uniform(0, 200):.0f} q15,{rng.uniform(-8, 8):.0f} 30,0" stroke="{rng.choice(["#fff2b8", "#ffb84d", "#ffe28a"])}" stroke-width="{rng.uniform(5, 11):.0f}" stroke-linecap="round" fill="none" opacity=".7" filter="url(#brush)"/>' for _ in range(50)))
    px, py, pr = 1110, 250, 74
    locked = (f'<clipPath id="lk"><circle cx="{px}" cy="{py}" r="{pr}"/></clipPath>'
              f'<circle cx="{px}" cy="{py}" r="{pr * 1.3:.0f}" fill="#ff9e5e" opacity=".25" filter="url(#haze)"/>'
              f'<g clip-path="url(#lk)"><rect x="{px - pr}" y="{py - pr}" width="{2 * pr}" height="{2 * pr}" fill="#1d2470"/>'
              f'<g filter="url(#brush)" fill="none" stroke-linecap="round">'
              + "".join(f'<path d="M{px + rng.uniform(-10, pr):.0f},{py + rng.uniform(-pr, pr):.0f} q12,{rng.uniform(-5, 5):.0f} 26,0" stroke="{rng.choice(["#ffb070", "#ffd88a", "#ff8a5a", "#fff0c0"])}" stroke-width="{rng.uniform(5, 11):.0f}" opacity=".9"/>' for _ in range(70))
              + "".join(f'<path d="M{px - pr + rng.uniform(0, pr * .9):.0f},{py + rng.uniform(-pr, pr):.0f} q12,{rng.uniform(-5, 5):.0f} 24,0" stroke="{rng.choice(["#2f3a9a", "#3a2f86", "#1a2a6b"])}" stroke-width="{rng.uniform(5, 10):.0f}" opacity=".9"/>' for _ in range(50))
              + "</g>" + "".join(f'<circle cx="{px - pr + rng.uniform(5, pr * .8):.0f}" cy="{py + rng.uniform(-pr * .8, pr * .8):.0f}" r="{rng.uniform(1, 2.4):.1f}" fill="#fff" opacity=".85"/>' for _ in range(14))
              + f'</g><path d="M{px + 8},{py - pr + 2} A{pr},{pr} 0 0 1 {px + 8},{py + pr - 2}" fill="none" stroke="#fff3dc" stroke-width="4" opacity=".8" filter="url(#wob)"/>')
    orbit = f'<ellipse cx="{sx}" cy="{sy}" rx="440" ry="120" transform="rotate(6 {sx} {sy})" fill="none" stroke="#fff3dc" stroke-width="2.4" stroke-dasharray="0.1 10" stroke-linecap="round" opacity=".5"/>'
    # cat with a telescope on a little asteroid
    ax, ay = 1170, 470
    rock = (f'<path d="M{ax - 120},{ay + 10} C{ax - 110},{ay - 30} {ax + 100},{ay - 36} {ax + 130},{ay + 4} C{ax + 120},{ay + 50} {ax - 100},{ay + 60} {ax - 120},{ay + 10} Z" fill="#4a3a7a" stroke="{INK}" stroke-width="3" filter="url(#wob)"/>'
            f'<ellipse cx="{ax - 40}" cy="{ay + 14}" rx="12" ry="5" fill="#33285c"/><ellipse cx="{ax + 60}" cy="{ay + 20}" rx="9" ry="4" fill="#33285c"/>')
    tx, ty = ax + 50, ay - 60
    ang = math.degrees(math.atan2(py - ty, px - tx))
    scope = (f'<path d="M{tx - 18},{ay - 18} L{tx},{ty} L{tx + 20},{ay - 16}" stroke="#fff3dc" stroke-width="4" stroke-linecap="round" fill="none"/>'
             f'<g transform="translate({tx},{ty}) rotate({ang:.1f})"><rect x="-34" y="-11" width="94" height="22" rx="8" fill="#ff9e5e" stroke="{INK}" stroke-width="3"/>'
             f'<rect x="50" y="-15" width="20" height="30" rx="6" fill="#fff3dc" stroke="{INK}" stroke-width="3"/><rect x="0" y="-12" width="10" height="24" fill="#7a3c8f"/></g>')
    cat = painted_cat("d", "sit", ax - 46, ay - 14, 1.05, "#ffb06a", flip=-1, seed=2)
    b = [sun, orbit, locked, rock, scope, cat]
    return W, H, frame(W, H, 12, pal, vort, "".join(b), avoid=[(sx, sy, 220), (px, py, 110), (ax, ay - 50, 120)])


def research():
    W, H, rng = 1600, 560, random.Random(13)
    pal = PAL["research"]
    vort = [(1290, 190, 1, 170), (1520, 430, -1, 120), (1020, 380, 1, 110)]
    bx, by = 1240, 450
    book = (f'<g transform="rotate(-4 {bx} {by})" filter="url(#wob)">'
            f'<path d="M{bx},{by + 26} C{bx - 80},{by - 4} {bx - 160},{by} {bx - 225},{by + 20} L{bx - 230},{by + 56} C{bx - 160},{by + 36} {bx - 80},{by + 38} {bx},{by + 66} '
            f'C{bx + 80},{by + 38} {bx + 160},{by + 32} {bx + 230},{by + 46} L{bx + 225},{by + 12} C{bx + 160},{by - 6} {bx + 80},{by - 6} {bx},{by + 26}Z" fill="#c04f9e" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M{bx},{by + 14} C{bx - 80},{by - 32} {bx - 150},{by - 32} {bx - 215},{by - 6} L{bx - 215},{by + 36} C{bx - 150},{by + 16} {bx - 80},{by + 18} {bx},{by + 56}Z" fill="#fff1e2" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M{bx},{by + 14} C{bx + 80},{by - 38} {bx + 150},{by - 40} {bx + 215},{by - 24} L{bx + 215},{by + 22} C{bx + 150},{by + 6} {bx + 80},{by + 10} {bx},{by + 56}Z" fill="#fff8ee" stroke="{INK}" stroke-width="3"/>'
            + "".join(f'<path d="M{bx - 190 + 8 * k},{by - 8 + 12 * k} q80,-16 160,6" fill="none" stroke="#c9a6d9" stroke-width="2.4"/><path d="M{bx + 24},{by - 10 + 12 * k} q80,-24 170,-12" fill="none" stroke="#c9a6d9" stroke-width="2.4"/>' for k in range(3))
            + f'<path d="M{bx},{by + 14} L{bx},{by + 56}" stroke="{INK}" stroke-width="3"/></g>')
    cat = painted_cat("r", "curl", bx + 100, by + 8, 1.15, "#ff9cc4", seed=3)
    letters = "".join(f'<text x="{x}" y="{y}" font-family="DejaVu Serif" font-style="italic" font-size="{sz}" fill="{c}" opacity=".9" transform="rotate({r} {x} {y})" filter="url(#glow)">{ch}</text>'
                      for ch, x, y, sz, r, c in [("a", 1150, 330, 34, -12, "#ffe6f2"), ("§", 1080, 250, 30, 8, "#ffb38a"), ("¶", 1210, 230, 30, -6, "#ffd84a"),
                                                 ("e", 1320, 330, 28, 14, "#c6b4ff"), ("&amp;", 1030, 160, 34, -10, "#ffe6f2")])
    swirl = (f'<path d="M{bx - 60},{by - 30} C{bx - 140},{by - 120} {bx - 40},{by - 200} {bx - 120},{by - 280}" fill="none" stroke="#ffe6f2" stroke-width="3" stroke-dasharray="0.1 11" stroke-linecap="round" opacity=".8"/>'
             f'<path d="M{bx + 10},{by - 20} C{bx + 60},{by - 120} {bx - 20},{by - 170} {bx + 40},{by - 250}" fill="none" stroke="#ffe6f2" stroke-width="3" stroke-dasharray="0.1 11" stroke-linecap="round" opacity=".7"/>')
    b = [planet("r1", 1500, 120, 46, ["#ff7eb6", "#ffd1e6", "#b04a8a"], rng, ring=(-12, ["#ffd84a", "#fff3dc", "#c6b4ff"])),
         planet("r2", 1010, 470, 22, ["#ffb38a", "#ffe0c8", "#e0845a"], rng),
         meteor(1420, 300, 210, 180, rng, ["#fffbe8", "#ffd1e6", "#ff7eb6", "#b18cff"]),
         swirl, letters, book, cat]
    return W, H, frame(W, H, 13, pal, vort, "".join(b), avoid=[(bx, by, 250), (1500, 120, 110)])


def latex():
    W, H, rng = 1600, 560, random.Random(14)
    pal = PAL["latex"]
    vort = [(1330, 250, -1, 180), (1060, 140, 1, 100), (1540, 470, 1, 110)]
    syms = [("∫", 1330, 380, 270, -8, "#b6f5c8"), ("Σ", 1060, 200, 100, -10, "#ffd84a"), ("∂", 1500, 200, 100, 12, "#8cc8ff"),
            ("π", 1530, 460, 84, -8, "#ffb3d9"), ("∞", 1410, 100, 66, -6, "#fff3dc"), ("λ", 1180, 110, 58, 10, "#ffb38a"), ("ħ", 1450, 330, 60, 6, "#c6b4ff")]
    out = []
    for ch, x, y, size, rot, col in syms:
        out.append(f'<text x="{x}" y="{y}" font-family="Latin Modern Math, DejaVu Serif" font-size="{size}" text-anchor="middle" fill="{col}" opacity=".3" transform="rotate({rot} {x} {y})" filter="url(#bigglow)">{ch}</text>'
                   f'<g filter="url(#wob)"><text x="{x}" y="{y}" font-family="Latin Modern Math, DejaVu Serif" font-size="{size}" text-anchor="middle" fill="{col}" stroke="{INK}" stroke-width="{max(2, size / 60):.1f}" paint-order="stroke" transform="rotate({rot} {x} {y})">{ch}</text></g>')
    cat = painted_cat("l", "sit", 1170, 530, 1.4, "#5ee6a8", seed=4)
    b = ["".join(out), cat, chunky_star(1225, 390, 13, rng, YEL)]
    return W, H, frame(W, H, 14, pal, vort, "".join(b), avoid=[(1330, 280, 150), (1170, 440, 90)])


def python():
    W, H, rng = 1600, 560, random.Random(15)
    pal = PAL["python"]
    vort = [(1300, 250, 1, 180), (1520, 120, -1, 100), (1020, 420, -1, 110)]
    cx, cy, r = 1290, 300, 92
    body = "M920,520 C1010,540 1060,430 1130,400 C1190,375 1220,420 1290,420 C1370,420 1420,390 1440,330 C1460,265 1410,225 1440,170 C1460,138 1500,128 1520,138"
    snake = (f'<path d="{body}" fill="none" stroke="#6cd4ff" stroke-width="44" stroke-linecap="round" opacity=".25" filter="url(#bigglow)"/>'
             f'<g filter="url(#wob)"><path d="{body}" fill="none" stroke="{INK}" stroke-width="32" stroke-linecap="round"/>'
             f'<path d="{body}" fill="none" stroke="#3fa0e0" stroke-width="26" stroke-linecap="round"/></g>'
             f'<path d="{body}" fill="none" stroke="#ffd84a" stroke-width="7" stroke-dasharray="0.1 22" stroke-linecap="round" filter="url(#glow)"/>'
             f'<path d="{body}" fill="none" stroke="#eaf8ff" stroke-width="3" stroke-dasharray="30 26" stroke-linecap="round" opacity=".5" transform="translate(-4,-6)"/>')
    hx, hy = 1532, 136
    head = (f'<g filter="url(#wob)"><ellipse cx="{hx}" cy="{hy}" rx="30" ry="22" fill="#3fa0e0" stroke="{INK}" stroke-width="3" transform="rotate(-12 {hx} {hy})"/></g>'
            f'<circle cx="{hx + 6}" cy="{hy - 8}" r="6" fill="{INK}"/><circle cx="{hx + 8}" cy="{hy - 10}" r="2.2" fill="#fff"/>'
            f'<ellipse cx="{hx + 14}" cy="{hy + 6}" rx="5" ry="3" fill="#ff9cc4" opacity=".8"/>'
            f'<path d="M{hx + 28},{hy + 2} l18,4 m-6,-1.5 l8,-6 m-8,6 l8,5" stroke="#ff7eb6" stroke-width="3" stroke-linecap="round" fill="none"/>')
    cat = painted_cat("p", "sit", cx - 10, cy - r + 10, .95, "#ffd84a", seed=5)
    b = [planet("p", cx, cy, r, ["#2a5fb8", "#6cd4ff", "#1a3a8a"], rng), cat, snake, head]
    return W, H, frame(W, H, 15, pal, vort, "".join(b), avoid=[(cx, cy, 140), (1520, 140, 60)])


def coding():
    W, H, rng = 1600, 560, random.Random(16)
    pal = PAL["coding"]
    vort = [(1300, 230, -1, 170), (1520, 470, 1, 110), (1040, 150, 1, 100)]
    lx, ly = 1300, 470
    lines = "".join(f'<rect x="{lx - 70 + (k % 3) * 12}" y="{ly - 112 + 13 * k}" width="{rng.randint(40, 110)}" height="6" rx="3" fill="{rng.choice(["#b5e853", "#ffd84a", "#6cd4ff", "#ff9cc4"])}" opacity=".9"/>' for k in range(6))
    laptop = (f'<rect x="{lx - 95}" y="{ly - 140}" width="190" height="122" rx="10" fill="#b5e853" opacity=".25" filter="url(#bigglow)"/>'
              f'<g filter="url(#wob)"><rect x="{lx - 95}" y="{ly - 140}" width="190" height="122" rx="10" fill="#1c2240" stroke="{INK}" stroke-width="3.5"/>'
              f'<rect x="{lx - 84}" y="{ly - 128}" width="168" height="98" rx="5" fill="#0d1a2a"/>{lines}'
              f'<path d="M{lx - 120},{ly - 16} L{lx + 120},{ly - 16} L{lx + 135},{ly + 4} L{lx - 135},{ly + 4} Z" fill="#c9c3e6" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/></g>')
    cat = painted_cat("c", "sit", lx - 175, ly + 4, 1.15, "#b5e853", flip=-1, seed=6)
    br = "".join(f'<g filter="url(#wob)"><text x="{x}" y="{y}" font-family="DejaVu Sans Mono" font-weight="bold" font-size="{sz}" text-anchor="middle" fill="{c}" stroke="{INK}" stroke-width="3" paint-order="stroke" transform="rotate({r} {x} {y})" filter="url(#glow)">{t}</text></g>'
                 for t, x, y, sz, r, c in [("{ }", 1490, 140, 84, 12, "#b5e853"), ("&lt;/&gt;", 1190, 150, 58, -10, "#6cd4ff"), ("( )", 1500, 400, 60, -6, "#ffd84a"), ("#", 1060, 280, 50, 8, "#ff9cc4")])
    b = [planet("c1", 1400, 270, 40, ["#4fb87a", "#c8f07a", "#1f6b6b"], rng, ring=(-18, ["#ffd84a", "#fff3dc"])), br, laptop, cat]
    return W, H, frame(W, H, 16, pal, vort, "".join(b), avoid=[(lx - 80, ly - 80, 170), (1490, 140, 70)])


def animation():
    W, H, rng = 1600, 560, random.Random(17)
    pal = PAL["animation"]
    vort = [(1330, 240, 1, 180), (1060, 420, -1, 110), (1540, 100, -1, 90)]
    curve = lambda t: (1010 + 620 * t, 640 - 600 * t + 70 * math.sin(2 * math.pi * 1.1 * t))
    pts = [curve(i / 2000) for i in range(2001)]
    cum = [0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.dist(pts[i], pts[i - 1]))
    frames, k, target = [], 0, 30.0
    for i in range(1, len(pts)):
        if cum[i] >= target:
            x, y = pts[i]
            ang = math.degrees(math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]))
            ph, mr = (k % 12) / 12, 18
            off = 2 * mr * (1 - abs(2 * ph - 1)) if ph else 2 * mr
            holes = "".join(f'<rect x="{-37 + 13 * j}" y="-35" width="7" height="6" rx="1.5" fill="#f4e8ff"/><rect x="{-37 + 13 * j}" y="29" width="7" height="6" rx="1.5" fill="#f4e8ff"/>' for j in range(6))
            frames.append(f'<clipPath id="mf{k}"><circle r="{mr}"/></clipPath><g transform="translate({x:.0f},{y:.0f}) rotate({ang + 90:.0f})">'
                          f'<rect x="-41" y="-40" width="82" height="80" fill="#2a1f55" stroke="{INK}" stroke-width="2.5"/>{holes}'
                          f'<rect x="-32" y="-24" width="64" height="48" rx="3" fill="#140f30"/><g clip-path="url(#mf{k})"><circle r="{mr}" fill="{YEL}"/>'
                          f'<circle cx="{off if ph < .5 else -off:.1f}" r="{mr}" fill="#2e2660"/></g></g>')
            k += 1
            target += 86
    strip = f'<g filter="url(#wob)">{"".join(frames)}</g>'
    gy = 300
    ball = (f'<path d="M1000,{gy} Q1040,{gy - 200} 1080,{gy} Q1110,{gy - 120} 1140,{gy} Q1160,{gy - 60} 1180,{gy}" fill="none" stroke="#f4e8ff" stroke-width="3" stroke-dasharray="0.1 10" stroke-linecap="round" opacity=".75"/>'
            f'<circle cx="1180" cy="{gy - 16}" r="16" fill="#ff7eb6" stroke="{INK}" stroke-width="3" filter="url(#wob)"/><circle cx="1174" cy="{gy - 22}" r="4.5" fill="#fff" opacity=".85"/>')
    cat = painted_cat("a", "sit", 1105, 525, 1.3, "#ff7eb6", seed=7)
    b = [ball, strip, planet("a1", 1500, 430, 34, ["#9a5ce0", "#e6dcff", "#5a2fa0"], rng), cat]
    return W, H, frame(W, H, 17, pal, vort, "".join(b), avoid=[(1240, 440, 90)])


def medical():
    W, H, rng = 1600, 560, random.Random(18)
    pal = PAL["medical"]
    vort = [(1320, 250, -1, 180), (1040, 170, 1, 100), (1540, 470, 1, 100)]
    pts = [(900, 505)]
    for beat in (1020, 1250, 1480):
        pts += [(beat - 40, 505), (beat - 28, 493), (beat - 16, 505), (beat - 6, 511), (beat, 445), (beat + 8, 527), (beat + 16, 505), (beat + 40, 505), (beat + 56, 491), (beat + 72, 505)]
    pts.append((1600, 505))
    ecg = f'<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + f'" fill="none" stroke="#ff9cc4" stroke-width="4" stroke-linejoin="round" filter="url(#glow)"/>'
    ax0, ay0, ax1, ay1 = 1010, 430, 1110, 50
    L = math.dist((ax0, ay0), (ax1, ay1))
    ux, uy = (ax1 - ax0) / L, (ay1 - ay0) / L
    s1, s2, rungs = [], [], []
    for i in range(241):
        t = i / 240
        c0, c1 = ax0 + ux * L * t, ay0 + uy * L * t
        w = 40 * math.sin(2 * math.pi * 2.4 * t)
        s1.append((c0 - uy * w, c1 + ux * w)); s2.append((c0 + uy * w, c1 - ux * w))
        if i % 10 == 5:
            rungs.append(f'<path d="M{s1[-1][0]:.0f},{s1[-1][1]:.0f} L{s2[-1][0]:.0f},{s2[-1][1]:.0f}" stroke="{rng.choice([YEL, "#6cd4ff", "#5ee6a8", "#ff9cc4"])}" stroke-width="6" stroke-linecap="round"/>')
    st = lambda P, c: f'<path d="M' + " L".join(f"{x:.0f},{y:.0f}" for x, y in P) + f'" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>'
    dna = f'<g filter="url(#wob)">{"".join(rungs)}{st(s1, CREAM)}{st(s2, "#ffb3c6")}</g>'
    heart = lambda x, y, sc, col: f'<path d="M0,7 C-14,-6 -7,-18 0,-9 C7,-18 14,-6 0,7Z" transform="translate({x},{y}) scale({sc})" fill="{col}" stroke="{INK}" stroke-width="{2 / sc:.2f}" filter="url(#glow)"/>'
    steth = (f'<path d="M-18,-58 C-22,-36 -4,-30 2,-44 M18,-58 C22,-36 4,-30 2,-44 M2,-44 L2,-26" fill="none" stroke="#6cd4ff" stroke-width="4" stroke-linecap="round"/>'
             f'<circle cx="2" cy="-22" r="7" fill="#c9c3e6" stroke="{INK}" stroke-width="2.5"/>')
    cat = painted_cat("m", "curl", 1330, 495, 1.25, "#ff9cc4", seed=8)
    b = [ecg, dna, planet("m1", 1500, 150, 44, ["#ff6b6b", "#ffb08a", "#b03a5a"], rng, ring=(-14, ["#fff0e6", "#ff9cc4"])),
         heart(1180, 200, 2.4, "#ff6b6b"), heart(1440, 330, 1.8, "#ff9cc4"), heart(1560, 300, 1.4, "#ffb08a"), heart(1230, 100, 1.4, "#ff9cc4"), cat]
    return W, H, frame(W, H, 18, pal, vort, "".join(b), avoid=[(1330, 400, 110), (1500, 150, 100)])


SCENES = {"home": home, "dissertation": dissertation, "research": research, "latex": latex, "python": python,
          "coding": coding, "animation": animation, "medical": medical}


async def render(names):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for n in names:
            W, H, svg = SCENES[n]()
            page = await (await b.new_context(viewport={"width": W, "height": H})).new_page()
            await page.set_content(f'<html><body style="margin:0;background:#0a0b22">{svg}</body></html>')
            await page.wait_for_timeout(400)
            tmp = Path(f"/tmp/paint_{n}.png")
            await page.screenshot(path=str(tmp), clip={"x": 0, "y": 0, "width": W, "height": H})
            Image.open(tmp).convert("RGB").save(ART / f"{n}.jpg", quality=88, optimize=True, progressive=True)
            print(n, (ART / f"{n}.jpg").stat().st_size // 1024, "KB")
        await b.close()


if __name__ == "__main__":
    asyncio.run(render(sys.argv[1:] or list(SCENES)))
