"""Medical physics primer: runnable examples (NumPy/SciPy/scikit-image/matplotlib)."""

ATTENUATION = r'''
import numpy as np
import matplotlib.pyplot as plt

r_e = 2.818e-13                     # classical electron radius (cm)
mec2 = 0.511                        # electron rest energy (MeV)

def sigma_KN(E):
    """Total Klein-Nishina cross-section per electron (cm^2) for photon energy E in MeV."""
    k = E / mec2
    return 2 * np.pi * r_e**2 * ((1 + k) / k**2 * (2 * (1 + k) / (1 + 2 * k) - np.log(1 + 2 * k) / k)
                                 + np.log(1 + 2 * k) / (2 * k) - (1 + 3 * k) / (1 + 2 * k)**2)

E = np.logspace(-2, 1.3, 300)                       # 10 keV to 20 MeV
electrons_per_gram = 6.022e23 * 10 / 18.015         # water: 10 electrons per H2O molecule
mu_rho_compton = sigma_KN(E) * electrons_per_gram   # mass attenuation from Compton alone (cm^2/g)
print(f'Compton mu/rho of water at 1 MeV: {sigma_KN(1.0) * electrons_per_gram:.4f} cm^2/g')
print(f'Thomson limit: {8 * np.pi / 3 * r_e**2 * 1e24:.3f} barn; KN at 1 MeV: {sigma_KN(1.0) * 1e24:.3f} barn')

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2))
ax1.loglog(E, mu_rho_compton, lw=2)
ax1.axhline(8 * np.pi / 3 * r_e**2 * electrons_per_gram, ls=':', color='grey')
ax1.text(0.012, 0.24, 'Thomson limit', color='grey', fontsize=9)
ax1.set_xlabel('photon energy (MeV)'); ax1.set_ylabel(r'$\mu/\rho$ (cm$^2$/g)')
ax1.set_title('Compton (Klein-Nishina) attenuation in water')

# Beer-Lambert: I/I0 = exp(-mu x), half-value layer HVL = ln2 / mu
x = np.linspace(0, 30, 300)
for E0 in (0.1, 1.0, 6.0):
    mu = sigma_KN(E0) * electrons_per_gram * 1.0         # rho = 1 g/cm^3
    ax2.plot(x, np.exp(-mu * x), label=f'{E0:g} MeV: HVL = {np.log(2) / mu:.1f} cm (Compton only)')
ax2.set_xlabel('depth in water (cm)'); ax2.set_ylabel(r'$I/I_0$'); ax2.legend(fontsize=8)
ax2.set_title('Beer-Lambert attenuation')
for a in (ax1, ax2):
    a.grid(True, which='both', linestyle='--')
fig.tight_layout()
fig.savefig('attenuation.png', dpi=110)
'''

DEPTH_DOSE = r'''
import numpy as np
import matplotlib.pyplot as plt

z = np.linspace(0, 30, 2400)                 # depth in water (cm)
dz = z[1] - z[0]

# ---------- protons: Bragg-Kleeman range-energy rule R = alpha E^p (water) ----------
alpha, p = 0.0022, 1.77                      # cm MeV^-p, dimensionless (Bortfeld 1997)
def proton_dose(E0):
    R0 = alpha * E0**p
    d = np.zeros_like(z)
    inside = z < R0
    d[inside] = (R0 - z[inside])**(1 / p - 1) / (p * alpha**(1 / p))   # stopping power -dE/dz
    sigma = 0.012 * R0**0.935                                         # range straggling (cm)
    kernel = np.exp(-0.5 * (np.arange(-300, 301) * dz / sigma)**2)
    d = np.convolve(d, kernel / kernel.sum(), mode='same')
    return d, R0

# ---------- photons: build-up then exponential fall-off (simple model of a 6 MV beam) ----------
mu_eff, d_build = 0.046, 1.5                  # 1/cm, cm
photon = (1 - np.exp(-3 * z / d_build)) * np.exp(-mu_eff * z)

fig, ax = plt.subplots(figsize=(10, 4.4))
ax.plot(z, photon / photon.max() * 100, lw=2, label='photons (6 MV-like)')
for E0 in (100, 150, 200):
    d, R0 = proton_dose(E0)
    ax.plot(z, d / d.max() * 100, lw=2, label=f'protons {E0} MeV (range {R0:.1f} cm)')
ax.set_xlabel('depth in water (cm)'); ax.set_ylabel('relative dose (%)')
ax.set_title('Depth-dose: protons stop at a Bragg peak, photons do not (simplified models)')
ax.legend(fontsize=8); ax.grid(True, linestyle='--'); ax.set_ylim(0, 105)
fig.tight_layout()
fig.savefig('depth_dose.png', dpi=110)
'''

