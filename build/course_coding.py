"""Coding I haven't learned yet: runnable examples (NumPy/SciPy/matplotlib)."""

VECTORISE = r'''
import numpy as np
import time

x = np.random.default_rng(0).random(1_000_000)

t0 = time.perf_counter()
total = 0.0
for value in x:                      # a Python loop: one number at a time
    total += value**2
t_loop = time.perf_counter() - t0

t0 = time.perf_counter()
total_np = np.sum(x**2)              # vectorised: the loop happens inside NumPy (in C)
t_vec = time.perf_counter() - t0

print(f'loop:       {t_loop * 1000:7.1f} ms')
print(f'vectorised: {t_vec * 1000:7.1f} ms   ({t_loop / t_vec:.0f}x faster, same answer: {np.isclose(total, total_np)})')
'''

BOOTSTRAP = r'''
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

rng = np.random.default_rng(3)
x = np.linspace(0, 10, 25)
y_err = np.full_like(x, 0.8)
y = 1.7 * x + 2.0 + rng.normal(0, 0.8, x.size)

def line(x, m, c):
    return m * x + c

popt, pcov = curve_fit(line, x, y, sigma=y_err, absolute_sigma=True)
m_fit, m_err = popt[0], np.sqrt(pcov[0, 0])

# bootstrap: resample the data points WITH replacement, refit, repeat
slopes = []
for _ in range(3000):
    i = rng.integers(0, x.size, x.size)
    p, _ = curve_fit(line, x[i], y[i], sigma=y_err[i])
    slopes.append(p[0])
slopes = np.array(slopes)
print(f'curve_fit:  m = {m_fit:.3f} ± {m_err:.3f}')
print(f'bootstrap:  m = {np.median(slopes):.3f} ± {np.std(slopes):.3f}')

fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(slopes, bins=60, density=True, alpha=0.75, label='bootstrap slopes')
g = np.linspace(slopes.min(), slopes.max(), 300)
ax.plot(g, np.exp(-0.5 * ((g - m_fit) / m_err)**2) / (m_err * np.sqrt(2 * np.pi)), lw=2, label='curve_fit Gaussian')
ax.set_xlabel('slope m'); ax.set_ylabel('probability density'); ax.legend()
ax.grid(True, linestyle='--')
fig.tight_layout()
fig.savefig('bootstrap.png', dpi=110)
'''

SCIPY = r'''
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp, quad
from scipy.optimize import least_squares, brentq

# ---------- 1. solve_ivp: projectile with quadratic drag, stopping when it lands ----------
def rhs(t, s, k):
    x, y, vx, vy = s
    v = np.hypot(vx, vy)
    return [vx, vy, -k * v * vx, -9.81 - k * v * vy]

def hit_ground(t, s, k):
    return s[1]                 # the event fires when y crosses zero...
hit_ground.terminal = True      # ...and stops the integration
hit_ground.direction = -1       # only when falling

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2))
for k in (0.0, 0.01, 0.03, 0.08):
    sol = solve_ivp(rhs, (0, 10), [0, 0, 25 * np.cos(0.8), 25 * np.sin(0.8)], args=(k,),
                    events=hit_ground, max_step=0.01)
    ax1.plot(sol.y[0], sol.y[1], label=f'k = {k}  (lands at {sol.t_events[0][0]:.2f} s)')
ax1.set_xlabel('x (m)'); ax1.set_ylabel('y (m)'); ax1.set_title('solve_ivp with an event')
ax1.legend(fontsize=8); ax1.grid(True, linestyle='--')

# ---------- 2. least_squares: a robust fit that ignores outliers ----------
rng = np.random.default_rng(1)
t = np.linspace(0, 10, 40)
y = 5 * np.exp(-t / 3) + 0.5 + rng.normal(0, 0.08, t.size)
y[[6, 14, 27]] += [2.0, -1.5, 1.8]                        # three bad points

def residuals(p, t, y):
    A, tau, c = p
    return A * np.exp(-t / tau) + c - y

plain = least_squares(residuals, [4, 2, 0], args=(t, y))
robust = least_squares(residuals, [4, 2, 0], args=(t, y), loss='soft_l1', f_scale=0.1)
tt = np.linspace(0, 10, 300)
ax2.plot(t, y, 'o', ms=4, label='data (3 outliers)')
ax2.plot(tt, residuals(plain.x, tt, 0), label=f'ordinary: tau = {plain.x[1]:.2f}')
ax2.plot(tt, residuals(robust.x, tt, 0), label=f'robust (soft_l1): tau = {robust.x[1]:.2f}')
ax2.set_xlabel('t'); ax2.set_title('least_squares, true tau = 3'); ax2.legend(fontsize=8)
ax2.grid(True, linestyle='--')
fig.tight_layout()
fig.savefig('scipy_tools.png', dpi=110)

# ---------- 3. quad and brentq ----------
area, err = quad(lambda x: np.exp(-x**2), -np.inf, np.inf)
print(f'integral of exp(-x^2) = {area:.6f}  (sqrt(pi) = {np.sqrt(np.pi):.6f})')
root = brentq(lambda x: np.tan(x) - x, 4.3, 4.6)          # needs a bracket where the sign changes
print(f'first non-zero solution of tan(x) = x: x = {root:.6f}')
'''

