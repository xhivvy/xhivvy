import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import site_style; site_style.apply()
from scipy.optimize import curve_fit
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "assets", "fig") + "/"
plt.rcParams.update({"figure.dpi": 110, "savefig.bbox": "tight"})

# 1. fit + residuals in house style (illustrative data)
rng = np.random.default_rng(3)
t = np.linspace(1, 36, 30)
y_err = np.full_like(t, 0.4)
y = 30 * np.exp(-t / 20.5) + rng.normal(0, 0.4, t.size)
def decay(t, A, T2): return A * np.exp(-t / T2)
popt, pcov = curve_fit(decay, t, y, p0=[30, 20], sigma=y_err, absolute_sigma=True)
perr = np.sqrt(np.diag(pcov))
fig, (ax, axr) = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
ax.errorbar(t, y, yerr=y_err, fmt='o', markersize=4, capsize=3, color='tab:green', label='Data')
tt = np.linspace(t.min(), t.max(), 300)
ax.plot(tt, decay(tt, *popt), '-', color='tab:red', label=fr'Fit: $T_2$ = {popt[1]:.1f} ± {perr[1]:.1f} ms')
ax.set_ylabel('Echo amplitude (V)'); ax.legend(); ax.grid(True, linestyle='--', alpha=0.4)
axr.errorbar(t, y - decay(t, *popt), yerr=y_err, fmt='o', markersize=4, capsize=3, color='tab:green')
axr.axhline(0, color='grey', lw=0.8); axr.set_xlabel('2τ (ms)'); axr.set_ylabel('Residual (V)')
axr.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout(); fig.savefig(out + "fit_residuals.png"); plt.close(fig)

# 2. jet vs viridis for 16 thermocouples
z = np.linspace(0.05, 0.8, 16); tm = np.linspace(0, 75, 76)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, cmap, title in ((axes[0], plt.cm.jet_r, "jet_r (rainbow)"), (axes[1], plt.cm.viridis, "viridis (perceptually uniform)")):
    cols = cmap(np.linspace(0, 1, 16))
    for i in range(16):
        T = 20 + 94 * np.exp(-2.8 * z[i]) * (1 - np.exp(-tm / (8 + 10 * z[i])))
        ax.plot(tm, T, color=cols[i], lw=1.4)
    ax.set_title(title); ax.set_xlabel('t (mins)'); ax.grid(True, linestyle='--', alpha=0.4)
axes[0].set_ylabel('T (°C)')
fig.tight_layout(); fig.savefig(out + "colormaps.png"); plt.close(fig)

# 3. Bode plot with -3 dB point (RC high-pass, R=1k, C=100nF)
R, C = 1e3, 100e-9
f = np.logspace(1, 6, 400); w = 2 * np.pi * f
H = (1j * w * R * C) / (1 + 1j * w * R * C)
gain = 20 * np.log10(np.abs(H)); phase = np.degrees(np.angle(H))
idx = np.where(np.diff(np.sign(gain + 3)))[0][0]
fc = f[idx] + (-3 - gain[idx]) * (f[idx+1] - f[idx]) / (gain[idx+1] - gain[idx])
fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True)
a1.semilogx(f, gain, color='tab:blue'); a1.scatter(fc, -3, color='red', marker='x', s=80, zorder=4, label=f'−3 dB at {fc:.0f} Hz')
a1.axvline(1/(2*np.pi*R*C), color='grey', ls='--', lw=0.8, label=r'$1/2\pi RC$')
a1.set_ylabel('Gain (dB)'); a1.legend(); a1.grid(True, which='both', linestyle='--', alpha=0.4)
a2.semilogx(f, phase, color='tab:orange'); a2.set_ylabel('Phase (deg)'); a2.set_xlabel('Frequency (Hz)')
a2.grid(True, which='both', linestyle='--', alpha=0.4)
fig.tight_layout(); fig.savefig(out + "bode.png"); plt.close(fig)
print("ok", fc)
