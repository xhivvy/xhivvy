"""Dissertation toolkit: runnable examples (NumPy/SciPy/matplotlib only).
Each string is shown on the site and executed by make_extra.py to make its figure."""

LIGHTCURVE_MODEL = r'''
import numpy as np
import matplotlib.pyplot as plt

# ---------- illustrative hot-Jupiter parameters (roughly WASP-18b-like, not fitted) ----------
k = 0.097            # Rp/R*
a_R = 3.5            # a/R*
inc = np.radians(84) # inclination
u1, u2 = 0.35, 0.25  # quadratic limb darkening (TESS band, rough)
F_day, F_night = 380e-6, 40e-6    # planet flux relative to the star (day side, night side)
offset = np.radians(10)           # hot spot shifted east -> peak BEFORE the eclipse
A_ellip, A_beam = 180e-6, 20e-6   # ellipsoidal variation and Doppler beaming

phi = np.linspace(-0.05, 1.05, 6000)          # orbital phase, 0 = transit
x = 2 * np.pi * phi

def overlap_area(z, k):
    """Area where a disc of radius k (planet) overlaps a unit disc (star), centres z apart."""
    z = np.asarray(z, float)
    A = np.zeros_like(z)
    full = z <= 1 - k
    A[full] = np.pi * k**2
    part = (z > 1 - k) & (z < 1 + k)
    zp = z[part]
    A[part] = (k**2 * np.arccos((zp**2 + k**2 - 1) / (2 * zp * k))
               + np.arccos((zp**2 + 1 - k**2) / (2 * zp))
               - 0.5 * np.sqrt((-zp + k + 1) * (zp + k - 1) * (zp - k + 1) * (zp + k + 1)))
    return A

def limb_darkening(r):
    mu = np.sqrt(np.clip(1 - r**2, 0, 1))
    return 1 - u1 * (1 - mu) - u2 * (1 - mu)**2

# sky-projected separation (in stellar radii) and which body is in front
z = a_R * np.sqrt(np.sin(x)**2 + (np.cos(inc) * np.cos(x))**2)
in_front = np.cos(x) > 0

# transit: blocked starlight (small-planet approximation)
I_mean = 1 - u1 / 3 - u2 / 6
blocked = overlap_area(z, k) / np.pi * limb_darkening(np.minimum(z, 1)) / I_mean
transit = np.where(in_front, blocked, 0)

# planet's own light: day side brightest near phase 0.5, minus what the star hides at eclipse
planet = F_night + (F_day - F_night) * (1 - np.cos(x + offset)) / 2
visible = 1 - np.where(~in_front, overlap_area(z, k) / (np.pi * k**2), 0)
planet_seen = planet * visible

ellip = -A_ellip * np.cos(2 * x)    # tidally stretched star: two maxima per orbit
beam = A_beam * np.sin(x)           # brighter when the star moves towards us

total = 1 - transit + planet_seen + ellip + beam

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True, gridspec_kw={'height_ratios': [1, 1.4]})
ax1.plot(phi, total, lw=1.5)
ax1.set_ylabel('relative flux')
ax1.set_title('A hot Jupiter over one orbit (illustrative values)')
ppm = 1e6
ax2.plot(phi, (total - 1) * ppm, color='white', lw=2, label='total')
ax2.plot(phi, planet_seen * ppm, label='planet (phase curve + eclipse)')
ax2.plot(phi, ellip * ppm, label='ellipsoidal (star)')
ax2.plot(phi, beam * ppm, label='Doppler beaming (star)')
ax2.set_ylim(-260, 520)
ax2.axvline(0.5, color='grey', ls=':', lw=1)
ax2.text(0.505, -240, 'secondary eclipse', fontsize=9, color='grey')
ax2.set_xlabel('orbital phase')
ax2.set_ylabel('flux - 1  (ppm)')
ax2.legend(fontsize=8, ncol=2, loc='upper left')
for a in (ax1, ax2):
    a.grid(True, linestyle='--')
fig.tight_layout()
fig.savefig('lightcurve_components.png', dpi=110)
'''