FFT = r'''
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt, savgol_filter

fs = 500                                  # sampling rate (Hz)
t = np.arange(0, 2, 1 / fs)
rng = np.random.default_rng(2)
signal = np.sin(2 * np.pi * 12 * t) + 0.5 * np.sin(2 * np.pi * 40 * t)
noisy = signal + 0.8 * rng.normal(size=t.size)

# ---------- power spectrum ----------
freqs = np.fft.rfftfreq(t.size, d=1 / fs)              # 0 ... Nyquist (fs/2)
spectrum = np.abs(np.fft.rfft(noisy * np.hanning(t.size)))**2   # a window reduces leakage

# ---------- two ways to smooth ----------
b, a = butter(4, 20, btype='low', fs=fs)                # 4th-order low-pass at 20 Hz
low = filtfilt(b, a, noisy)                             # forwards + backwards: no time shift
smooth = savgol_filter(noisy, window_length=31, polyorder=3)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2))
ax1.semilogy(freqs, spectrum, lw=1)
ax1.set_xlim(0, 100); ax1.set_xlabel('frequency (Hz)'); ax1.set_ylabel('power')
ax1.set_title('Peaks at 12 Hz and 40 Hz stand out of the noise')
ax2.plot(t, noisy, lw=0.6, alpha=0.4, label='noisy')
ax2.plot(t, low, lw=2, label='Butterworth low-pass 20 Hz')
ax2.plot(t, smooth, lw=1.2, label='Savitzky-Golay')
ax2.plot(t, np.sin(2 * np.pi * 12 * t), '--', lw=1, color='white', label='12 Hz component')
ax2.set_xlim(0, 0.5); ax2.set_xlabel('t (s)'); ax2.legend(fontsize=8, loc='upper right')
for a_ in (ax1, ax2):
    a_.grid(True, linestyle='--')
fig.tight_layout()
fig.savefig('fft_filtering.png', dpi=110)
'''

ALIASING = r'''
import numpy as np
import matplotlib.pyplot as plt

f_true = 9.0                           # Hz
t_fine = np.linspace(0, 1, 2000)
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.plot(t_fine, np.sin(2 * np.pi * f_true * t_fine), lw=1, alpha=0.6, label='9 Hz signal')
for fs, mk in ((40, 'o'), (10, 's')):
    ts = np.arange(0, 1, 1 / fs)
    ax.plot(ts, np.sin(2 * np.pi * f_true * ts), mk + '--', ms=5, label=f'sampled at {fs} Hz')
ax.set_xlabel('t (s)'); ax.legend(fontsize=8, loc='upper right'); ax.grid(True, linestyle='--')
ax.set_title('Sampling below 2 x 9 Hz makes a fake 1 Hz wave (aliasing)')
fig.tight_layout()
fig.savefig('aliasing.png', dpi=110)
'''

ALL = {
    "vectorise.txt": VECTORISE,
    "bootstrap.png": BOOTSTRAP,
    "scipy_tools.png": SCIPY,
    "fft_filtering.png": FFT,
    "aliasing.png": ALIASING,
}
