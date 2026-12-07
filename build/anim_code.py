"""Source code for each animation lesson. These exact strings are shown on the
page AND executed by make_gifs.py to produce the GIFs, so what you see is what ran."""

WAVE = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

# --- 1. the physics: a travelling wave y(x, t) = A sin(kx - ωt) ---
A = 1.0                      # amplitude (m)
wavelength, period = 2.0, 1.0
k = 2 * np.pi / wavelength   # wavenumber (rad/m)
omega = 2 * np.pi / period   # angular frequency (rad/s)
x = np.linspace(0, 6, 400)

# --- 2. build the figure ONCE, with an empty line to fill in later ---
fig, ax = plt.subplots(figsize=(7, 3.2))
line, = ax.plot([], [], lw=2, color='tab:blue')   # the comma unpacks the list plot() returns
ax.set_xlim(0, 6)
ax.set_ylim(-1.4, 1.4)
ax.set_xlabel('x (m)')
ax.set_ylabel('y (m)')
ax.grid(True, linestyle='--', alpha=0.4)
time_text = ax.text(0.02, 0.88, '', transform=ax.transAxes)   # position in axes fractions
fig.tight_layout()

# --- 3. the update function: matplotlib calls it once per frame ---
fps = 25
def update(frame):
    t = frame / fps                                  # frame number -> time (s)
    line.set_data(x, A * np.sin(k * x - omega * t))  # new y values, same x
    time_text.set_text(f't = {t:.2f} s')
    return line, time_text                           # everything that changed

# --- 4. hand the figure and update function to FuncAnimation ---
anim = FuncAnimation(fig, update, frames=2 * fps, interval=1000 / fps, blit=True)
anim.save('travelling_wave.gif', writer=PillowWriter(fps=fps), dpi=90)
plt.show()
'''

DAMPED = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

# damped torsional oscillation (like the Modulus of Rigidity rods)
theta0, gamma = 30, 0.35          # initial angle (deg), damping rate (1/s)
f0 = 1.2                          # oscillation frequency (Hz)
t = np.linspace(0, 8, 160)        # PRECOMPUTE everything once
theta = theta0 * np.exp(-gamma * t) * np.cos(2 * np.pi * f0 * t)

fig, ax = plt.subplots(figsize=(7, 3.2))
ax.plot(t, theta0 * np.exp(-gamma * t), '--', color='grey', lw=1, label='envelope')
ax.plot(t, -theta0 * np.exp(-gamma * t), '--', color='grey', lw=1)
trace, = ax.plot([], [], color='tab:orange', lw=2, label=r'$\theta(t)$')
dot, = ax.plot([], [], 'o', color='tab:red', ms=8)
ax.set_xlim(0, 8)
ax.set_ylim(-35, 35)
ax.set_xlabel('t (s)')
ax.set_ylabel(r'$\theta$ (deg)')
ax.legend(loc='upper right', framealpha=0.6)
ax.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    trace.set_data(t[:i + 1], theta[:i + 1])   # the curve so far: a "growing" line
    dot.set_data([t[i]], [theta[i]])           # set_data needs sequences, hence [ ]
    return trace, dot

anim = FuncAnimation(fig, update, frames=len(t), interval=50, blit=True)
anim.save('damped_oscillation.gif', writer=PillowWriter(fps=20), dpi=90)
plt.show()
'''

STANDING = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

k, omega = 2 * np.pi / 2.0, 2 * np.pi    # wavelength 2 m, period 1 s
x = np.linspace(0, 6, 400)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 4.6), sharex=True)
right, = ax1.plot([], [], color='tab:blue', lw=1.8, label='moving right')
left,  = ax1.plot([], [], color='tab:green', lw=1.8, label='moving left')
total, = ax2.plot([], [], color='tab:purple', lw=2.2, label='sum')
nodes = np.arange(0, 6.01, 1.0)              # sin(kx) = 0 every half wavelength
ax2.plot(nodes, np.zeros_like(nodes), 'o', color='grey', ms=5, label='nodes')

for ax, lim in ((ax1, 1.3), (ax2, 2.4)):
    ax.set_ylim(-lim, lim)
    ax.grid(True, linestyle='--', alpha=0.4)
    ax.legend(loc='upper right', fontsize=8, ncol=2, framealpha=0.7)