BLS = r'''
import numpy as np
import matplotlib.pyplot as plt

# ---------- a fake TESS sector: 27 days, 2-minute cadence, two transits per ~3 days ----------
rng = np.random.default_rng(4)
t = np.arange(0, 27, 2 / 1440)
t = t[(t < 13.0) | (t > 14.2)]                   # mid-sector data gap, like the real thing
P_true, t0_true, dur, depth = 3.141, 1.20, 0.11, 0.004
phase_true = ((t - t0_true) / P_true + 0.5) % 1 - 0.5
flux = 1 - depth * (np.abs(phase_true * P_true) < dur / 2) + rng.normal(0, 0.0015, t.size)

def bls(t, y, periods, durations, nbins=300):
    """Box Least Squares from scratch: fold, bin, slide a box, keep the best 'signal residue'."""
    y = y - np.mean(y)
    power = np.zeros(len(periods))
    best = []
    for i, P in enumerate(periods):
        ph = (t % P) / P
        idx = (ph * nbins).astype(int)
        s = np.bincount(idx, weights=y, minlength=nbins)       # sum of flux per phase bin
        n = np.bincount(idx, minlength=nbins).astype(float)    # points per bin
        s2, n2 = np.concatenate([s, s]), np.concatenate([n, n])  # wrap around phase 1 -> 0
        cs, cn = np.concatenate([[0], np.cumsum(s2)]), np.concatenate([[0], np.cumsum(n2)])
        best_here = (0, 0, 0)
        for d in durations:
            w = max(1, int(round(d / P * nbins)))
            S = cs[w:w + nbins] - cs[:nbins]                    # flux sum inside each box position
            N = cn[w:w + nbins] - cn[:nbins]
            ok = N > 0
            r = np.zeros(nbins)
            r[ok] = S[ok]**2 / (N[ok] * (len(y) - N[ok]))       # signal residue (Kovacs et al. 2002)
            j = np.argmax(r)
            if r[j] > best_here[0]:
                best_here = (r[j], j / nbins * P, d)
        power[i] = best_here[0]
        best.append(best_here)
    k = np.argmax(power)
    return power, periods[k], best[k][1], best[k][2]

periods = np.linspace(0.8, 10, 4000)
power, P, start, d = bls(t, flux, periods, durations=[0.06, 0.09, 0.12, 0.16])
t_mid = start + d / 2

fig = plt.figure(figsize=(11, 7))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.1])
ax0 = fig.add_subplot(gs[0, :])
ax0.plot(t, flux, '.', ms=1, alpha=0.5)
ax0.set_xlabel('time (days)'); ax0.set_ylabel('flux'); ax0.set_title('Simulated light curve')
ax1 = fig.add_subplot(gs[1, 0])
ax1.plot(periods, power / power.max(), lw=1)
ax1.axvline(P, color='#ff9e5e', ls='--', lw=1)
ax1.set_xlabel('trial period (days)'); ax1.set_ylabel('BLS power (normalised)')
ax1.set_title(f'Best period: {P:.3f} d  (true {P_true})')
ax2 = fig.add_subplot(gs[1, 1])
ph = ((t - t_mid) / P + 0.5) % 1 - 0.5
ax2.plot(ph * P * 24, flux, '.', ms=1, alpha=0.25)
bins = np.linspace(-6, 6, 61)
centres = 0.5 * (bins[1:] + bins[:-1])
binned = [flux[(ph * P * 24 >= lo) & (ph * P * 24 < hi)].mean() for lo, hi in zip(bins[:-1], bins[1:])]
ax2.plot(centres, binned, 'o', ms=4, color='#ff9e5e')
ax2.set_xlim(-6, 6)
ax2.set_xlabel('hours from mid-transit'); ax2.set_title('Folded on the best period')
for a in (ax0, ax1, ax2):
    a.grid(True, linestyle='--')
fig.tight_layout()
fig.savefig('bls_from_scratch.png', dpi=110)
'''

