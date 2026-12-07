"""Course examples: first animations, collisions, vectors, mechanics.
Adapted from Francisco Moura's 'Introduction to Python and Matplotlib' lectures.
Each string is shown on the site and executed by make_course.py to make its GIF."""

URM_UAM = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

t = np.linspace(0, 7.2, 120)
x_urm = 3.0 * t                  # uniform motion: v = 3 m/s
x_uam = 0.5 * 1.0 * t**2         # uniformly accelerated: a = 1 m/s^2

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.6),
                               gridspec_kw={'width_ratios': [1.4, 1]})

# left panel: the motion itself
ax1.set_xlim(0, 30)
ax1.set_ylim(-1, 1)
ax1.set_yticks([])
ax1.set_xlabel('x (m)')
ax1.set_title('What you see')
ax1.axhline(-0.5, color='grey', lw=2)                       # the track
ball_urm, = ax1.plot([], [], 'o', color='tab:blue', ms=14, label='constant v')
ball_uam, = ax1.plot([], [], 's', color='tab:red', ms=14, label='constant a')
ax1.legend(loc='upper left', fontsize=8)
clock = ax1.text(0.98, 0.85, '', transform=ax1.transAxes, ha='right')

# right panel: the model, x against t, with markers riding the curves
ax2.plot(t, x_urm, color='tab:blue', alpha=0.3)
ax2.plot(t, x_uam, color='tab:red', alpha=0.3)
dot_urm, = ax2.plot([], [], 'o', color='tab:blue')
dot_uam, = ax2.plot([], [], 's', color='tab:red')
ax2.set_xlim(0, 7.5)
ax2.set_ylim(0, 30)
ax2.set_xlabel('t (s)')
ax2.set_ylabel('x (m)')
ax2.set_title('What the equations say')
ax2.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    ball_urm.set_data([x_urm[i]], [0.2])
    ball_uam.set_data([x_uam[i]], [-0.2])
    dot_urm.set_data([t[i]], [x_urm[i]])
    dot_uam.set_data([t[i]], [x_uam[i]])
    clock.set_text(f't = {t[i]:.1f} s')
    return ball_urm, ball_uam, dot_urm, dot_uam, clock

anim = FuncAnimation(fig, update, frames=len(t), interval=50, blit=True)
anim.save('urm_vs_uam.gif', writer=PillowWriter(fps=20), dpi=80)
'''

FREEFALL = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

g = 9.81
t = np.linspace(0, 5, 100)
y = 0.5 * g * t**2

fig, ax = plt.subplots()
line, = ax.plot([], [], 'r', lw=2)
ax.set_xlim(0, 5)
ax.set_ylim(0, y.max())
ax.set_xlabel('Time (s)')
ax.set_ylabel('Distance fallen (m)')

def update(frame):
    line.set_data(t[:frame], y[:frame])     # reveal the curve up to this frame
    return line,

anim = FuncAnimation(fig, update, frames=len(t), interval=50, blit=True)
plt.show()
'''

COLLISIONS_1D = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

def simulate(m1, m2, x1, x2, v1, v2, elastic=True, radius=0.5, dt=0.02, steps=300):
    """Step two blocks along a line. Returns positions and velocities, shape (steps, 2)."""
    X, V = np.zeros((steps, 2)), np.zeros((steps, 2))
    stuck = False
    for n in range(steps):
        X[n], V[n] = (x1, x2), (v1, v2)
        x1 += v1 * dt
        x2 += v2 * dt
        touching = abs(x2 - x1) <= 2 * radius
        if touching and v1 > v2 and not stuck:          # in contact AND approaching
            if elastic:      # momentum and kinetic energy both conserved
                v1, v2 = (((m1 - m2) * v1 + 2 * m2 * v2) / (m1 + m2),
                          (2 * m1 * v1 + (m2 - m1) * v2) / (m1 + m2))
            else:            # perfectly inelastic: only momentum conserved
                v1 = v2 = (m1 * v1 + m2 * v2) / (m1 + m2)
                stuck = True
    return X, V

m1, m2 = 2.0, 1.0
runs = {'Elastic': simulate(m1, m2, 1.0, 12.0, 2.0, -1.0, elastic=True),
        'Perfectly inelastic': simulate(m1, m2, 1.0, 12.0, 2.0, -1.0, elastic=False)}