ax1.set_xlim(0, 6)
ax1.set_ylabel('y (m)')
ax2.set_ylabel('y (m)')
ax2.set_xlabel('x (m)')
fig.tight_layout()

fps = 25
def update(frame):
    t = frame / fps
    y1 = np.sin(k * x - omega * t)
    y2 = np.sin(k * x + omega * t)
    right.set_data(x, y1)
    left.set_data(x, y2)
    total.set_data(x, y1 + y2)        # = 2 sin(kx) cos(ωt): a standing wave
    return right, left, total

anim = FuncAnimation(fig, update, frames=fps, interval=1000 / fps, blit=True)
anim.save('standing_wave.gif', writer=PillowWriter(fps=fps), dpi=90)
plt.show()
'''

HEAT = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

# 1D heat equation with lateral losses, like the Newton's cooling rod:
#   dT/dt = D d2T/dz2 - h (T - T_R)
L_rod, nz = 0.8, 81                    # rod length (m), grid points
z = np.linspace(0, L_rod, nz)
dz = z[1] - z[0]
D = 1e-4                               # thermal diffusivity (m^2/s), roughly aluminium
beta = 2.8                             # decay constant from the lab (1/m)
h = D * beta**2                        # loss rate that gives that beta
T_R, T_L = 20.2, 114.0                 # room and oven temperatures (C)
dt = 0.4 * dz**2 / D                   # stable time step for this simple method

# --- run the simulation first and keep snapshots (fast to animate later) ---
T = np.full(nz, T_R)
snapshots, times = [], []
steps_per_frame = int(60 / dt)         # one frame per simulated minute
for frame in range(76):                # 75 minutes, like the real run
    snapshots.append(T.copy())
    times.append(frame)
    for _ in range(steps_per_frame):
        lap = np.zeros_like(T)
        lap[1:-1] = (T[2:] - 2 * T[1:-1] + T[:-2]) / dz**2
        T = T + dt * (D * lap - h * (T - T_R))
        T[0] = T_L                     # heated end held at oven temperature
        T[-1] = T[-2]                  # far end insulated

# --- figure: the rod as a coloured strip + the temperature profile ---
fig, (ax_rod, ax) = plt.subplots(2, 1, figsize=(7, 4.6),
                                 gridspec_kw={'height_ratios': [1, 4]})
img = ax_rod.imshow(snapshots[0][None, :], aspect='auto', cmap='inferno',
                    vmin=T_R, vmax=T_L, extent=[0, L_rod, 0, 1])
ax_rod.set_yticks([])
ax_rod.set_xticks([])
ax_rod.set_title('Aluminium rod, oven at z = 0')

tc = np.linspace(0.05, 0.8, 16)                      # 16 thermocouple positions
ax.plot(z, T_R + (T_L - T_R) * np.exp(-beta * z), '--', color='grey',
        label=r'exponential model, $\beta = 2.8$ m$^{-1}$')
profile, = ax.plot([], [], color='tab:red', lw=2, label='simulation')
dots = ax.scatter(tc, np.interp(tc, z, snapshots[0]), s=18, color='grey',
                  zorder=3, label='thermocouples')
label = ax.text(0.98, 0.9, '', transform=ax.transAxes, ha='right')
ax.set_xlim(0, L_rod)
ax.set_ylim(15, 120)
ax.set_xlabel('z (m)')
ax.set_ylabel('T (°C)')
ax.legend(loc='center right', fontsize=8, framealpha=0.7)
ax.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    T_now = snapshots[i]
    img.set_data(T_now[None, :])                     # imshow wants a 2D array
    profile.set_data(z, T_now)
    dots.set_offsets(np.column_stack([tc, np.interp(tc, z, T_now)]))  # scatter: (N, 2)
    label.set_text(f't = {times[i]} min')
    return img, profile, dots, label

anim = FuncAnimation(fig, update, frames=len(snapshots), interval=80, blit=True)
anim.save('heated_rod.gif', writer=PillowWriter(fps=12), dpi=90)
plt.show()
'''