LQ = r'''
import numpy as np
import matplotlib.pyplot as plt

D = np.linspace(0, 10, 300)                       # single dose (Gy)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2))
for alpha, beta, name in ((0.3, 0.03, r'tumour-like, $\alpha/\beta$ = 10 Gy'),
                          (0.15, 0.05, r'late-responding tissue, $\alpha/\beta$ = 3 Gy')):
    ax1.semilogy(D, np.exp(-alpha * D - beta * D**2), lw=2, label=name)
ax1.set_xlabel('dose (Gy)'); ax1.set_ylabel('surviving fraction S'); ax1.set_ylim(1e-4, 1.1)
ax1.set_title(r'Linear-quadratic model  $S = e^{-\alpha D - \beta D^2}$'); ax1.legend(fontsize=8)

# fractionation: same total dose (60 Gy) split into n fractions of d = 60/n
n = np.arange(1, 41)
d = 60 / n
for ab, name in ((10, r'$\alpha/\beta$ = 10 (tumour)'), (3, r'$\alpha/\beta$ = 3 (late effects)')):
    ax2.plot(n, n * d * (1 + d / ab), 'o-', ms=3, label=name)      # BED = n d (1 + d / (alpha/beta))
ax2.set_yscale('log'); ax2.set_xlabel('number of fractions (total 60 Gy)'); ax2.set_ylabel('BED (Gy)')
ax2.set_title('Splitting the dose spares late-responding tissue more'); ax2.legend(fontsize=8)
for a in (ax1, ax2):
    a.grid(True, which='both', linestyle='--')
fig.tight_layout()
fig.savefig('lq_model.png', dpi=110)
for nf in (1, 5, 30):
    dd = 60 / nf
    print(f'{nf:2d} x {dd:5.1f} Gy:  BED(10) = {nf * dd * (1 + dd / 10):6.1f} Gy,  BED(3) = {nf * dd * (1 + dd / 3):6.1f} Gy')
'''

CT = r'''
import numpy as np
import matplotlib.pyplot as plt
from skimage.data import shepp_logan_phantom
from skimage.transform import radon, iradon, rescale

image = rescale(shepp_logan_phantom(), 0.5)            # 200 x 200 test 'head'
theta = np.linspace(0, 180, 180, endpoint=False)       # projection angles (degrees)
sinogram = radon(image, theta=theta)                   # every column = one X-ray projection

unfiltered = iradon(sinogram, theta=theta, filter_name=None)     # plain back-projection: blurry
fbp = iradon(sinogram, theta=theta, filter_name='ramp')          # filtered back-projection
few = iradon(radon(image, theta=theta[::12]), theta=theta[::12], filter_name='ramp')   # only 15 angles

fig, axes = plt.subplots(1, 5, figsize=(16, 3.6))
for ax, img, title in zip(axes, [image, sinogram, unfiltered, fbp, few],
                          ['phantom', 'sinogram (angle across)', 'back-projection', 'filtered back-projection', 'FBP, only 15 angles']):
    ax.imshow(img, cmap='gray', aspect='auto' if img is sinogram else 'equal')
    ax.set_title(title, fontsize=10); ax.axis('off')
fig.tight_layout()
fig.savefig('ct_reconstruction.png', dpi=100)
'''

KSPACE = r'''
import numpy as np
import matplotlib.pyplot as plt
from skimage.data import shepp_logan_phantom
from skimage.transform import rescale

img = rescale(shepp_logan_phantom(), 0.64)               # 256 x 256
k = np.fft.fftshift(np.fft.fft2(img))                    # MRI measures THIS: the image's Fourier transform
ny, nx = img.shape
ky, kx = np.mgrid[-ny // 2:ny // 2, -nx // 2:nx // 2]
r = np.hypot(kx, ky)

def recon(mask):
    return np.abs(np.fft.ifft2(np.fft.ifftshift(k * mask)))

panels = [(np.log1p(np.abs(k)), 'k-space (log |F|)'),
          (recon(np.ones_like(r)), 'all of k-space'),
          (recon(r < 16), 'centre only: contrast, no detail'),
          (recon(r > 16), 'edges only: detail, no contrast')]
fig, axes = plt.subplots(1, 4, figsize=(14, 3.8))
for ax, (im, title) in zip(axes, panels):
    ax.imshow(im, cmap='gray'); ax.set_title(title, fontsize=10); ax.axis('off')
fig.tight_layout()
fig.savefig('mri_kspace.png', dpi=100)
'''