fig, axes = plt.subplots(2, 1, figsize=(8, 3.4))
artists = []
for ax, title in zip(axes, runs):
    ax.set_xlim(0, 18)
    ax.set_ylim(-0.8, 1.0)
    ax.axis('off')
    ax.plot([0, 18], [-0.55, -0.55], '-', color='grey', lw=2)
    ax.set_title(title, fontsize=10, loc='left')
    b1, = ax.plot([], [], 's', color='tab:red', ms=20)     # m1 = 2 kg
    b2, = ax.plot([], [], 's', color='tab:blue', ms=14)    # m2 = 1 kg
    info = ax.text(18, 0.75, '', ha='right', fontsize=9, family='monospace')
    artists.append((b1, b2, info))
fig.tight_layout()

def update(n):
    changed = []
    for (b1, b2, info), (X, V) in zip(artists, runs.values()):
        b1.set_data([X[n, 0]], [-0.1])
        b2.set_data([X[n, 1]], [-0.2])
        p = m1 * V[n, 0] + m2 * V[n, 1]
        K = 0.5 * m1 * V[n, 0]**2 + 0.5 * m2 * V[n, 1]**2
        info.set_text(f'p = {p:+.2f} kg m/s   K = {K:.2f} J')
        changed += [b1, b2, info]
    return changed

anim = FuncAnimation(fig, update, frames=range(0, 300, 2), interval=40, blit=True)
anim.save('collisions_1d.gif', writer=PillowWriter(fps=25), dpi=80)
'''

BILLIARD = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle

m = np.array([2.0, 1.0])                     # masses
R, box = 0.5, 10.0                           # ball radius, box size
pos = np.array([[2.0, 3.0], [8.0, 7.0]])     # one row per ball
vel = np.array([[3.5, 2.0], [-3.0, -1.5]])
dt, steps = 0.02, 400

traj = np.zeros((steps, 2, 2))
for n in range(steps):
    traj[n] = pos
    pos = pos + vel * dt
    # walls: point the normal velocity component back into the box
    vel[pos[:, 0] < R, 0] = np.abs(vel[pos[:, 0] < R, 0])
    vel[pos[:, 0] > box - R, 0] = -np.abs(vel[pos[:, 0] > box - R, 0])
    vel[pos[:, 1] < R, 1] = np.abs(vel[pos[:, 1] < R, 1])
    vel[pos[:, 1] > box - R, 1] = -np.abs(vel[pos[:, 1] > box - R, 1])
    # ball-ball: an impulse J along the line joining the centres
    d = pos[0] - pos[1]
    dist = np.linalg.norm(d)
    if dist <= 2 * R:
        n_hat = d / dist
        v_rel_n = np.dot(vel[0] - vel[1], n_hat)
        if v_rel_n < 0:                                  # approaching
            J = 2 * v_rel_n * m[0] * m[1] / (m[0] + m[1])
            vel[0] -= J / m[0] * n_hat
            vel[1] += J / m[1] * n_hat

fig, ax = plt.subplots(figsize=(4.6, 4.6))
ax.set_xlim(0, box)
ax.set_ylim(0, box)
ax.set_aspect('equal')
ax.set_xticks([]); ax.set_yticks([])
balls = [ax.add_patch(Circle(traj[0, k], R, color=c, zorder=3))
         for k, c in enumerate(['tab:red', 'tab:blue'])]
trails = [ax.plot([], [], color=c, lw=1, alpha=0.5)[0] for c in ['tab:red', 'tab:blue']]
fig.tight_layout()

def update(n):
    for k in range(2):
        balls[k].set_center(traj[n, k])
        start = max(0, n - 40)                           # last 40 positions
        trails[k].set_data(traj[start:n + 1, k, 0], traj[start:n + 1, k, 1])
    return balls + trails

anim = FuncAnimation(fig, update, frames=range(0, steps, 2), interval=40, blit=True)
anim.save('billiard_2d.gif', writer=PillowWriter(fps=25), dpi=72)
'''

BOUNCE = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

g, e = 9.81, 0.8                   # gravity, coefficient of restitution
h0, R = 10.0, 0.3                  # drop height of the ball's bottom, radius
dt, t_max = 0.002, 14.0

