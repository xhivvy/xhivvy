"""Course examples: numerical methods, fields, quantum, Monte Carlo.
Adapted from Francisco Moura's numerical-methods tutorials."""

METHODS = r'''
import numpy as np
import matplotlib.pyplot as plt

omega, dt, T = 1.0, 0.1, 60.0             # SHO with a deliberately large time step
N = int(T / dt)
t = np.arange(N) * dt

def f(s):                                 # x'' = -w^2 x  as  (x, v)' = (v, -w^2 x)
    x, v = s
    return np.array([v, -omega**2 * x])

def euler(s):
    return s + dt * f(s)

def euler_cromer(s):
    x, v = s
    v = v - dt * omega**2 * x             # update velocity first...
    return np.array([x + dt * v, v])      # ...then move with the NEW velocity

def rk4(s):
    k1 = f(s)
    k2 = f(s + 0.5 * dt * k1)
    k3 = f(s + 0.5 * dt * k2)
    k4 = f(s + dt * k3)
    return s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

def verlet(s):                            # velocity Verlet
    x, v = s
    a = -omega**2 * x
    x_new = x + v * dt + 0.5 * a * dt**2
    v_new = v + 0.5 * (a - omega**2 * x_new) * dt
    return np.array([x_new, v_new])

def run(step):
    s = np.zeros((N, 2)); s[0] = [1.0, 0.0]
    for n in range(N - 1):
        s[n + 1] = step(s[n])
    return s

def adams_bashforth4():
    s = np.zeros((N, 2)); s[0] = [1.0, 0.0]
    for n in range(3):                    # needs 4 starting points: get them with RK4
        s[n + 1] = rk4(s[n])
    F = [f(s[n]) for n in range(4)]
    for n in range(3, N - 1):
        s[n + 1] = s[n] + dt / 24 * (55 * F[-1] - 59 * F[-2] + 37 * F[-3] - 9 * F[-4])
        F.append(f(s[n + 1]))
    return s

results = {'Euler': run(euler), 'Euler-Cromer': run(euler_cromer), 'RK4': run(rk4),
           'Velocity Verlet': run(verlet), 'Adams-Bashforth 4': adams_bashforth4()}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(t, np.cos(omega * t), color='grey', lw=3, alpha=0.4, label='exact')
for name, s in results.items():
    ax1.plot(t, s[:, 0], lw=1, label=name)
    E = 0.5 * s[:, 1]**2 + 0.5 * omega**2 * s[:, 0]**2
    ax2.semilogy(t, E / E[0], lw=1.2, label=name)
ax1.set_xlim(40, 60); ax1.set_ylim(-3, 3)
ax1.set_xlabel('t'); ax1.set_ylabel('x'); ax1.set_title(f'Last few periods, dt = {dt}')
ax2.set_xlabel('t'); ax2.set_ylabel(r'$E/E_0$'); ax2.set_title('Energy')
for a in (ax1, ax2):
    a.grid(True, which='both', linestyle='--', alpha=0.4)
ax1.legend(fontsize=8, loc='upper left', ncol=2)
fig.tight_layout()
fig.savefig('ode_methods_comparison.png', dpi=110)
'''

PHASE = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

omega, dt, N = 1.0, 0.15, 260
def f(s): return np.array([s[1], -omega**2 * s[0]])
steppers = {
    'Euler': lambda s: s + dt * f(s),
    'Euler-Cromer': lambda s: np.array([s[0] + dt * (s[1] - dt * omega**2 * s[0]),
                                        s[1] - dt * omega**2 * s[0]]),
    'RK4': None,
}
def rk4(s):
    k1 = f(s); k2 = f(s + dt / 2 * k1); k3 = f(s + dt / 2 * k2); k4 = f(s + dt * k3)
    return s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
steppers['RK4'] = rk4

paths = {}
for name, step in steppers.items():
    s = np.array([1.0, 0.0]); p = [s]
    for _ in range(N - 1):
        s = step(s); p.append(s)
    paths[name] = np.array(p)

fig, ax = plt.subplots(figsize=(5, 5))
ph = np.linspace(0, 2 * np.pi, 200)
ax.plot(np.cos(ph), np.sin(ph), 'k--', lw=1, alpha=0.5, label='exact orbit')
colours = {'Euler': 'tab:red', 'Euler-Cromer': 'tab:green', 'RK4': 'tab:blue'}
arts = {}
for name, c in colours.items():
    tr, = ax.plot([], [], color=c, lw=1, alpha=0.6)
    pt, = ax.plot([], [], 'o', color=c, label=name)
    arts[name] = (tr, pt)
