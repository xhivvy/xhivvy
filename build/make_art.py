"""Procedural space artwork for the site: one nebula banner per colour-coded section,
plus a transparent starfield tile for the page background. Run: python3 make_art.py"""
import os, io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.patches import Ellipse, Circle
from scipy.ndimage import gaussian_filter
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "assets", "art")
os.makedirs(OUT, exist_ok=True)
BG = np.array([7, 11, 26]) / 255

SECTIONS = {
    "home":      ("#f5c56b", "#8b6cff"),
    "latex":     ("#5ee6a8", "#2bb3c0"),
    "python":    ("#6cb8ff", "#5560ff"),
    "labs":      ("#ff9e5e", "#ff5e6c"),
    "animation": ("#b18cff", "#ff6ad5"),
    "notes":     ("#ff7eb6", "#9d6bff"),
    "research":  ("#ff7eb6", "#9d6bff"),
    "dissertation": ("#ff9e5e", "#ffcf6b"),
    "coding":    ("#b5e853", "#38d9a9"),
    "medical":   ("#ff6b6b", "#ff9eb8"),
}


def rgb(hexcol):
    hexcol = hexcol.lstrip("#")
    return np.array([int(hexcol[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def noise(h, w, beta, seed):
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((h, w)))
    ky = np.fft.fftfreq(h)[:, None]
    kx = np.fft.fftfreq(w)[None, :]
    k = np.sqrt(kx**2 + ky**2)
    k[0, 0] = 1
    n = np.real(np.fft.ifft2(f / k**beta))
    return (n - n.min()) / (n.max() - n.min())


def stars(h, w, seed, density=0.0016, tint=None):
    rng = np.random.default_rng(seed)
    n = int(h * w * density)
    ys, xs = rng.integers(0, h, n), rng.integers(0, w, n)
    b = rng.pareto(2.2, n) * 0.25 + 0.05
    layer = np.zeros((h, w))
    np.add.at(layer, (ys, xs), np.clip(b, 0, 4))
    fine = gaussian_filter(layer, 0.6) * 2.2
    glow = gaussian_filter(np.where(layer > 1.2, layer, 0), 2.5) * 6
    s = np.clip(fine + glow, 0, 1.4)
    out = np.stack([s, s, s], -1)
    if tint is not None:
        out = out * (0.8 + 0.2 * tint)
    return out


def nebula(h, w, cA, cB, seed, centre=(0.7, 0.45), spread=(0.45, 0.6), strength=1.0):
    yy, xx = np.mgrid[0:h, 0:w]
    env = np.exp(-(((xx / w - centre[0]) / spread[0])**2 + ((yy / h - centre[1]) / spread[1])**2))
    n1, n2, n3 = noise(h, w, 1.35, seed), noise(h, w, 1.1, seed + 1), noise(h, w, 1.6, seed + 2)
    I1 = np.clip((n1 - 0.38) * 2.4, 0, 1)**1.6 * env * strength
    I2 = np.clip((n2 - 0.45) * 2.6, 0, 1)**1.8 * env * strength
    dust = 1 - 0.55 * np.clip((n3 - 0.55) * 3, 0, 1) * env
    img = BG + I1[..., None] * rgb(cA) * 0.75 + I2[..., None] * rgb(cB) * 0.6
    img = img * dust[..., None]
    img += gaussian_filter(I1, 18)[..., None] * rgb(cA) * 0.35       # soft halo
    return img


def vignette(img, amount=0.55):
    h, w, _ = img.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2))**2 + ((yy - h / 2) / (h / 2))**2)
    return img * (1 - amount * np.clip(r - 0.45, 0, 1)**1.5)[..., None]


def canvas(img):
    h, w, _ = img.shape
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(np.clip(img, 0, 1), extent=[0, w, h, 0], interpolation="bilinear")
    ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
    return fig, ax


def save(fig, name, quality=84):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100)
    plt.close(fig)
    buf.seek(0)
    Image.open(buf).convert("RGB").save(os.path.join(OUT, name), "JPEG", quality=quality, optimize=True, progressive=True)


def glow_line(ax, x, y, col, lw=1.4, alpha=0.9):
    for k, a in ((9, 0.05), (5, 0.10), (2.5, 0.25)):
        ax.plot(x, y, color=col, lw=lw * k, alpha=a * alpha, solid_capstyle="round")
    ax.plot(x, y, color=col, lw=lw, alpha=alpha)