MCMC = r'''
import numpy as np
import matplotlib.pyplot as plt

# ---------- simulated, binned phase-curve data (transit and eclipse already masked) ----------
rng = np.random.default_rng(7)
phi = np.linspace(0.06, 0.94, 60)
phi = phi[np.abs(phi - 0.5) > 0.05]
truth = dict(F0=210e-6, A=170e-6, delta=np.radians(12))

def model(theta, phi):
    F0, A, delta = theta
    return F0 - A * np.cos(2 * np.pi * phi + delta)     # planet flux vs phase

sigma = 25e-6
y = model([truth['F0'], truth['A'], truth['delta']], phi) + rng.normal(0, sigma, phi.size)

def log_prior(theta):
    F0, A, delta = theta
    if 0 < A < F0 and -np.pi / 2 < delta < np.pi / 2:  # night side can't be negative; |offset| < 90 deg
        return 0.0
    return -np.inf

def log_likelihood(theta):
    return -0.5 * np.sum(((y - model(theta, phi)) / sigma)**2)    # Gaussian errors -> chi^2

def log_posterior(theta):
    lp = log_prior(theta)
    return lp + log_likelihood(theta) if np.isfinite(lp) else -np.inf

# ---------- Metropolis-Hastings: propose a step, accept it with probability min(1, ratio) ----------
step = np.array([8e-6, 8e-6, 0.04])        # proposal sizes (tune for ~25-50% acceptance)
theta = np.array([150e-6, 100e-6, 0.0])    # starting guess
lp = log_posterior(theta)
chain, accepted = [], 0
for i in range(40000):
    trial = theta + step * rng.normal(size=3)
    lp_trial = log_posterior(trial)
    if np.log(rng.random()) < lp_trial - lp:
        theta, lp = trial, lp_trial
        accepted += 1
    chain.append(theta.copy())
chain = np.array(chain)[5000:]             # drop the burn-in
print(f'acceptance rate: {accepted / 40000:.2f}')

labels = [r'$F_0$ (ppm)', r'$A$ (ppm)', r'offset $\delta$ (deg)']
names = ['F0 (ppm)', 'A (ppm)', 'offset (deg)']
samples = np.column_stack([chain[:, 0] * 1e6, chain[:, 1] * 1e6, np.degrees(chain[:, 2])])
for name, s in zip(names, samples.T):
    lo, med, hi = np.percentile(s, [16, 50, 84])          # median and 1-sigma interval
    print(f'{name:>13}: {med:.1f} +{hi - med:.1f} -{med - lo:.1f}')

# ---------- a hand-made corner plot + the data with posterior draws ----------
fig = plt.figure(figsize=(12, 6))
gs = fig.add_gridspec(3, 6)
for i in range(3):
    for j in range(i + 1):
        ax = fig.add_subplot(gs[i, j])
        if i == j:
            ax.hist(samples[:, i], bins=40, color='#ff9e5e', histtype='stepfilled', alpha=0.8)
            ax.set_yticks([])
        else:
            ax.hist2d(samples[:, j], samples[:, i], bins=50, cmap='magma')
        if i == 2: ax.set_xlabel(labels[j], fontsize=9)
        else: ax.set_xticklabels([])
        if j == 0 and i > 0: ax.set_ylabel(labels[i], fontsize=9)
        ax.tick_params(labelsize=7)
axd = fig.add_subplot(gs[:, 3:])
grid = np.linspace(0, 1, 300)
for s in chain[rng.integers(0, len(chain), 60)]:
    axd.plot(grid, model(s, grid) * 1e6, color='#ff9e5e', alpha=0.08)
axd.errorbar(phi, y * 1e6, yerr=sigma * 1e6, fmt='o', ms=4, capsize=2, color='#6cb8ff', label='data')
axd.axvline(0.5, color='grey', ls=':', lw=1)
axd.set_xlabel('orbital phase'); axd.set_ylabel('planet flux (ppm)')
axd.set_title('Data with 60 posterior draws'); axd.legend(fontsize=8)
axd.grid(True, linestyle='--')
fig.tight_layout()
fig.savefig('mcmc_phase_curve.png', dpi=110)
'''