# --- simulate (Euler-Cromer: new velocity first, then position) ---
t = np.arange(0, t_max, dt)
y = np.zeros_like(t)
yn, vn = h0, 0.0
for i in range(len(t)):
    y[i] = yn
    vn -= g * dt
    yn += vn * dt
    if yn <= 0:                    # hit the ground: reverse and damp
        yn = 0.0
        vn = -e * vn
        if abs(vn) < 0.05:         # too slow to bounce: it has come to rest
            vn = 0.0
T_stop = np.sqrt(2 * h0 / g) * (1 + e) / (1 - e)   # sum of the geometric series

frames = range(0, len(t), 35)                      # every 0.07 s
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.8),
                               gridspec_kw={'width_ratios': [1, 3]})
ax1.set_xlim(-1, 1); ax1.set_ylim(0, 11)
ax1.set_xticks([]); ax1.set_ylabel('height (m)')
ax1.axhline(0, color='grey', lw=3)
ball, = ax1.plot([], [], 'o', color='tab:green', ms=14)

ax2.set_xlim(0, t_max); ax2.set_ylim(0, 11)
ax2.set_xlabel('t (s)')
ax2.axvline(T_stop, color='grey', ls='--', lw=1)
ax2.text(T_stop - 0.2, 9.5, f'theory: stops at {T_stop:.1f} s', ha='right', fontsize=9, color='grey')
trace, = ax2.plot([], [], color='tab:green', lw=1.5)
ax2.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    ball.set_data([0], [y[i] + R])
    trace.set_data(t[:i + 1], y[:i + 1])
    return ball, trace

anim = FuncAnimation(fig, update, frames=frames, interval=40, blit=True)
anim.save('bouncing_ball.gif', writer=PillowWriter(fps=25), dpi=72)
'''

QUIVER_ROTATE = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle
from matplotlib.transforms import Affine2D

R, omega = 3.0, 0.8                          # track radius (m), angular speed (rad/s)
t = np.linspace(0, 2 * np.pi / omega, 120, endpoint=False)
phi = omega * t
x, y = R * np.cos(phi), R * np.sin(phi)
vx, vy = -R * omega * np.sin(phi), R * omega * np.cos(phi)     # tangent
ax_c, ay_c = -omega**2 * x, -omega**2 * y                       # towards the centre

fig, ax = plt.subplots(figsize=(4.8, 4.8))
ax.set_xlim(-5, 5); ax.set_ylim(-5, 5)
ax.set_aspect('equal')
ax.add_patch(plt.Circle((0, 0), R, fill=False, ls=':', color='grey'))
car = Rectangle((-0.5, -0.25), 1.0, 0.5, color='tab:orange', zorder=3)  # centred on (0,0)
ax.add_patch(car)
v_arrow = ax.quiver(0, 0, 0, 0, color='tab:blue', scale_units='xy', scale=1, zorder=4, label='velocity')
a_arrow = ax.quiver(0, 0, 0, 0, color='tab:red', scale_units='xy', scale=1, zorder=4, label='acceleration')
ax.legend(loc='upper right', fontsize=8)
fig.tight_layout()

def update(i):
    # rotate the car to face along the track, THEN move it there
    car.set_transform(Affine2D().rotate(phi[i] + np.pi / 2).translate(x[i], y[i]) + ax.transData)
    v_arrow.set_offsets([x[i], y[i]])
    v_arrow.set_UVC(vx[i] * 0.8, vy[i] * 0.8)     # 0.8: purely a display scale
    a_arrow.set_offsets([x[i], y[i]])
    a_arrow.set_UVC(ax_c[i] * 1.2, ay_c[i] * 1.2)
    return car, v_arrow, a_arrow

anim = FuncAnimation(fig, update, frames=len(t), interval=50, blit=True)
anim.save('circular_motion_vectors.gif', writer=PillowWriter(fps=20), dpi=72)
'''

PROJECTILE_VECTORS = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

g, v0, theta = 9.8, 25.0, np.deg2rad(45)
t = np.linspace(0, 2 * v0 * np.sin(theta) / g, 100)
x = v0 * np.cos(theta) * t
y = v0 * np.sin(theta) * t - 0.5 * g * t**2
vx = v0 * np.cos(theta) * np.ones_like(t)
vy = v0 * np.sin(theta) - g * t