DIFFRACTION = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

def wavelength_to_rgb(wl):
    """Rough colour of visible light; wl in nm (380-750)."""
    if wl < 440:   r, g, b = (440 - wl) / 60, 0, 1
    elif wl < 490: r, g, b = 0, (wl - 440) / 50, 1
    elif wl < 510: r, g, b = 0, 1, (510 - wl) / 20
    elif wl < 580: r, g, b = (wl - 510) / 70, 1, 0
    elif wl < 645: r, g, b = 1, (645 - wl) / 65, 0
    else:          r, g, b = 1, 0, 0
    return np.clip([r, g, b], 0, 1)

# Fraunhofer double slit: I = cos^2(pi d y / lam L) * sinc^2(w y / lam L)
w, d, L = 0.1e-3, 0.4e-3, 1.0           # slit width, separation, screen distance (m)
y = np.linspace(-15e-3, 15e-3, 900)      # positions on the screen (m)

def intensity(lam):
    s = y / L                            # small angles: sin(theta) ~ y/L
    return np.cos(np.pi * d * s / lam)**2 * np.sinc(w * s / lam)**2
    # note: np.sinc(x) = sin(pi x)/(pi x), so no extra pi inside

# sweep 400 -> 700 -> 400 nm so the GIF loops smoothly
lams = np.concatenate([np.linspace(400, 700, 45), np.linspace(700, 400, 45)])

fig, (ax_scr, ax) = plt.subplots(2, 1, figsize=(7, 4.4), sharex=True,
                                 gridspec_kw={'height_ratios': [1, 3]})
screen = ax_scr.imshow(np.zeros((20, len(y), 3)), aspect='auto',
                       extent=[y[0] * 1e3, y[-1] * 1e3, 0, 1])
ax_scr.set_yticks([])
ax_scr.set_title('What the screen looks like')
curve, = ax.plot([], [], lw=2)
envelope, = ax.plot([], [], '--', color='grey', lw=1, label='single-slit envelope')
title = ax.text(0.02, 0.88, '', transform=ax.transAxes)
ax.set_xlim(y[0] * 1e3, y[-1] * 1e3)
ax.set_ylim(0, 1.08)
ax.set_xlabel('position on screen (mm)')
ax.set_ylabel(r'$I/I_0$')
ax.legend(loc='upper right', fontsize=8)
ax.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    lam = lams[i] * 1e-9
    I = intensity(lam)
    rgb = wavelength_to_rgb(lams[i])
    screen.set_data(np.tile(I[None, :, None] * rgb, (20, 1, 1)))  # (rows, cols, RGB)
    curve.set_data(y * 1e3, I)
    curve.set_color(rgb * 0.85)                    # darken a bit so yellow is visible
    envelope.set_data(y * 1e3, np.sinc(w * y / L / lam)**2)
    title.set_text(fr'$\lambda$ = {lams[i]:.0f} nm')
    return screen, curve, envelope, title

