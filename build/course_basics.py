"""Static figures for the foundations page (Lectures 1, 1.5 and 2)."""

GALLERY = r'''
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
x = np.linspace(0, 2 * np.pi, 100)
fig = plt.figure(figsize=(12, 6))

ax = fig.add_subplot(2, 4, 1)                        # 1. a function
ax.plot(x, np.sin(x)); ax.set_title('plot')

ax = fig.add_subplot(2, 4, 2)                        # 2. several curves + legend
ax.plot(x, np.sin(x), label='sin x'); ax.plot(x, np.cos(x), label='cos x')
ax.legend(fontsize=8); ax.set_title('several curves')

ax = fig.add_subplot(2, 4, 3)                        # 3. scatter
ax.scatter(rng.random(100), rng.random(100), s=10); ax.set_title('scatter')

ax = fig.add_subplot(2, 4, 4)                        # 4. histogram
ax.hist(rng.standard_normal(1000), bins=30); ax.set_title('hist')

ax = fig.add_subplot(2, 4, 5)                        # 5. heatmap
im = ax.imshow(rng.random((30, 30))); fig.colorbar(im, ax=ax); ax.set_title('imshow')

g = np.linspace(-5, 5, 100)                          # 6. 2D field: potential of a point charge
Xg, Yg = np.meshgrid(g, g)
ax = fig.add_subplot(2, 4, 6)
im = ax.imshow(1 / np.sqrt(Xg**2 + Yg**2 + 0.1), extent=[-5, 5, -5, 5]); ax.set_title('potential map')

s = np.linspace(-3, 3, 50)                           # 7. 3D surface
Xs, Ys = np.meshgrid(s, s)
ax = fig.add_subplot(2, 4, 7, projection='3d')
ax.plot_surface(Xs, Ys, np.sin(np.sqrt(Xs**2 + Ys**2)), cmap='viridis'); ax.set_title('plot_surface')

t = np.linspace(0, 10, 200)                          # 8. 3D curve (helix)
ax = fig.add_subplot(2, 4, 8, projection='3d')
ax.plot(np.cos(t), np.sin(t), t); ax.set_title('3D curve')

fig.tight_layout()
fig.savefig('plot_gallery.png', dpi=100)
'''

CUMULATIVE = r'''
import numpy as np
import matplotlib.pyplot as plt

N = 200
E = np.random.default_rng(2).random(N)          # uniform numbers in [0, 1]

# the lecture's double loop: e_n = (E_1 + ... + E_n) / n
en_loop = np.zeros(N)
for n in range(N):
    total = 0
    for m in range(n + 1):
        total += E[m] / (n + 1)
    en_loop[n] = total

# the same thing in one vectorised line
en = np.cumsum(E) / np.arange(1, N + 1)
assert np.allclose(en, en_loop)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.6))
ax1.plot(E, '.', alpha=0.4, label=r'$E_m$')
ax1.plot(en, color='tab:red', label=r'$e_n$ (running mean)')
ax1.axhline(0.5, color='grey', ls='--', lw=1)
ax1.set_xlabel('n'); ax1.legend(fontsize=8)
ax2.hist(E, bins=15, density=True, alpha=0.5, label=r'$E_m$: flat')
ax2.hist(en[20:], bins=15, density=True, alpha=0.5, label=r'$e_n$: piles up at 0.5')
ax2.set_xlabel('value'); ax2.legend(fontsize=8)
for a in (ax1, ax2):
    a.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()
fig.savefig('cumulative_mean.png', dpi=100)
'''

PHYSICS_PLOTS = r'''
import numpy as np
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

# projectile ranges for three angles
ax = axes[0]
v0, g = 20, 9.81
for ang, c in zip([30, 45, 60], ['tab:blue', 'tab:red', 'tab:green']):
    th = np.radians(ang)
    t = np.linspace(0, 2 * v0 * np.sin(th) / g, 100)
    ax.plot(v0 * np.cos(th) * t, v0 * np.sin(th) * t - 0.5 * g * t**2, color=c, label=f'{ang}°')
ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)'); ax.legend(fontsize=8); ax.set_title('Projectile range')

# Kepler's third law on log axes
ax = axes[1]
a = np.array([0.39, 0.72, 1.00, 1.52, 5.20])
T = np.array([0.24, 0.62, 1.00, 1.88, 11.86])
slope = np.polyfit(np.log(a), np.log(T), 1)[0]
ax.loglog(a, T, 'o-', label=f'planets, slope = {slope:.3f}')
ax.set_xlabel('a (AU)'); ax.set_ylabel('T (years)'); ax.legend(fontsize=8); ax.set_title(r'$T^2 \propto a^3$')

# classical vs relativistic kinetic energy
ax = axes[2]
c = 3e8
beta = np.linspace(0, 0.99, 200)
gamma = 1 / np.sqrt(1 - beta**2)
ax.plot(beta, (gamma - 1) * c**2, label=r'$K_{rel} = (\gamma - 1)c^2$')
ax.plot(beta, 0.5 * (beta * c)**2, '--', label=r'$K_{cl} = \frac{1}{2}v^2$')
ax.set_ylim(0, 2e17); ax.set_xlabel('v/c'); ax.set_ylabel('K / m'); ax.legend(fontsize=8)
ax.set_title('Kinetic energy')

for ax in axes:
    ax.grid(True, which='both', linestyle='--', alpha=0.4)
fig.tight_layout()
fig.savefig('physics_plots.png', dpi=100)
'''

ALL = {"plot_gallery.png": GALLERY, "cumulative_mean.png": CUMULATIVE, "physics_plots.png": PHYSICS_PLOTS}