ax.set_xlim(-2.6, 2.6); ax.set_ylim(-2.6, 2.6); ax.set_aspect('equal')
ax.set_xlabel('x'); ax.set_ylabel('v'); ax.set_title(f'Phase space, dt = {dt}')
ax.legend(loc='upper right', fontsize=8); ax.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(n):
    out = []
    for name, (tr, pt) in arts.items():
        P = paths[name]
        tr.set_data(P[:n + 1, 0], P[:n + 1, 1]); pt.set_data([P[n, 0]], [P[n, 1]])
        out += [tr, pt]
    return out

anim = FuncAnimation(fig, update, frames=range(0, N, 2), interval=40, blit=True)
anim.save('phase_space_methods.gif', writer=PillowWriter(fps=25), dpi=72)
'''

SPRING = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

m, k, b = 1.0, 1.0, 0.2              # mass, spring constant, damping (air resistance)
dt, t_max = 0.05, 30.0
t = np.arange(0, t_max, dt)

def f(u, t):                         # u = (x, v):  x' = v,  v' = -(k/m) x - (b/m) v
    x, v = u
    return np.array([v, -(k / m) * x - (b / m) * v])

def rk4_step(u, t, dt):
    k1 = f(u, t)
    k2 = f(u + 0.5 * dt * k1, t + 0.5 * dt)
    k3 = f(u + 0.5 * dt * k2, t + 0.5 * dt)
    k4 = f(u + dt * k3, t + dt)
    return u + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

u = np.array([1.0, 0.0])
x = np.zeros_like(t)
for n, tn in enumerate(t):
    x[n] = u[0]
    u = rk4_step(u, tn, dt)

def spring(x_end, x_wall=-3.0, coils=12, amp=0.18):
    """Zig-zag line from the wall to the block."""
    xs = np.linspace(x_wall, x_end - 0.4, 2 * coils + 2)
    ys = np.zeros_like(xs)
    ys[1:-1] = amp * (-1)**np.arange(2 * coils)
    return xs, ys

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5), gridspec_kw={'height_ratios': [1, 1.5]})
ax1.set_xlim(-3.2, 2); ax1.set_ylim(-0.8, 0.8); ax1.axis('off')
ax1.plot([-3, -3], [-0.6, 0.6], '-', color='grey', lw=4)        # wall
ax1.plot([-3, 2], [-0.45, -0.45], '-', color='grey', lw=1)      # floor
coil, = ax1.plot([], [], color='grey', lw=1.5)
block, = ax1.plot([], [], 's', color='tab:orange', ms=28)
ax2.plot(t, np.exp(-b * t / (2 * m)), '--', color='grey', lw=1, label=r'envelope $e^{-bt/2m}$')
ax2.plot(t, -np.exp(-b * t / (2 * m)), '--', color='grey', lw=1)
trace, = ax2.plot([], [], color='tab:orange', lw=1.8, label='RK4')
ax2.set_xlim(0, t_max); ax2.set_ylim(-1.1, 1.1)
ax2.set_xlabel('t (s)'); ax2.set_ylabel('x (m)')
ax2.legend(loc='upper right', fontsize=8); ax2.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(n):
    coil.set_data(*spring(x[n]))
    block.set_data([x[n]], [-0.15])
    trace.set_data(t[:n + 1], x[:n + 1])
    return coil, block, trace

anim = FuncAnimation(fig, update, frames=range(0, len(t), 5), interval=50, blit=True)
anim.save('mass_spring_rk4.gif', writer=PillowWriter(fps=20), dpi=72)
'''

BORIS = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

def boris(x, v, E, B, qm, dt):
    v_minus = v + qm * E * dt / 2                 # 1. half electric kick
    t_vec = qm * B * dt / 2                       # 2. magnetic rotation
    s_vec = 2 * t_vec / (1 + t_vec @ t_vec)
    v_prime = v_minus + np.cross(v_minus, t_vec)
    v_plus = v_minus + np.cross(v_prime, s_vec)
    v_new = v_plus + qm * E * dt / 2              # 3. second half electric kick
    return x + v_new * dt, v_new                  # 4. move