def glow_dot(ax, x, y, col, r=4):
    for k, a in ((5, 0.06), (3, 0.12), (1.8, 0.3)):
        ax.add_patch(Circle((x, y), r * k, color=col, alpha=a, lw=0))
    ax.add_patch(Circle((x, y), r, color="white", alpha=0.95, lw=0))


W, H = 1600, 560

# ---------------------------------------------------------------- home: ringed planet
def art_home():
    cA, cB = SECTIONS["home"]
    h, w = 720, 1600
    img = nebula(h, w, cB, cA, 11, centre=(0.62, 0.5), spread=(0.55, 0.7), strength=1.1)
    img += stars(h, w, 3)
    img = vignette(img, 0.35)
    # planet shading
    px, py, R = 1160, 360, 190
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = (xx - px) / R, (yy - py) / R
    inside = dx**2 + dy**2 < 1
    dz = np.sqrt(np.clip(1 - dx**2 - dy**2, 0, 1))
    L = np.array([-0.75, -0.35, 0.55]); L /= np.linalg.norm(L)
    shade = np.clip(dx * L[0] + dy * L[1] + dz * L[2], 0, 1)
    bands = 0.85 + 0.15 * np.sin(dy * 14 + 0.8 * np.sin(dx * 3)) + 0.06 * noise(h, w, 1.2, 4)
    base = np.array([0.95, 0.72, 0.45]) * bands[..., None]
    planet = base * (0.04 + 0.96 * shade[..., None]**0.9)
    rim = np.clip(1 - (dx**2 + dy**2), 0, 1)
    atmos = np.exp(-((np.sqrt(dx**2 + dy**2) - 1) / 0.05)**2) * (0.4 + 0.6 * np.clip(-(dx * L[0] + dy * L[1]), 0, 1))
    img[inside] = planet[inside]
    img += atmos[..., None] * rgb(cA) * 0.6
    fig, ax = canvas(img)
    # ring: back half was hidden by the planet already; draw full ring then re-draw planet's front ring part
    for rr, a in ((1.55, 0.35), (1.75, 0.25), (1.95, 0.18), (2.15, 0.10)):
        ax.add_patch(Ellipse((px, py), 2 * R * rr, 2 * R * rr * 0.26, angle=-14, fill=False,
                             ec=cA, lw=6, alpha=a))
    # re-draw the part of the planet in front of the back of the ring
    mask_top = inside & ((yy - py) < -np.tan(np.radians(14)) * (xx - px) - 4)
    over = np.zeros((h, w, 4))
    over[mask_top, :3] = np.clip(img[mask_top], 0, 1)
    over[mask_top, 3] = 1
    ax.imshow(over, extent=[0, w, h, 0], interpolation="bilinear")
    # small moon
    glow_dot(ax, 760, 200, "#cfd6ff", r=3)
    save(fig, "home.jpg")


# ---------------------------------------------------------------- LaTeX: constellation of symbols
def art_latex():
    cA, cB = SECTIONS["latex"]
    img = vignette(nebula(H, W, cA, cB, 21, centre=(0.68, 0.5)) + stars(H, W, 5), 0.45)
    fig, ax = canvas(img)
    rng = np.random.default_rng(7)
    glyphs = [r"$\int$", r"$\sum$", r"$\partial$", r"$\nabla$", r"$\psi$", r"$\hbar$", r"$\lambda$",
              r"$\Omega$", r"$\infty$", r"$\Gamma^\lambda_{\mu\nu}$", r"$\oint$", r"$\delta$", r"$\langle\psi|$", r"$\sigma$"]
    pts = []
    for i, g in enumerate(glyphs):
        x, y = rng.uniform(620, 1540), rng.uniform(60, 500)
        size = rng.uniform(26, 60)
        t = ax.text(x, y, g, color=cA, fontsize=size, alpha=rng.uniform(0.35, 0.8), ha="center", va="center")
        t.set_path_effects([patheffects.withStroke(linewidth=8, foreground=cA, alpha=0.12)])
        pts.append((x, y))
    pts = np.array(pts)
    order = np.argsort(pts[:, 0])
    for a, b in zip(order[:-1], order[1:]):
        if np.hypot(*(pts[a] - pts[b])) < 330:
            ax.plot(*zip(pts[a], pts[b]), color=cA, lw=0.8, alpha=0.25)
    save(fig, "latex.jpg")