HU = r'''
import numpy as np
import matplotlib.pyplot as plt
from skimage.data import shepp_logan_phantom
from skimage.transform import rescale

# turn the phantom's grey levels into rough Hounsfield units
ph = rescale(shepp_logan_phantom(), 0.64)
hu = np.full(ph.shape, -1000.0)                 # air
hu[ph > 0.05] = 40                              # soft tissue / brain
hu[ph > 0.25] = 20
hu[ph > 0.35] = 60
hu[ph > 0.9] = 1000                             # bone (the skull)

def window(img, level, width):
    """Display window: map [level - width/2, level + width/2] onto black..white."""
    lo, hi = level - width / 2, level + width / 2
    return np.clip((img - lo) / (hi - lo), 0, 1)

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
for ax, (L, W, name) in zip(axes, [(40, 400, 'soft tissue window (L40, W400)'),
                                   (40, 80, 'brain window (L40, W80)'),
                                   (500, 2000, 'bone window (L500, W2000)')]):
    ax.imshow(window(hu, L, W), cmap='gray'); ax.set_title(name, fontsize=10); ax.axis('off')
fig.tight_layout()
fig.savefig('hu_windowing.png', dpi=100)
'''

MONTE_CARLO = r'''
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
mu = 0.0707          # total attenuation of 1 MeV photons in water (1/cm), almost all Compton
thickness = 20.0     # water slab (cm)
E0, mec2 = 1.0, 0.511

def sample_compton_angle(E):
    """Draw a scattering angle from the Klein-Nishina distribution by rejection sampling."""
    while True:
        c = rng.uniform(-1, 1)
        ratio = 1 / (1 + E / mec2 * (1 - c))                       # E'/E
        w = 0.5 * ratio**2 * (ratio + 1 / ratio - (1 - c**2))      # KN shape, max 1 at c = 1
        if rng.random() < w:
            return np.arccos(c), E * ratio

def track_photon(max_steps=50):
    x, y, ang, E = 0.0, 0.0, 0.0, E0      # start at the surface, moving in +x
    path = [(x, y)]
    for _ in range(max_steps):
        s = -np.log(rng.random()) / mu    # distance to the next interaction: exponential
        x += s * np.cos(ang); y += s * np.sin(ang)
        path.append((x, y))
        if x < 0 or x > thickness:
            return np.array(path), ('primary' if len(path) == 2 else 'scattered') if x > thickness else 'back', E
        if E < 0.03:                      # low energy: photoelectric absorption takes over
            return np.array(path), 'absorbed', E
        dtheta, E = sample_compton_angle(E)
        ang += dtheta * rng.choice([-1, 1])
    return np.array(path), 'absorbed', E

N = 4000
results = [track_photon() for _ in range(N)]
fates = [r[1] for r in results]
primary = fates.count('primary') / N
print(f'primary (unscattered) transmission: {primary:.3f}   Beer-Lambert exp(-mu x) = {np.exp(-mu * thickness):.3f}')
print(f'scattered but transmitted: {fates.count("scattered") / N:.3f},  backscattered: {fates.count("back") / N:.3f},  absorbed: {fates.count("absorbed") / N:.3f}')

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={'width_ratios': [1.6, 1]})
ax1.axvspan(0, thickness, color='#6cb8ff', alpha=0.08)
cols = {'primary': '#5ee6a8', 'scattered': '#f5c56b', 'back': '#ff6b6b', 'absorbed': '#b18cff'}
for path, fate, _ in results[:60]:
    ax1.plot(path[:, 0], path[:, 1], lw=0.8, alpha=0.8, color=cols[fate])
for f, c in cols.items():
    ax1.plot([], [], color=c, label=f)
ax1.set_xlim(-8, 30); ax1.set_ylim(-15, 15); ax1.set_aspect('equal')
ax1.set_xlabel('x (cm)'); ax1.set_title('60 photon histories in a 20 cm water slab'); ax1.legend(fontsize=8, loc='lower right')
E_out = [r[2] for r in results if r[1] in ('primary', 'scattered')]
ax2.hist(E_out, bins=40, color='#ff6b6b', alpha=0.8)
ax2.set_xlabel('energy leaving the far side (MeV)'); ax2.set_title('Transmitted spectrum: primary peak + scatter')
for a in (ax1, ax2):
    a.grid(True, linestyle='--')
fig.tight_layout()
fig.savefig('monte_carlo_photons.png', dpi=110)
'''

ALL = {
    "attenuation.png": ATTENUATION,
    "depth_dose.png": DEPTH_DOSE,
    "lq_model.png": LQ,
    "ct_reconstruction.png": CT,
    "mri_kspace.png": KSPACE,
    "hu_windowing.png": HU,
    "monte_carlo_photons.png": MONTE_CARLO,
}