fig, ax = plt.subplots(figsize=(8, 4))
ax.set_xlim(-3, 68); ax.set_ylim(-4, 24)
ax.set_aspect('equal')
ax.axhline(0, color='grey', lw=2)
trail, = ax.plot([], [], 'k--', alpha=0.4)
ball, = ax.plot([], [], 'o', color='tab:red', ms=10, zorder=5)

s = 0.35                                    # display scale: arrow length per (m/s)
kw = dict(scale_units='xy', angles='xy', scale=1, width=0.006)
q_vx = ax.quiver(0, 0, 0, 0, color='tab:blue', label=r'$v_x$', **kw)
q_vy = ax.quiver(0, 0, 0, 0, color='tab:purple', label=r'$v_y$', **kw)
q_v = ax.quiver(0, 0, 0, 0, color='goldenrod', label=r'$\vec v$', **kw)
q_g = ax.quiver(0, 0, 0, 0, color='tab:green', label=r'$\vec g$', **kw)
ax.legend(loc='upper right', ncol=4, fontsize=8)
fig.tight_layout()

def update(i):
    trail.set_data(x[:i + 1], y[:i + 1])
    ball.set_data([x[i]], [y[i]])
    for q, (u, v) in zip([q_vx, q_vy, q_v, q_g],
                         [(vx[i], 0), (0, vy[i]), (vx[i], vy[i]), (0, -g)]):
        q.set_offsets([x[i], y[i]])          # where the arrow starts
        q.set_UVC(u * s, v * s)              # its components
    return trail, ball, q_vx, q_vy, q_v, q_g

anim = FuncAnimation(fig, update, frames=len(t), interval=50, blit=True)
anim.save('projectile_vectors.gif', writer=PillowWriter(fps=20), dpi=72)
'''

DRAG = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

g, k = 9.8, 0.5                        # gravity, linear drag coefficient (1/s)
v0, theta = 20.0, np.deg2rad(45)
dt, steps = 0.01, 420

def launch(k):
    """Euler-Cromer with linear drag a = -g y_hat - k v. Stops at the ground."""
    x, y = 0.0, 0.0
    vx, vy = v0 * np.cos(theta), v0 * np.sin(theta)
    out = np.zeros((steps, 3))         # columns: x, y, vy
    for n in range(steps):
        out[n] = x, y, vy
        if y < 0:                      # landed: freeze
            out[n] = out[n - 1]
            continue
        vx += -k * vx * dt
        vy += (-g - k * vy) * dt
        x += vx * dt
        y += vy * dt
    return out

air, vacuum = launch(k), launch(0.0)
t = np.arange(steps) * dt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw={'width_ratios': [1.6, 1]})
ax1.set_xlim(0, 42); ax1.set_ylim(0, 12)
ax1.set_xlabel('x (m)'); ax1.set_ylabel('y (m)')
ax1.grid(True, linestyle='--', alpha=0.4)
b_air, = ax1.plot([], [], 'o', color='tab:red', ms=8, label=f'air, k = {k}')
b_vac, = ax1.plot([], [], 'o', color='tab:blue', ms=8, label='vacuum')
p_air, = ax1.plot([], [], '--', color='tab:red', lw=1)
p_vac, = ax1.plot([], [], '--', color='tab:blue', lw=1)
ax1.legend(loc='upper right', fontsize=8)

ax2.set_xlim(0, t[-1]); ax2.set_ylim(-22, 16)
ax2.axhline(-g / k, color='grey', ls=':', lw=1)
ax2.text(0.2, -g / k + 1, r'$v_{term} = -g/k$', fontsize=9)
ax2.set_xlabel('t (s)'); ax2.set_ylabel(r'$v_y$ (m/s)')
ax2.grid(True, linestyle='--', alpha=0.4)
vy_air, = ax2.plot([], [], color='tab:red')
vy_vac, = ax2.plot([], [], color='tab:blue')
fig.tight_layout()

def update(n):
    b_air.set_data([air[n, 0]], [air[n, 1]]); p_air.set_data(air[:n + 1, 0], air[:n + 1, 1])
    b_vac.set_data([vacuum[n, 0]], [vacuum[n, 1]]); p_vac.set_data(vacuum[:n + 1, 0], vacuum[:n + 1, 1])
    vy_air.set_data(t[:n + 1], air[:n + 1, 2])
    vy_vac.set_data(t[:n + 1], vacuum[:n + 1, 2])
    return b_air, b_vac, p_air, p_vac, vy_air, vy_vac

anim = FuncAnimation(fig, update, frames=range(0, steps, 4), interval=40, blit=True)
anim.save('drag_vs_vacuum.gif', writer=PillowWriter(fps=25), dpi=72)
'''