# ---------------------------------------------------------------- Python: orbits
def art_python():
    cA, cB = SECTIONS["python"]
    img = vignette(nebula(H, W, cA, cB, 31, centre=(0.72, 0.5)) + stars(H, W, 6), 0.45)
    fig, ax = canvas(img)
    cx, cy = 1130, 280
    glow_dot(ax, cx, cy, "#ffe9b0", r=6)
    th = np.linspace(0, 2 * np.pi, 400)
    for k, (a, e, ang, col) in enumerate([(120, 0.2, 10, cA), (200, 0.35, -20, cB), (300, 0.5, 25, cA), (400, 0.62, -8, "#9fd3ff")]):
        b = a * np.sqrt(1 - e**2)
        x = a * np.cos(th) - a * e
        y = b * np.sin(th)
        c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        X, Y = cx + c * x - s * y, cy + s * x + c * y
        glow_line(ax, X, Y, col, lw=1.1, alpha=0.7)
        j = (80 + 90 * k) % 400
        glow_dot(ax, X[j], Y[j], col, r=3.5)
    # an Euler spiral, faint, like a phase portrait gone wrong
    t = np.linspace(0, 6 * np.pi, 800)
    r = 30 * np.exp(0.06 * t)
    ax.plot(700 + r * np.cos(t), 290 + r * np.sin(t) * 0.6, color=cB, lw=0.8, alpha=0.3)
    save(fig, "python.jpg")


# ---------------------------------------------------------------- Labs: emission spectrum
def wl_rgb(wl):
    if wl < 440:   c = ((440 - wl) / 60, 0, 1)
    elif wl < 490: c = (0, (wl - 440) / 50, 1)
    elif wl < 510: c = (0, 1, (510 - wl) / 20)
    elif wl < 580: c = ((wl - 510) / 70, 1, 0)
    elif wl < 645: c = (1, (645 - wl) / 65, 0)
    else:          c = (1, 0, 0)
    return np.clip(c, 0, 1)


def art_labs():
    cA, cB = SECTIONS["labs"]
    img = nebula(H, W, cA, cB, 41, centre=(0.7, 0.5)) + stars(H, W, 8)
    # faint continuum band
    yy, xx = np.mgrid[0:H, 0:W]
    band = np.exp(-((yy - 300) / 40)**2) * np.clip((xx - 560) / 980, 0, 1) * np.clip((1540 - xx) / 60, 0, 1)
    cont = np.array([wl_rgb(380 + 370 * np.clip((x - 560) / 980, 0, 1)) for x in range(W)])
    img += band[..., None] * cont[None, :, :] * 0.12
    img = vignette(img, 0.4)
    fig, ax = canvas(img)
    for wl, strength in [(404.7, 0.7), (435.8, 1.0), (491.6, 0.4), (546.1, 1.0), (577.0, 0.8), (579.1, 0.8), (589.0, 0.6), (623.4, 0.4), (656.3, 0.7)]:
        x = 560 + (wl - 380) / 370 * 980
        col = wl_rgb(wl)
        for lw, a in ((26, 0.05), (12, 0.12), (5, 0.35), (2, 0.95)):
            ax.plot([x, x], [300 - 120 * strength, 300 + 120 * strength], color=col, lw=lw, alpha=a * strength, solid_capstyle="round")
    for r, a in ((70, 0.25), (120, 0.15), (175, 0.08)):
        ax.add_patch(Circle((1380, 120), r, fill=False, ec=cA, lw=1, alpha=a))
    save(fig, "labs.jpg")


# ---------------------------------------------------------------- Animation: interference
def art_animation():
    cA, cB = SECTIONS["animation"]
    img = nebula(H, W, cB, cA, 51, centre=(0.7, 0.5), strength=0.8) + stars(H, W, 9)
    yy, xx = np.mgrid[0:H, 0:W]
    k = 2 * np.pi / 34
    s1, s2 = (760, 220), (760, 340)
    r1 = np.hypot(xx - s1[0], yy - s1[1]); r2 = np.hypot(xx - s2[0], yy - s2[1])
    field = np.cos(k * r1) / np.sqrt(r1 + 20) + np.cos(k * r2) / np.sqrt(r2 + 20)
    I = field**2
    I = I / I.max()
    fade = np.clip((xx - 760) / 120, 0, 1) * np.exp(-((xx - 1150) / 520)**2)
    img += (I * fade)[..., None] * rgb(cA) * 1.1
    img += gaussian_filter(I * fade, 4)[..., None] * rgb(cB) * 0.5
    img = vignette(img, 0.45)
    fig, ax = canvas(img)
    ax.plot([760, 760], [0, 205], color="#d8ccff", lw=3, alpha=0.6)
    ax.plot([760, 760], [235, 325], color="#d8ccff", lw=3, alpha=0.6)
    ax.plot([760, 760], [355, H], color="#d8ccff", lw=3, alpha=0.6)
    save(fig, "animation.jpg")