anim = FuncAnimation(fig, update, frames=len(lams), interval=60, blit=True)
anim.save('double_slit_sweep.gif', writer=PillowWriter(fps=16), dpi=80)
plt.show()
'''

ORBIT = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle, Wedge

# Toy model of a tidally locked planet seen from Earth (Earth is far below the plot).
# Phase angle alpha: angle star-planet-observer. Visible lit fraction = (1 + cos alpha) / 2
phi = np.linspace(-np.pi / 2, 3 * np.pi / 2, 160, endpoint=False)  # start at transit
orb_phase = (phi + np.pi / 2) / (2 * np.pi)                        # 0 = transit, 0.5 = eclipse
lit = (1 + np.sin(phi)) / 2
behind_star = (np.abs(np.cos(phi)) < 0.12) & (np.sin(phi) > 0)
flux = np.where(behind_star, 0, lit)                # secondary eclipse: planet hidden

fig, (ax_o, ax_p) = plt.subplots(1, 2, figsize=(8, 3.6),
                                 gridspec_kw={'width_ratios': [1, 1.4]})
# left: the orbit, viewed from above
ax_o.set_aspect('equal')
ax_o.set_xlim(-1.5, 1.5)
ax_o.set_ylim(-1.7, 1.4)
ax_o.axis('off')
ax_o.add_patch(Circle((0, 0), 0.22, color='#f2b43c'))
ax_o.add_patch(Circle((0, 0), 1, fill=False, ls=':', color='grey'))
ax_o.annotate('to observer', xy=(0, -1.65), xytext=(0, -1.25), ha='center',
              fontsize=8, arrowprops=dict(arrowstyle='->', color='grey'))
night = Circle((0, -1), 0.13, color='#1d2a4d', zorder=3)
day = Wedge((0, -1), 0.13, 0, 180, color='#f0cf86', zorder=4)
ax_o.add_patch(night)
ax_o.add_patch(day)

# right: the phase curve being drawn
curve, = ax_p.plot([], [], color='tab:orange', lw=2)
now, = ax_p.plot([], [], 'o', color='tab:red')
ax_p.set_xlim(0, 1)
ax_p.set_ylim(-0.05, 1.1)
ax_p.set_xlabel('orbital phase')
ax_p.set_ylabel('visible day-side fraction')
ax_p.axvline(0.5, color='grey', ls='--', lw=0.8)
ax_p.text(0.51, 0.05, 'secondary\neclipse', fontsize=7, color='grey')
ax_p.grid(True, linestyle='--', alpha=0.4)
fig.tight_layout()

def update(i):
    px, py = np.cos(phi[i]), np.sin(phi[i])
    to_star = np.degrees(np.arctan2(-py, -px))       # day side always faces the star
    for patch in (night, day):
        patch.set_center((px, py))
    day.set_theta1(to_star - 90)
    day.set_theta2(to_star + 90)
    hidden = behind_star[i]
    night.set_alpha(0.15 if hidden else 1)
    day.set_alpha(0.15 if hidden else 1)
    curve.set_data(orb_phase[:i + 1], flux[:i + 1])
    now.set_data([orb_phase[i]], [flux[i]])
    return night, day, curve, now

anim = FuncAnimation(fig, update, frames=len(phi), interval=40, blit=True)
anim.save('tidally_locked_phase_curve.gif', writer=PillowWriter(fps=25), dpi=90)
plt.show()
'''

NMR = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

# Magnetisation after a 90-degree pulse: precesses about B0 (z axis) while
# relaxing, the xy part decays with T2 and the z part recovers with T1.
M0, T1, T2 = 1.0, 3.0, 1.0            # arbitrary units; T2 < T1 as in the oils
f_L = 1.5                             # (slowed-down) Larmor frequency
t = np.linspace(0, 6, 120)
Mx = M0 * np.exp(-t / T2) * np.cos(2 * np.pi * f_L * t)
My = M0 * np.exp(-t / T2) * np.sin(2 * np.pi * f_L * t)
Mz = M0 * (1 - np.exp(-t / T1))

fig = plt.figure(figsize=(5.5, 4.6))
ax = fig.add_subplot(projection='3d')
ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(0, 1.05)
ax.set_xlabel('$M_x$'); ax.set_ylabel('$M_y$'); ax.set_zlabel('$M_z$')
ax.plot([0, 0], [0, 0], [0, 1.05], color='grey', lw=1, ls='--')   # B0 direction
arrow, = ax.plot([], [], [], color='tab:red', lw=3)
tip, = ax.plot([], [], [], 'o', color='tab:red', ms=6)
trail, = ax.plot([], [], [], color='tab:blue', lw=1, alpha=0.7)
info = ax.text2D(0.02, 0.95, '', transform=ax.transAxes)

def update(i):
    arrow.set_data_3d([0, Mx[i]], [0, My[i]], [0, Mz[i]])   # 3D lines use set_data_3d
    tip.set_data_3d([Mx[i]], [My[i]], [Mz[i]])
    trail.set_data_3d(Mx[:i + 1], My[:i + 1], Mz[:i + 1])
    info.set_text(f't = {t[i]:.2f}   |M_xy| = {np.hypot(Mx[i], My[i]):.2f}   M_z = {Mz[i]:.2f}')
    ax.view_init(elev=22, azim=-60 + 0.6 * i)              # slowly orbit the camera
    return arrow, tip, trail, info