PENDULUM = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

g, L, m = 9.8, 2.0, 1.0
theta, omega = np.deg2rad(45), 0.0
dt, steps = 0.01, 300

# Euler-Cromer on the FULL equation  theta'' = -(g/L) sin(theta)  (no small-angle approximation)
th, om = np.zeros(steps), np.zeros(steps)
for n in range(steps):
    th[n], om[n] = theta, omega
    omega += -(g / L) * np.sin(theta) * dt
    theta += omega * dt

x, y = L * np.sin(th), -L * np.cos(th)
vx, vy = L * om * np.cos(th), L * om * np.sin(th)       # tangential velocity
T = m * (g * np.cos(th) + (L * om)**2 / L)              # tension = m(g cos + v^2/L)

fig, ax = plt.subplots(figsize=(5, 5))
ax.set_xlim(-2.6, 2.6); ax.set_ylim(-3.6, 0.6)
ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
ax.plot(0, 0, 'o', color='grey')
rod, = ax.plot([], [], '-', color='silver', lw=1)
bob, = ax.plot([], [], 'o', color='gold', ms=14, zorder=5)
kw = dict(scale_units='xy', angles='xy', scale=1, width=0.008, zorder=4)
q_v = ax.quiver(0, 0, 0, 0, color='tab:blue', label='velocity', **kw)
q_W = ax.quiver(0, 0, 0, 0, color='tab:green', label='weight', **kw)
q_T = ax.quiver(0, 0, 0, 0, color='tab:red', label='tension', **kw)
q_Wt = ax.quiver(0, 0, 0, 0, color='tab:green', alpha=0.4, label='weight, tangential', **kw)
ax.legend(loc='lower center', ncol=2, fontsize=8, frameon=False)
fig.tight_layout()

s_F, s_v = 0.08, 0.25                   # display scales for forces and velocity
def update(n):
    rod.set_data([0, x[n]], [0, y[n]])
    bob.set_data([x[n]], [y[n]])
    r_hat = np.array([x[n], y[n]]) / L              # points from pivot to bob
    t_hat = np.array([np.cos(th[n]), np.sin(th[n])])  # direction of increasing theta
    W_t = -m * g * np.sin(th[n]) * t_hat           # tangential part of the weight
    for q, vec in [(q_v, s_v * np.array([vx[n], vy[n]])),
                   (q_W, s_F * np.array([0, -m * g])),
                   (q_T, -s_F * T[n] * r_hat),
                   (q_Wt, s_F * W_t)]:
        q.set_offsets([x[n], y[n]])
        q.set_UVC(*vec)
    return rod, bob, q_v, q_W, q_T, q_Wt