# ---------------------------------------------------------------- Notes: spiral galaxy
def art_notes():
    cA, cB = SECTIONS["notes"]
    img = nebula(H, W, cB, cA, 61, centre=(0.25, 0.5), strength=0.7) + stars(H, W, 10)
    rng = np.random.default_rng(3)
    n = 60000
    arm = rng.integers(0, 2, n)
    t = rng.uniform(0.2, 3.4, n)
    r = 42 * np.exp(0.5 * t)
    ang = t * 1.9 + arm * np.pi + rng.normal(0, 0.22, n)
    rad = r * (1 + rng.normal(0, 0.08, n))
    x, y = rad * np.cos(ang), rad * np.sin(ang) * 0.45
    c, s = np.cos(0.35), np.sin(0.35)
    X, Y = (1150 + c * x - s * y).astype(int), (280 + s * x + c * y).astype(int)
    ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
    layer = np.zeros((H, W))
    np.add.at(layer, (Y[ok], X[ok]), 1.0)
    gal = gaussian_filter(layer, 1.2) * 0.9 + gaussian_filter(layer, 5) * 1.6
    gal = np.clip(gal / np.percentile(gal[gal > 0], 99.5), 0, 1.2)
    yy, xx = np.mgrid[0:H, 0:W]
    bulge = np.exp(-(((xx - 1150) / 70)**2 + ((yy - 280) / 40)**2))
    img += gal[..., None] * (0.6 * rgb(cA) + 0.4 * rgb(cB)) + bulge[..., None] * np.array([1.0, 0.92, 0.85]) * 0.9
    img = vignette(img, 0.45)
    fig, ax = canvas(img)
    save(fig, "notes.jpg")



# ---------------------------------------------------------------- Dissertation: tidally locked hot Jupiter
def art_dissertation():
    cA, cB = SECTIONS["dissertation"]
    img = nebula(H, W, cA, "#8b6cff", 71, centre=(0.75, 0.4), strength=0.7) + stars(H, W, 12)
    yy, xx = np.mgrid[0:H, 0:W]
    # big star partly off the left of the frame... placed right of the text area
    sx, sy, sR = 760, 250, 120
    r = np.hypot(xx - sx, yy - sy)
    img += (np.exp(-(r / (sR * 1.6))**2) * 0.9)[..., None] * rgb("#ffd59a")
    disk = r < sR
    limb = np.sqrt(np.clip(1 - (r / sR)**2, 0, 1))
    img[disk] = (np.array([1.0, 0.86, 0.6]) * (0.55 + 0.45 * limb[..., None]))[disk]
    # planet: day side faces the star, hot spot slightly east of the substellar point
    px, py, pR = 1240, 300, 70
    dx, dy = (xx - px) / pR, (yy - py) / pR
    inside = dx**2 + dy**2 < 1
    dz = np.sqrt(np.clip(1 - dx**2 - dy**2, 0, 1))
    toward = np.array([sx - px, sy - py, 0.0]); toward /= np.linalg.norm(toward)
    mu = np.clip(dx * toward[0] + dy * toward[1] + dz * 0.25, 0, 1)
    hot = np.exp(-(((dx - toward[0] * 0.55 - 0.18)**2 + (dy - toward[1] * 0.55 - 0.12)**2) / 0.12))
    day = np.array([0.95, 0.45, 0.2]) * mu[..., None] + np.array([1.0, 0.85, 0.5]) * (0.7 * hot)[..., None]
    night = np.array([0.08, 0.05, 0.12])
    planet = np.where(mu[..., None] > 0.02, day, night)
    img[inside] = planet[inside]
    img += (np.exp(-((np.hypot(dx, dy) - 1) / 0.06)**2) * 0.5)[..., None] * rgb(cA)
    img = vignette(img, 0.4)
    fig, ax = canvas(img)
    # a phase curve with a transit dip and a secondary eclipse, drawn along the bottom
    ph = np.linspace(0, 1, 800)
    f = 0.5 * (1 + np.cos(2 * np.pi * (ph - 0.5) - 0.35))          # phase curve, peaks near eclipse
    f = np.where(np.abs(ph - 0.5) < 0.03, 0.0, f)                   # secondary eclipse: planet hidden
    f = np.where((ph < 0.025) | (ph > 0.975), -1.6, f)              # transits at phase 0 and 1
    X = 620 + ph * 920
    Y = 505 - f * 32
    glow_line(ax, X, Y, cA, lw=1.4, alpha=0.8)
    # orbit arc
    th = np.linspace(-0.6, 0.6, 200)
    ax.plot(sx + 480 * np.cos(th), sy + 140 * np.sin(th), color=cB, lw=0.8, alpha=0.35, ls=(0, (4, 6)))
    save(fig, "dissertation.jpg")