# blit=False: 3D axes and a moving camera redraw everything anyway
anim = FuncAnimation(fig, update, frames=len(t), interval=50, blit=False)
anim.save('nmr_precession.gif', writer=PillowWriter(fps=20), dpi=72)
plt.show()
'''

JUPYTER = r'''
# Option A: an interactive player right in the notebook (no extra installs)
from IPython.display import HTML
HTML(anim.to_jshtml())        # play / pause / step / loop controls

# Option B: an embedded video (needs ffmpeg installed)
HTML(anim.to_html5_video())

# Either way, close the figure afterwards or Jupyter also shows a
# stray static copy of the first frame underneath:
plt.close(fig)
'''

JUPYTER_LIVE = r'''
%matplotlib widget        # needs: pip install ipympl   (works in Jupyter Lab and VS Code)
# or
%matplotlib qt            # opens a separate window that plays live
# go back to normal static plots with:
%matplotlib inline
'''

SAVING = r'''
from matplotlib.animation import PillowWriter, FFMpegWriter

# GIF: works everywhere (slides, websites, Teams), bigger files, 256 colours
anim.save('wave.gif', writer=PillowWriter(fps=25), dpi=100)

# MP4: small and sharp, best for PowerPoint; needs ffmpeg
#   macOS:  brew install ffmpeg      conda: conda install -c conda-forge ffmpeg
anim.save('wave.mp4', writer=FFMpegWriter(fps=30, bitrate=1800), dpi=200)

# Save one particular frame as a still image for a report figure
update(40)
fig.savefig('wave_frame40.pdf')
'''

ARTIST = r'''
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import ArtistAnimation

x = np.linspace(0, 2 * np.pi, 200)
fig, ax = plt.subplots()
frames = []
for n in range(1, 30):
    # draw every frame up front; each frame is a LIST of artists
    line, = ax.plot(x, np.sin(n * x / 5), color='tab:blue')
    label = ax.text(0.05, 0.9, f'n = {n}', transform=ax.transAxes)
    frames.append([line, label])

anim = ArtistAnimation(fig, frames, interval=100, blit=True)
'''

INIT = r'''
def init():
    """Runs once before the first frame (and when the animation loops):
    a clean starting state. Mostly useful together with blit=True."""
    line.set_data([], [])
    time_text.set_text('')
    return line, time_text

anim = FuncAnimation(fig, update, frames=200, init_func=init,
                     interval=40, blit=True, repeat=True)
'''

FRAMES = r'''
# frames can be...
FuncAnimation(fig, update, frames=100)                  # 0, 1, ..., 99 passed to update
FuncAnimation(fig, update, frames=np.linspace(0, 2, 50))  # the values themselves (e.g. times)
FuncAnimation(fig, update, frames=zip(times, temps))    # anything iterable, e.g. tuples

def update(frame):           # with the zip version, frame is a (time, temp) tuple
    t, T = frame
    ...
'''

LIVE_DATA = r'''
# Replay a measured data set as if it were being recorded (e.g. 16 thermocouples)
df = uni_df['°C']                       # rows = minutes, columns = thermocouples
z = np.linspace(0.05, 0.8, 16)

fig, ax = plt.subplots()
line, = ax.plot([], [], 'o-')
ax.set_xlim(0, 0.85)
ax.set_ylim(df.values.min() - 2, df.values.max() + 2)
ax.set_xlabel('z (m)')
ax.set_ylabel('T (°C)')
stamp = ax.text(0.7, 0.9, '', transform=ax.transAxes)

def update(i):
    line.set_data(z, df.iloc[i].values)
    stamp.set_text(f'{df.index[i]:.0f} min')
    return line, stamp

anim = FuncAnimation(fig, update, frames=len(df), interval=100, blit=True)
'''

ALL = {
    "travelling_wave.gif": WAVE,
    "damped_oscillation.gif": DAMPED,
    "standing_wave.gif": STANDING,
    "heated_rod.gif": HEAT,
    "double_slit_sweep.gif": DIFFRACTION,
    "tidally_locked_phase_curve.gif": ORBIT,
    "nmr_precession.gif": NMR,
}