anim = FuncAnimation(fig, update, frames=range(0, steps, 2), interval=40, blit=True)
anim.save('pendulum_forces.gif', writer=PillowWriter(fps=25), dpi=72)
'''

RESONANCE = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

g, L, m, F0 = 9.8, 2.0, 1.0, 0.2
dt, t_max = 0.02, 30.0
t = np.arange(0, t_max, dt)
omega0 = np.sqrt(g / L)

def driven(Omega):
    """Euler-Cromer: alpha = -(g/L) sin(theta) + F0/(mL) cos(Omega t)."""
    theta, omega = np.deg2rad(2), 0.0
    out = np.zeros_like(t)
    for n, tn in enumerate(t):
        out[n] = theta
        alpha = -(g / L) * np.sin(theta) + F0 / (m * L) * np.cos(Omega * tn)
        omega += alpha * dt
        theta += omega * dt
    return out

cases = {r'$\Omega = \omega_0$ (resonance)': driven(omega0),
         r'$\Omega = 2\omega_0$ (off resonance)': driven(2 * omega0)}
colours = ['tab:red', 'tab:blue']

fig = plt.figure(figsize=(9, 5.4))
gs = fig.add_gridspec(2, 2, height_ratios=[1.3, 1])
ax_tr = fig.add_subplot(gs[1, :])
ax_tr.set_xlim(0, t_max); ax_tr.set_ylim(-45, 45)
ax_tr.set_xlabel('t (s)'); ax_tr.set_ylabel(r'$\theta$ (deg)')
ax_tr.grid(True, linestyle='--', alpha=0.4)

pend = []
for k, (label, th) in enumerate(cases.items()):
    ax = fig.add_subplot(gs[0, k])
    ax.set_xlim(-2.3, 2.3); ax.set_ylim(-2.4, 0.3)
    ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(label, fontsize=10)
    ax.plot(0, 0, 'o', color='grey')
    rod, = ax.plot([], [], '-', color='silver', lw=1)
    bob, = ax.plot([], [], 'o', color=colours[k], ms=12)
    trace, = ax_tr.plot([], [], color=colours[k], lw=1)
    pend.append((rod, bob, trace, th))
fig.tight_layout()

def update(n):
    out = []
    for rod, bob, trace, th in pend:
        x, y = L * np.sin(th[n]), -L * np.cos(th[n])
        rod.set_data([0, x], [0, y])
        bob.set_data([x], [y])
        trace.set_data(t[:n + 1], np.degrees(th[:n + 1]))
        out += [rod, bob, trace]
    return out

anim = FuncAnimation(fig, update, frames=range(0, len(t), 8), interval=40, blit=True)
anim.save('driven_pendulum_resonance.gif', writer=PillowWriter(fps=25), dpi=72)
'''

INCLINE = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle
from matplotlib.transforms import Affine2D

g, m, mu_k = 9.8, 2.0, 0.2
theta = np.deg2rad(30)

# forces and acceleration along the slope
P = m * g
N = P * np.cos(theta)
F_fr = mu_k * N
a = g * (np.sin(theta) - mu_k * np.cos(theta))

base = 10.0
height = base * np.tan(theta)
length = base / np.cos(theta)
t = np.linspace(0, np.sqrt(2 * length / a), 90)
s = 0.5 * a * t**2                                        # distance down the slope
lift = 0.42                                               # half the block height
x = s * np.cos(theta) + lift * np.sin(theta)              # centre of the block,
y = height - s * np.sin(theta) + lift * np.cos(theta)     # sitting ON the slope

fig, ax = plt.subplots(figsize=(7, 4.6))
ax.set_xlim(-1, 11.5); ax.set_ylim(-1.5, 7.5)
ax.set_aspect('equal'); ax.axis('off')
ax.fill([0, 0, base], [0, height, 0], color='grey', alpha=0.3)
ax.plot([0, 0, base, 0], [0, height, 0, 0], '-', color='grey', lw=2)
block = Rectangle((-0.5, -0.4), 1.0, 0.8, color='saddlebrown', zorder=3)
ax.add_patch(block)
k = 0.12                                                  # arrow length per newton
kw = dict(scale_units='xy', angles='xy', scale=1, width=0.006, zorder=4)
q_P = ax.quiver(0, 0, 0, 0, color='goldenrod', label='weight', **kw)
q_N = ax.quiver(0, 0, 0, 0, color='tab:red', label='normal', **kw)
q_f = ax.quiver(0, 0, 0, 0, color='tab:green', label='friction', **kw)
ax.legend(loc='upper right', fontsize=8)
ax.text(5.5, -1.2, rf'$a = g(\sin\theta - \mu_k\cos\theta) = {a:.2f}$ m/s$^2$', ha='center')
fig.tight_layout()

def update(i):
    block.set_transform(Affine2D().rotate(-theta).translate(x[i], y[i]) + ax.transData)
    for q, (u, v) in [(q_P, (0, -P)),
                      (q_N, (N * np.sin(theta), N * np.cos(theta))),
                      (q_f, (-F_fr * np.cos(theta), F_fr * np.sin(theta)))]:
        q.set_offsets([x[i], y[i]])
        q.set_UVC(u * k, v * k)
    return block, q_P, q_N, q_f