def euler(x, v, E, B, qm, dt):
    v_new = v + qm * (E + np.cross(v, B)) * dt
    return x + v_new * dt, v_new

def track(pusher, E, B, v0, dt, steps, qm=1.0):
    x, v = np.zeros(3), np.array(v0, float)
    out = np.zeros((steps, 3))
    for n in range(steps):
        out[n] = x
        x, v = pusher(x, v, E, B, qm, dt)
    return out

B = np.array([0, 0, 1.0])
drift = track(boris, np.array([0, 0.3, 0]), B, [0, 1.0, 0], dt=0.1, steps=600)   # E x B drift
pure_boris = track(boris, np.zeros(3), B, [0, 1.0, 0], dt=0.4, steps=300)         # pure B field
pure_euler = track(euler, np.zeros(3), B, [0, 1.0, 0], dt=0.4, steps=300)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={'width_ratios': [1.5, 1]})
ax1.set_xlim(-1, 20); ax1.set_ylim(-3.5, 1); ax1.set_aspect('equal')
ax1.set_title(r'Boris: $\vec E \times \vec B$ drift ($E_y = 0.3$, $B_z = 1$)', fontsize=10)
ax1.set_xlabel('x'); ax1.set_ylabel('y'); ax1.grid(True, linestyle='--', alpha=0.4)
d_tr, = ax1.plot([], [], color='tab:purple', lw=1.2)
d_pt, = ax1.plot([], [], 'o', color='tab:purple')
ax2.set_xlim(-6, 6); ax2.set_ylim(-6, 6); ax2.set_aspect('equal')
ax2.set_title('Pure B field, dt = 0.4', fontsize=10)
ax2.grid(True, linestyle='--', alpha=0.4)
b_tr, = ax2.plot([], [], color='tab:blue', lw=1.5, label='Boris (|v| conserved)')
e_tr, = ax2.plot([], [], color='tab:red', lw=1, label='Euler (spirals out)')
ax2.legend(loc='lower right', fontsize=8)
fig.tight_layout()

def update(i):
    n1, n2 = 2 * i, i
    d_tr.set_data(drift[:n1 + 1, 0], drift[:n1 + 1, 1]); d_pt.set_data([drift[n1, 0]], [drift[n1, 1]])
    b_tr.set_data(pure_boris[:n2 + 1, 0], pure_boris[:n2 + 1, 1])
    e_tr.set_data(pure_euler[:n2 + 1, 0], pure_euler[:n2 + 1, 1])
    return d_tr, d_pt, b_tr, e_tr

anim = FuncAnimation(fig, update, frames=range(0, 300, 2), interval=40, blit=True)
anim.save('boris_pusher.gif', writer=PillowWriter(fps=25), dpi=72)
'''

WAVE1D = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

Nx, c = 201, 1.0
x = np.linspace(0, 1, Nx)
dx = x[1] - x[0]
dt = 0.9 * dx / c                         # Courant number C = c dt/dx must be <= 1
C2 = (c * dt / dx)**2
steps = int(2.0 / dt)

u = np.exp(-500 * (x - 0.3)**2)           # plucked string, released from rest
u[0] = u[-1] = 0.0                        # fixed ends
# first step from a Taylor expansion (zero initial velocity)
u_prev = u.copy()
u = u_prev.copy()
u[1:-1] = u_prev[1:-1] + 0.5 * C2 * (u_prev[2:] - 2 * u_prev[1:-1] + u_prev[:-2])

frames = [u_prev.copy()]
for n in range(steps):
    u_next = np.zeros_like(u)
    # the whole interior at once: no loop over i
    u_next[1:-1] = 2 * u[1:-1] - u_prev[1:-1] + C2 * (u[2:] - 2 * u[1:-1] + u[:-2])
    u_prev, u = u, u_next
    if n % 4 == 0:
        frames.append(u.copy())

fig, ax = plt.subplots(figsize=(7, 3))
line, = ax.plot(x, frames[0], color='tab:blue', lw=2)
ax.set_xlim(0, 1); ax.set_ylim(-1.1, 1.1)
ax.set_xlabel('x'); ax.set_ylabel('u'); ax.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    line.set_ydata(frames[i])                 # only y changes
    return line,

anim = FuncAnimation(fig, update, frames=len(frames), interval=40, blit=True)
anim.save('wave_1d_fd.gif', writer=PillowWriter(fps=25), dpi=72)
'''

FDTD_SLIT = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