# ---------------------------------------------------------------- Coding: a lattice of nodes and code glyphs
def art_coding():
    cA, cB = SECTIONS["coding"]
    img = vignette(nebula(H, W, cA, cB, 81, centre=(0.72, 0.5), strength=0.75) + stars(H, W, 13), 0.45)
    fig, ax = canvas(img)
    rng = np.random.default_rng(5)
    pts = np.column_stack([rng.uniform(640, 1560, 46), rng.uniform(40, 520, 46)])
    for i in range(len(pts)):
        d = np.hypot(*(pts - pts[i]).T)
        for j in np.argsort(d)[1:3]:
            ax.plot(*zip(pts[i], pts[j]), color=cA, lw=0.8, alpha=0.3)
    for x, y in pts:
        glow_dot(ax, x, y, cA if rng.random() < 0.6 else cB, r=2.2)
    for g in ["def", "{ }", ">>>", "np.", "λ", "for", "( )", "[:]", "import", "∂", "→", "#"]:
        t = ax.text(rng.uniform(660, 1540), rng.uniform(70, 500), g, color=cA, fontsize=rng.uniform(16, 34),
                    family="monospace", alpha=rng.uniform(0.35, 0.75), ha="center", va="center")
        t.set_path_effects([patheffects.withStroke(linewidth=6, foreground=cA, alpha=0.12)])
    save(fig, "coding.jpg")


# ---------------------------------------------------------------- Medical: CT ring and phantom
def art_medical():
    from skimage.data import shepp_logan_phantom
    from skimage.transform import resize
    cA, cB = SECTIONS["medical"]
    img = nebula(H, W, cA, cB, 91, centre=(0.75, 0.5), strength=0.6) + stars(H, W, 14)
    ph = resize(shepp_logan_phantom(), (300, 300), anti_aliasing=True)
    cx, cy = 1160, 280
    y0, x0 = cy - 150, cx - 150
    img[y0:y0 + 300, x0:x0 + 300] += ph[..., None] * rgb(cB) * 0.9
    img = vignette(img, 0.4)
    fig, ax = canvas(img)
    for r, a, lw in ((205, 0.6, 2), (225, 0.25, 10), (250, 0.15, 1)):
        ax.add_patch(Circle((cx, cy), r, fill=False, ec=cA, lw=lw, alpha=a))
    th = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    for t in th:
        ax.plot([cx + 212 * np.cos(t), cx + 238 * np.cos(t)], [cy + 212 * np.sin(t), cy + 238 * np.sin(t)],
                color=cA, lw=2, alpha=0.45)
    src = (cx - 230, cy - 20)
    for ang in np.linspace(-0.45, 0.45, 13):
        ax.plot([src[0], src[0] + 470 * np.cos(ang)], [src[1], src[1] + 470 * np.sin(ang)], color=cA, lw=0.7, alpha=0.22)
    glow_dot(ax, *src, "#ffd0d0", r=4)
    save(fig, "medical.jpg")

# ---------------------------------------------------------------- background starfield tile
def star_tile():
    h = w = 900
    s = stars(h, w, 99, density=0.0009)[..., 0]
    a = np.clip(s * 0.9, 0, 1)
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 0] = 220; rgba[..., 1] = 228; rgba[..., 2] = 255
    rgba[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(rgba).save(os.path.join(OUT, "stars.png"), optimize=True)


if __name__ == "__main__":
    import sys
    todo = [art_home, art_latex, art_python, art_animation, art_notes, art_dissertation, art_coding, art_medical, star_tile]
    if len(sys.argv) > 1:
        todo = [globals()["art_" + a] for a in sys.argv[1:]]
    for f in todo:
        f()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