anim = FuncAnimation(fig, update, frames=len(t), interval=50, blit=True)
anim.save('inclined_plane.gif', writer=PillowWriter(fps=20), dpi=72)
'''

BOWL = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle
from matplotlib.transforms import Affine2D

g, m, mu_k, R = 9.8, 2.0, 0.06, 5.0
dt, t_max = 0.01, 16.0
t = np.arange(0, t_max, dt)
theta, omega = np.deg2rad(-85), 0.0          # angle from the bottom of the bowl

th, om, Ns = np.zeros_like(t), np.zeros_like(t), np.zeros_like(t)
for n in range(len(t)):
    a_grav = -g * np.sin(theta)                       # tangential gravity
    N = m * g * np.cos(theta) + m * R * omega**2      # normal force (gravity + centripetal)
    th[n], om[n], Ns[n] = theta, omega, N
    if abs(omega) < 1e-2 and abs(a_grav) <= mu_k * g * np.cos(theta):
        omega = 0.0                                   # static friction holds it
        continue
    direction = np.sign(omega) if abs(omega) > 1e-3 else np.sign(a_grav)
    a_fric = -direction * mu_k * N / m                # kinetic friction opposes motion
    omega += (a_grav + a_fric) / R * dt               # Euler-Cromer
    theta += omega * dt

x, y = R * np.sin(th), R - R * np.cos(th)

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={'width_ratios': [1.3, 1]})
ax.set_xlim(-6.2, 6.2); ax.set_ylim(-1.2, 6)
ax.set_aspect('equal'); ax.axis('off')
phi = np.linspace(np.pi, 2 * np.pi, 300)
ax.plot(R * np.cos(phi), R + R * np.sin(phi), '-', color='grey', lw=3)
block = Rectangle((-0.4, 0.0), 0.8, 0.5, color='saddlebrown', zorder=3)
ax.add_patch(block)
kw = dict(scale_units='xy', angles='xy', scale=1, width=0.008, zorder=4)
q_v = ax.quiver(0, 0, 0, 0, color='tab:blue', label='velocity', **kw)
q_N = ax.quiver(0, 0, 0, 0, color='tab:red', label='normal', **kw)
ax.legend(loc='upper center', fontsize=8, ncol=2)

E = 0.5 * m * (R * om)**2 + m * g * y                 # mechanical energy
ax2.set_xlim(0, t_max); ax2.set_ylim(0, E.max() * 1.05)
ax2.set_xlabel('t (s)'); ax2.set_ylabel('mechanical energy (J)')
ax2.grid(True, linestyle='--', alpha=0.4)
e_line, = ax2.plot([], [], color='tab:purple')
fig.tight_layout()

def update(n):
    # block sits on the track, tilted to match the local slope
    block.set_transform(Affine2D().rotate(th[n]).translate(x[n], y[n]) + ax.transData)
    t_hat = np.array([np.cos(th[n]), np.sin(th[n])])
    n_hat = np.array([-np.sin(th[n]), np.cos(th[n])])  # towards the centre
    q_v.set_offsets([x[n], y[n]]); q_v.set_UVC(*(0.25 * R * om[n] * t_hat))
    q_N.set_offsets([x[n], y[n]]); q_N.set_UVC(*(0.025 * Ns[n] * n_hat))
    e_line.set_data(t[:n + 1], E[:n + 1])
    return block, q_v, q_N, e_line

anim = FuncAnimation(fig, update, frames=range(0, len(t), 8), interval=40, blit=True)
anim.save('bowl_friction.gif', writer=PillowWriter(fps=25), dpi=72)
'''

ALL = {
    "urm_vs_uam.gif": URM_UAM,
    "collisions_1d.gif": COLLISIONS_1D,
    "billiard_2d.gif": BILLIARD,
    "bouncing_ball.gif": BOUNCE,
    "circular_motion_vectors.gif": QUIVER_ROTATE,
    "projectile_vectors.gif": PROJECTILE_VECTORS,
    "drag_vs_vacuum.gif": DRAG,
    "pendulum_forces.gif": PENDULUM,
    "driven_pendulum_resonance.gif": RESONANCE,
    "inclined_plane.gif": INCLINE,
    "bowl_friction.gif": BOWL,
}