Ny, Nx = 240, 360                    # grid (rows = y, columns = x)
dx, dt = 1.0, 0.5                    # 2D stability: c dt/dx <= 1/sqrt(2)
wavelength = 12.0
omega = 2 * np.pi / wavelength       # c = 1 in open space

# c(x, y): 1 everywhere, 0 inside the barrier except at the two slits
c = np.ones((Ny, Nx))
xb, slit_w, sep = 150, 8, 40
c[:, xb - 2:xb + 2] = 0.0
for yc in (Ny // 2 - sep // 2, Ny // 2 + sep // 2):
    c[yc - slit_w // 2:yc + slit_w // 2, xb - 2:xb + 2] = 1.0

# absorbing layer: multiply the field by slightly less than 1 near the edges
pml = 30
ramp = 1 - 0.06 * ((pml - np.arange(pml)) / pml)**2
damp = np.ones((Ny, Nx))
damp[:, :pml] *= ramp; damp[:, -pml:] *= ramp[::-1]
damp[:pml, :] *= ramp[:, None]; damp[-pml:, :] *= ramp[::-1][:, None]

E = np.zeros((Ny, Nx)); E_prev = np.zeros_like(E)
snaps = []
for n in range(700):
    lap = np.zeros_like(E)
    lap[1:-1, 1:-1] = (E[2:, 1:-1] + E[:-2, 1:-1] + E[1:-1, 2:] + E[1:-1, :-2]
                       - 4 * E[1:-1, 1:-1]) / dx**2
    E_next = (2 * E - E_prev + (c * dt)**2 * lap) * damp
    ramp_in = min(1.0, n * dt / 20)                       # switch the source on gently
    E_next[pml:-pml, 45] += 0.25 * ramp_in * np.sin(omega * n * dt)   # soft source: ADD, don't overwrite
    E_prev, E = E, E_next
    if n % 14 == 0:
        snaps.append(E.copy())

fig, ax = plt.subplots(figsize=(6, 4))
img = ax.imshow(snaps[0], cmap='berlin', vmin=-1.5, vmax=1.5, origin='lower')   # dark-centred diverging map
ax.imshow(np.where(c == 0, 1.0, np.nan), cmap='gray', vmin=0, vmax=1, origin='lower')   # barrier in white
ax.set_xticks([]); ax.set_yticks([])
ax.set_title('FDTD: a plane wave through a double slit')
fig.tight_layout()

def update(i):
    img.set_data(snaps[i])
    return img,

anim = FuncAnimation(fig, update, frames=len(snaps), interval=50, blit=True)
anim.save('fdtd_double_slit.gif', writer=PillowWriter(fps=15), dpi=60)
'''

ACOUSTIC = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

N, L = 400, 120                 # grid points along x and y
dt, c = 0.1, 1.5
x, y = np.arange(N), np.arange(L)
Y, X = np.meshgrid(y, x)        # arrays have shape (N, L): first index is x

# sponge layer on the two long edges (y = 0 and y = L)
pml, sigma_max = 20, 0.5
damp = np.zeros((N, L))
for i in range(pml):
    val = sigma_max * ((pml - i) / pml)**2
    damp[:, i] = val
    damp[:, L - 1 - i] = val

# directional start: the previous state is the same pulse shifted back by c*dt
x0, y0, w = N // 5, L // 2, 8.0
u = np.exp(-((X - x0)**2 + (Y - y0)**2) / (2 * w**2))
u_prev = np.exp(-((X - (x0 - c * dt))**2 + (Y - y0)**2) / (2 * w**2))

snaps = []
for n in range(1500):
    lap = (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1) - 4 * u)
    u_next = 2 * u - u_prev + (c * dt)**2 * lap - damp * (u - u_prev)
    u_prev, u = u, u_next
    if n % 25 == 0:
        snaps.append(np.abs(u).T)              # transpose so x runs left to right

fig, ax = plt.subplots(figsize=(8, 2.8))
img = ax.imshow(snaps[0], cmap='viridis', vmin=0, vmax=0.35, origin='lower', aspect='auto')
ax.axhspan(0, pml, color='white', alpha=0.15); ax.axhspan(L - pml, L, color='white', alpha=0.15)
ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_title('Directional pulse with absorbing edges (shaded)')
fig.tight_layout()

def update(i):
    img.set_data(snaps[i])
    return img,

anim = FuncAnimation(fig, update, frames=len(snaps), interval=50, blit=True)
anim.save('acoustic_pml.gif', writer=PillowWriter(fps=12), dpi=64)
'''

DIFFUSION = r'''
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import solve_banded

Nx, alpha = 101, 1.0
x = np.linspace(0, 1, Nx); dx = x[1] - x[0]
dt = 0.6 * dx**2 / alpha                 # explicit method needs alpha dt/dx^2 <= 0.5
u0 = np.where((x > 0.25) & (x < 0.5), 1.0, 0.0)

# --- explicit (FTCS) ---
def explicit(u):
    r = alpha * dt / dx**2
    u_new = u.copy()
    u_new[1:-1] = u[1:-1] + r * (u[2:] - 2 * u[1:-1] + u[:-2])
    u_new[0] = u_new[-1] = 0
    return u_new

# --- Crank-Nicolson: A u_new = B u, A tridiagonal -> banded solver ---
r = alpha * dt / (2 * dx**2)
ab = np.zeros((3, Nx))                    # A stored by diagonals for solve_banded
ab[0, 1:] = -r                            # upper diagonal
ab[1, :] = 1 + 2 * r                      # main diagonal
ab[2, :-1] = -r                           # lower diagonal
def crank_nicolson(u):
    rhs = (1 - 2 * r) * u
    rhs[1:] += r * u[:-1]
    rhs[:-1] += r * u[1:]
    return solve_banded((1, 1), ab, rhs)

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
for ax, step, name in zip(axes, [explicit, crank_nicolson], ['Explicit (unstable here)', 'Crank-Nicolson (same dt)']):
    u = u0.copy()
    for n in range(121):
        if n in (0, 20, 60, 120):
            ax.plot(x, u, label=f'step {n}')
        u = step(u)
    ax.set_title(name + rf', $\alpha\,\Delta t/\Delta x^2$ = 0.6')
    ax.set_xlabel('x'); ax.grid(True, linestyle='--', alpha=0.4)
axes[0].set_ylim(-1.5, 2); axes[0].set_ylabel('u'); axes[0].legend(fontsize=8)
fig.tight_layout()
fig.savefig('diffusion_explicit_vs_cn.png', dpi=110)
'''

SSFM = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

# units: hbar = m = 1
Nx, dt = 512, 0.01
x = np.linspace(-10, 10, Nx, endpoint=False)
dx = x[1] - x[0]
k = 2 * np.pi * np.fft.fftfreq(Nx, d=dx)        # wavenumbers in FFT order

V = 0.5 * x**2                                   # harmonic potential (omega = 1)
psi = np.exp(-(x + 3)**2) * np.exp(1j * 2 * x)   # displaced, moving wave packet
psi /= np.sqrt(np.sum(np.abs(psi)**2) * dx)      # normalise

half_V = np.exp(-1j * V * dt / 2)                # e^{-i V dt/2}
full_T = np.exp(-1j * (k**2 / 2) * dt)           # e^{-i T dt}, T = k^2/2

def strang_step(psi):
    psi = half_V * psi                           # half kick (real space)
    psi = np.fft.ifft(full_T * np.fft.fft(psi))  # full drift (momentum space)
    return half_V * psi                          # half kick

frames = []
for n in range(int(2 * np.pi / dt)):             # one classical period
    if n % 5 == 0:
        frames.append(psi.copy())
    psi = strang_step(psi)

fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(x, V / 40, color='grey', lw=1, label='V(x), scaled')
dens, = ax.plot([], [], color='tab:purple', lw=2, label=r'$|\psi|^2$')
real, = ax.plot([], [], color='tab:purple', lw=0.8, alpha=0.4, label=r'Re $\psi$')
norm = ax.text(0.02, 0.9, '', transform=ax.transAxes, fontsize=9)
ax.set_xlim(-8, 8); ax.set_ylim(-0.8, 1.0)
ax.set_xlabel('x'); ax.legend(loc='upper right', fontsize=8); ax.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    p = frames[i]
    dens.set_data(x, np.abs(p)**2)
    real.set_data(x, p.real)
    norm.set_text(rf'$\int|\psi|^2 dx$ = {np.sum(np.abs(p)**2) * dx:.6f}')
    return dens, real, norm

anim = FuncAnimation(fig, update, frames=len(frames), interval=40, blit=True)
anim.save('split_step_harmonic.gif', writer=PillowWriter(fps=25), dpi=72)
'''

QUANTUM_SLIT = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import LinearSegmentedColormap, PowerNorm

hbar = m = 1.0
Nx, Ny, Lx, Ly = 512, 256, 30.0, 16.0
dx, dy, dt = Lx / Nx, Ly / Ny, 0.001
x = np.linspace(-Lx / 2, Lx / 2, Nx, endpoint=False)
y = np.linspace(-Ly / 2, Ly / 2, Ny, endpoint=False)
X, Y = np.meshgrid(x, y)

# potential: optional harmonic guide + a tall barrier with two openings
alpha = 0.0                                    # the original tutorial adds alpha*(x^2 + y^2)
V = alpha * (X**2 + Y**2)
slit_w, slit_sep, thick = 0.8, 2.5, 0.3
barrier = np.abs(X) < thick
slits = (np.abs(Y - slit_sep / 2) < slit_w / 2) | (np.abs(Y + slit_sep / 2) < slit_w / 2)
V[barrier & ~slits] = 1000.0

# Gaussian packet moving in +x
x0, sigma, k0 = -7.0, 1.0, 20.0
psi = np.exp(-((X - x0)**2 + Y**2) / (4 * sigma**2)) * np.exp(1j * k0 * X)
psi /= np.sqrt(np.sum(np.abs(psi)**2) * dx * dy)

KX, KY = np.meshgrid(2 * np.pi * np.fft.fftfreq(Nx, dx), 2 * np.pi * np.fft.fftfreq(Ny, dy))
half_V = np.exp(-1j * V * dt / (2 * hbar))
full_T = np.exp(-1j * hbar * (KX**2 + KY**2) * dt / (2 * m))

def evolve(psi):
    psi = half_V * psi
    psi = np.fft.ifft2(full_T * np.fft.fft2(psi))
    return half_V * psi

neon = LinearSegmentedColormap.from_list('neon', ['#000000', '#0a0a2e', '#1a1a4e', '#2d2d7d',
                                                  '#00ffff', '#00ff00', '#ffff00', '#ff00ff', '#ffffff'])
fig, ax = plt.subplots(figsize=(8, 4.4), facecolor='black')
ax.set_facecolor('black')
img = ax.imshow(np.abs(psi)**2, extent=[-Lx / 2, Lx / 2, -Ly / 2, Ly / 2], origin='lower',
                cmap=neon, norm=PowerNorm(0.5, vmin=0, vmax=0.12), aspect='auto')
for y1, y2 in [(slit_sep / 2 + slit_w / 2, Ly / 2), (-slit_sep / 2 + slit_w / 2, slit_sep / 2 - slit_w / 2),
               (-Ly / 2, -slit_sep / 2 - slit_w / 2)]:
    ax.plot([0, 0], [y1, y2], 'w-', lw=2, alpha=0.8)
ax.tick_params(colors='cyan')
for sp in ax.spines.values():
    sp.set_color('cyan')
title = ax.set_title('', color='#00ff00')
fig.tight_layout()

def update(frame):
    global psi
    for _ in range(10):                          # several physics steps per frame
        psi = evolve(psi)
    img.set_data(np.abs(psi)**2)
    title.set_text(f'|ψ|²,  t = {(frame + 1) * 10 * dt:.2f}')
    return img, title

anim = FuncAnimation(fig, update, frames=70, interval=50, blit=False)
anim.save('quantum_double_slit.gif', writer=PillowWriter(fps=15), dpi=64)
'''

CN_WELL = r'''
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import solve_banded

# hbar = m = 1.  Kinetic part by Crank-Nicolson, potential by half-step phases.
Nx, dt = 2000, 0.02
x = np.linspace(-40, 40, Nx); dx = x[1] - x[0]
V0, Lw = 1.0, 20.0
V = np.where(np.abs(x) < Lw / 2, -V0 * np.sqrt(np.clip(1 - (2 * x / Lw)**2, 0, None)), 0.0)

x0, sigma, k0 = -22.0, 2.0, 1.2
psi = np.exp(-(x - x0)**2 / (2 * sigma**2) + 1j * k0 * x).astype(complex)
psi /= np.sqrt(np.sum(np.abs(psi)**2) * dx)

# H_kin = -(1/2) d2/dx2  ->  (I + i dt/2 H) psi_new = (I - i dt/2 H) psi
a = 1j * dt / (4 * dx**2)                       # i dt/2 * 1/(2 dx^2)
ab = np.zeros((3, Nx), complex)
ab[0, 1:], ab[1, :], ab[2, :-1] = -a, 1 + 2 * a, -a
half_V = np.exp(-1j * V * dt / 2)

def cn_kinetic(p):
    rhs = (1 - 2 * a) * p
    rhs[1:] += a * p[:-1]
    rhs[:-1] += a * p[1:]
    return solve_banded((1, 1), ab, rhs)

fig, ax = plt.subplots(figsize=(9, 3.8))
ax.fill_between(x, V, 0, color='grey', alpha=0.3, label='V(x)')
for n in range(1601):
    if n in (0, 500, 900, 1600):
        ax.plot(x, np.abs(psi)**2 * 6, lw=1.5, label=f't = {n * dt:.0f}')
    psi = half_V * psi
    psi = cn_kinetic(psi)
    psi = half_V * psi
print('norm at the end:', np.sum(np.abs(psi)**2) * dx)
ax.set_xlim(-40, 40); ax.set_xlabel('x'); ax.set_ylabel(r'$|\psi|^2$ (scaled)')
ax.legend(fontsize=8, ncol=5, loc='upper left'); ax.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()
fig.savefig('cn_split_well.png', dpi=110)
'''

POTTS = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import ListedColormap

q, J, L, T = 5, 1.0, 64, 0.6          # T below T_c = 1/ln(1 + sqrt(5)) ~ 0.85
N = L * L
rng = np.random.default_rng(1)
lat = rng.integers(0, q, size=(L, L))  # random (hot) start

def delta_energy(lat, x, y, new):
    old = lat[x, y]
    if new == old:
        return 0.0
    dE = 0.0
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nb = lat[(x + dx) % L, (y + dy) % L]     # periodic boundaries
        dE += J * (nb == old) - J * (nb == new)
    return dE

def sweep(lat):
    """One Monte Carlo sweep = N Metropolis attempts."""
    xs, ys = rng.integers(0, L, N), rng.integers(0, L, N)
    news, us = rng.integers(0, q, N), rng.random(N)
    for x, y, new, u in zip(xs, ys, news, us):
        dE = delta_energy(lat, x, y, new)
        if dE <= 0 or u < np.exp(-dE / T):
            lat[x, y] = new

def order_parameter(lat):
    n_max = np.bincount(lat.ravel(), minlength=q).max()
    return (q * n_max - N) / (N * (q - 1))

snaps, m = [], []
for s in range(161):
    if s % 2 == 0:
        snaps.append(lat.copy()); m.append(order_parameter(lat))
    sweep(lat)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4), gridspec_kw={'width_ratios': [1, 1.2]})