PLANNING = r'''
import numpy as np

h, c, kB = 6.626e-34, 2.998e8, 1.381e-23

def planck(lam, T):
    """Spectral radiance B_lambda (W m^-3 sr^-1)."""
    return 2 * h * c**2 / lam**5 / np.expm1(h * c / (lam * kB * T))

def temperatures(T_star, R_star_over_a, A_B=0.1, eps=0.0):
    """Day- and night-side temperatures (Cowan & Agol 2011); eps = 0 no heat redistribution, 1 full."""
    T0 = T_star * np.sqrt(R_star_over_a)
    T_day = T0 * (1 - A_B)**0.25 * (2 / 3 - 5 * eps / 12)**0.25
    T_night = T0 * (1 - A_B)**0.25 * (eps / 4)**0.25
    return T_day, T_night

def eclipse_depth(T_planet, T_star, k, band=(600e-9, 1000e-9)):
    """Thermal eclipse depth in a box-shaped band (TESS is roughly 600-1000 nm)."""
    lam = np.linspace(*band, 400)
    return k**2 * np.trapezoid(planck(lam, T_planet), lam) / np.trapezoid(planck(lam, T_star), lam)

T_star, a_R, k = 6400, 3.5, 0.097
for eps in (0.0, 0.5, 1.0):
    Td, Tn = temperatures(T_star, 1 / a_R, eps=eps)
    print(f'eps = {eps:.1f}: T_day = {Td:5.0f} K, T_night = {Tn:5.0f} K, '
          f'thermal eclipse depth ~ {eclipse_depth(Td, T_star, k) * 1e6:4.0f} ppm')
'''

FLOWCHART_TEX = r'''
\documentclass[tikz,border=6pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usetikzlibrary{shapes.geometric, arrows.meta, positioning}

\tikzset{
  base/.style   = {draw, thick, align=center, minimum height=9mm, text width=34mm, font=\small},
  data/.style   = {base, trapezium, trapezium left angle=72, trapezium right angle=108,
                   trapezium stretches body, fill=blue!8},
  proc/.style   = {base, rectangle, rounded corners=2mm, fill=orange!12},
  check/.style  = {base, diamond, aspect=2.2, text width=24mm, inner sep=1pt, fill=green!10},
  result/.style = {base, rectangle, fill=violet!10},
  arrow/.style  = {-{Stealth[length=2.5mm]}, thick}
}

\begin{document}
\begin{tikzpicture}[node distance=7mm and 12mm]
  \node[data]   (get)    {TESS / Kepler\\light curves\\(lightkurve, SPOC)};
  \node[proc]   (clean)  [below=of get]    {Remove bad quality flags,\\NaNs and outliers};
  \node[proc]   (detr)   [below=of clean]  {Detrend systematics\\(transits \& eclipses masked)};
  \node[check]  (ok)     [below=of detr]   {Residuals\\flat?};
  \node[proc]   (bls)    [below=of ok]     {Period search (BLS)\\fold and bin};
  \node[proc]   (fit)    [below=of bls]    {Fit transit + eclipse\\+ phase curve (MCMC)};
  \node[result] (out)    [below=of fit]    {Rp/R*, a/R*, i, eclipse depth,\\amplitude, offset, $T_{\mathrm{day}}$};

  \node[proc]   (redo)   [right=of ok]     {Change detrending\\window / method};

  \draw[arrow] (get) -- (clean);
  \draw[arrow] (clean) -- (detr);
  \draw[arrow] (detr) -- (ok);
  \draw[arrow] (ok) -- node[right, font=\footnotesize] {yes} (bls);
  \draw[arrow] (ok) -- node[above, font=\footnotesize] {no} (redo);
  \draw[arrow] (redo) |- (detr);
  \draw[arrow] (bls) -- (fit);
  \draw[arrow] (fit) -- (out);
\end{tikzpicture}
\end{document}
'''

ALL = {
    "lightcurve_components.png": LIGHTCURVE_MODEL,
    "bls_from_scratch.png": BLS,
    "mcmc_phase_curve.png": MCMC,
    "planning.txt": PLANNING,
}