cmap = ListedColormap(['#264653', '#2a9d8f', '#e9c46a', '#f4a261', '#e76f51'])
img = ax1.imshow(snaps[0], cmap=cmap, vmin=-0.5, vmax=q - 0.5)
ax1.set_xticks([]); ax1.set_yticks([]); ax1.set_title(f'q = {q} Potts, T = {T}')
ax2.set_xlim(0, 160); ax2.set_ylim(0, 1)
ax2.set_xlabel('Monte Carlo sweeps'); ax2.set_ylabel('order parameter m')
ax2.grid(True, linestyle='--', alpha=0.4)
mline, = ax2.plot([], [], color='tab:red')
fig.tight_layout()

def update(i):
    img.set_data(snaps[i])
    mline.set_data(np.arange(i + 1) * 2, m[:i + 1])
    return img, mline

anim = FuncAnimation(fig, update, frames=len(snaps), interval=60, blit=True)
anim.save('potts_q5.gif', writer=PillowWriter(fps=15), dpi=72)
'''

ALL = {
    "ode_methods_comparison.png": METHODS,
    "phase_space_methods.gif": PHASE,
    "mass_spring_rk4.gif": SPRING,
    "boris_pusher.gif": BORIS,
    "wave_1d_fd.gif": WAVE1D,
    "fdtd_double_slit.gif": FDTD_SLIT,
    "acoustic_pml.gif": ACOUSTIC,
    "diffusion_explicit_vs_cn.png": DIFFUSION,
    "split_step_harmonic.gif": SSFM,
    "quantum_double_slit.gif": QUANTUM_SLIT,
    "cn_split_well.png": CN_WELL,
    "potts_q5.gif": POTTS,
}
