"""Next-step Python topics (sections are reused by page_py.py)."""
from common import *
import course_coding as C

G = "coding"
PAGES_ = [("code-better.html", "Better Python habits"), ("code-bayes.html", "Bayesian fitting & MCMC"),
          ("code-scipy.html", "The SciPy toolbox"), ("code-signals.html", "FFTs & filtering"),
          ("code-astropy.html", "astropy"), ("code-git.html", "Git & GitHub")]


def img(name, cap):
    return fig(f"assets/code/{name}", cap, cap)


def nav(i):
    prev = PAGES_[i - 1] if i > 0 else None
    nxt = PAGES_[i + 1] if i + 1 < len(PAGES_) else None
    h = '<div class="pager">'
    if prev:
        h += f'<a href="{prev[0]}"><span class="k">← Previous</span>{prev[1]}</a>'
    if nxt:
        h += f'<a class="next" href="{nxt[0]}"><span class="k">Next →</span>{nxt[1]}</a>'
    return h + "</div>"


# ---------------------------------------------------------------- better habits
FUNCS = r'''
import numpy as np

def weighted_mean(values, errors):
    """Weighted mean of measurements and its uncertainty.

    values, errors : arrays of the same length (errors are 1-sigma)
    returns (mean, error_on_mean)
    """
    w = 1 / np.asarray(errors)**2
    mean = np.sum(w * values) / np.sum(w)
    return mean, 1 / np.sqrt(np.sum(w))

g, g_err = weighted_mean([9.79, 9.83, 9.81], [0.02, 0.03, 0.01])
print(f'g = {g:.3f} ± {g_err:.3f} m/s^2')
'''

LABTOOLS = r'''
"""labtools.py: functions reused in every lab notebook. Keep this file next to the notebooks."""
import numpy as np
from scipy.optimize import curve_fit


def weighted_mean(values, errors):
    w = 1 / np.asarray(errors)**2
    return np.sum(w * values) / np.sum(w), 1 / np.sqrt(np.sum(w))


def reduced_chi2(y, model, sigma, n_params):
    return np.sum(((y - model) / sigma)**2) / (len(y) - n_params)


def fit_report(f, x, y, sigma, p0, names):
    """curve_fit plus a printed summary. Returns best-fit values and their errors."""
    popt, pcov = curve_fit(f, x, y, p0=p0, sigma=sigma, absolute_sigma=True)
    perr = np.sqrt(np.diag(pcov))
    for n, v, e in zip(names, popt, perr):
        print(f'{n:>8} = {v:.4g} ± {e:.2g}')
    print(f'reduced chi^2 = {reduced_chi2(y, f(x, *popt), sigma, len(popt)):.2f}')
    return popt, perr


if __name__ == '__main__':
    # runs only when you do `python labtools.py`, NOT when a notebook imports it
    x = np.linspace(0, 5, 20)
    y = 2 * x + 1 + np.random.normal(0, 0.3, x.size)
    fit_report(lambda x, m, c: m * x + c, x, y, np.full(x.size, 0.3), [1, 0], ['m', 'c'])
'''

USE_LABTOOLS = r'''
# in a notebook in the same folder
from labtools import fit_report, weighted_mean

popt, perr = fit_report(decay, t, counts, np.sqrt(counts), p0=[1000, 2.2, 10], names=['N0', 'tau', 'bg'])

# Jupyter only: reload labtools automatically whenever the file changes
%load_ext autoreload
%autoreload 2
'''

BROADCAST = r'''
import numpy as np

x = np.array([0.0, 1.0, 3.0])          # positions of 3 particles

# distance between every pair, without a loop:
# x[:, None] is a column (3x1), x[None, :] is a row (1x3), and NumPy stretches both to 3x3
d = np.abs(x[:, None] - x[None, :])
print(d)
'''

NUMBA = r'''
import numpy as np
from numba import njit

@njit                      # compiled to machine code the first time it runs
def random_walk_rms(n_walkers, n_steps):
    total = 0.0
    for i in range(n_walkers):
        x = 0.0
        for j in range(n_steps):
            x += 1.0 if np.random.random() < 0.5 else -1.0
        total += x * x
    return np.sqrt(total / n_walkers)

print(random_walk_rms(10_000, 1_000))      # ~ sqrt(1000) = 31.6, in a fraction of a second
'''


def better():
    S = []
    S.append(("functions", "Functions", section("functions", "Habit 1", "Write functions, not copies", prose(
        "If you've pasted the same block of code twice, it should be a function. A <b>docstring</b> (the text in triple "
        "quotes) says what goes in and what comes out; Jupyter shows it when you press <kbd>Shift</kbd>+<kbd>Tab</kbd> inside "
        "the brackets.")
        + code(FUNCS, "python", "functions.py")
        + code("g = 9.808 ± 0.009 m/s^2", "text", "Output"))))

    S.append(("modules", "Your own module", section("modules", "Habit 2", "Your own module of lab tools", prose(
        "Put the functions you reuse into a <code>.py</code> file next to your notebooks. Then every notebook can "
        "<code>import</code> them, and fixing a bug fixes it everywhere.")
        + code(LABTOOLS, "python", "labtools.py")
        + code(USE_LABTOOLS, "python", "analysis.ipynb")
        + callout("why", "What if __name__ == '__main__' does", "When Python runs a file directly, it sets "
                  "<code>__name__</code> to <code>'__main__'</code>; when the file is imported, <code>__name__</code> is the "
                  "module's name. So the test code at the bottom runs when you try the file on its own and stays quiet when a "
                  "notebook imports it.")
        + callout("gotcha", "Edits not showing up", "Python imports a module once per session. After editing "
                  "<code>labtools.py</code>, restart the kernel or use the <code>%autoreload</code> lines above."))))

    S.append(("vectorise", "Vectorising", section("vectorise", "Habit 3", "Let NumPy do the loops", prose(
        "A Python <code>for</code> loop handles one number at a time. NumPy array operations run the loop in compiled C, "
        "so the same calculation is typically tens of times faster:")
        + code(C.VECTORISE, "python", "vectorise.py")
        + output("vectorise")
        + prose("<b>Broadcasting</b> extends this to arrays of different shapes. Adding a new axis with <code>None</code> "
                "lets you compute every pair at once:")
        + code(BROADCAST, "python", "broadcasting.py")
        + code("[[0. 1. 3.]\n [1. 0. 2.]\n [3. 2. 0.]]", "text", "Output")
        + callout("tip", "Replace if-statements with masks", "Instead of looping with <code>if y &gt; 0</code>, write "
                  "<code>y[y &gt; 0]</code> to select, or <code>np.where(y &gt; 0, a, b)</code> to choose element by "
                  "element."))))

    S.append(("numba", "When loops are unavoidable", section("numba", "Speed", "When loops are unavoidable: numba", prose(
        "Some algorithms (random walks, Monte Carlo, step-by-step simulations) don't vectorise. <code>numba</code> compiles "
        "a plain-Python function with loops into machine code by adding one line:")
        + code(NUMBA, "python", "numba_walk.py · needs numba")
        + needs("numba")
        + callout("gotcha", "What numba accepts", "Plain loops, maths and NumPy arrays work. Lists of mixed types, pandas, "
                  "and matplotlib inside the function don't. Keep the compiled function small and do the plotting outside."))))

    S.append(("fstrings", "f-strings", section("fstrings", "Printing", "f-string formatting cheat sheet",
        table(["Code", "Gives", "Use for"], [
            ["<code>f'{x:.3f}'</code>", "3.142", "Fixed decimals"],
            ["<code>f'{x:.3e}'</code>", "3.142e+00", "Scientific notation"],
            ["<code>f'{x:.3g}'</code>", "3.14", "Significant figures"],
            ["<code>f'{n:,}'</code>", "1,000,000", "Thousands separators"],
            ["<code>f'{name:&gt;8}'</code>", "'&nbsp;&nbsp;&nbsp;&nbsp;tau'", "Right-align in 8 characters (tables)"],
            ["<code>f'{frac:.1%}'</code>", "24.9%", "Percentages"],
            ["<code>f'{x = :.2f}'</code>", "x = 3.14", "Quick debugging (prints the name too)"],
        ]))))

    register("code-better.html", G, "Better Python habits · Joana's Physics Notebook", "Coding to learn · habits",
             "Better Python <em>habits</em>",
             "Functions, your own module of lab tools, vectorising, numba for unavoidable loops, and formatting output.",
             S, nav="Better Python habits", after=nav(0))


# ---------------------------------------------------------------- bayes
EMCEE_LINE = r'''
import numpy as np
import emcee
import corner

def log_prior(theta):
    m, c = theta
    if -10 < m < 10 and -10 < c < 10:          # uniform ("flat") priors in a box
        return 0.0
    return -np.inf                              # impossible outside it

def log_likelihood(theta, x, y, sigma):
    m, c = theta
    return -0.5 * np.sum(((y - (m * x + c)) / sigma)**2)

def log_posterior(theta, x, y, sigma):
    lp = log_prior(theta)
    if not np.isfinite(lp):
        return -np.inf
    return lp + log_likelihood(theta, x, y, sigma)

nwalkers, ndim = 32, 2
p0 = np.array([1.7, 2.0]) + 1e-3 * np.random.randn(nwalkers, ndim)
sampler = emcee.EnsembleSampler(nwalkers, ndim, log_posterior, args=(x, y, y_err))
sampler.run_mcmc(p0, 4000, progress=True)

samples = sampler.get_chain(discard=500, thin=10, flat=True)
for name, s in zip(['m', 'c'], samples.T):
    lo, mid, hi = np.percentile(s, [16, 50, 84])
    print(f'{name} = {mid:.3f} +{hi - mid:.3f} -{mid - lo:.3f}')
corner.corner(samples, labels=['m', 'c'], show_titles=True)
'''


def bayes():
    S = []
    S.append(("idea", "The idea", section("idea", "Concepts", "From \"best fit\" to \"what's plausible\"", prose(
        "<code>curve_fit</code> finds the single best set of parameters and estimates errors from the curvature of "
        "\\(\\chi^2\\) at that point. The Bayesian approach asks a broader question: <b>given the data, how probable is each "
        "set of parameters?</b>")
        + '<div class="math">\\[\\underbrace{p(\\theta\\,|\\,D)}_{\\text{posterior}} \\;=\\; \\frac{\\overbrace{p(D\\,|\\,\\theta)}^{\\text{likelihood}}\\;\\overbrace{p(\\theta)}^{\\text{prior}}}{p(D)}\\]</div>'
        + table(["Piece", "Meaning", "In code"], [
            ["Likelihood", "How probable the data are if the parameters were \\(\\theta\\)", "Gaussian errors: \\(\\ln L = -\\tfrac12\\chi^2\\)"],
            ["Prior", "What you knew before (physical limits, earlier measurements)", "<code>log_prior</code>: 0 inside allowed range, \\(-\\infty\\) outside"],
            ["Posterior", "What you know after: the answer", "The MCMC samples"],
            ["Evidence \\(p(D)\\)", "Normalisation; only needed to compare different models", "Ignored by MCMC"],
        ])
        + callout("why", "Why work in logs", "Likelihoods are products of many small probabilities, which underflow to zero. "
                  "Logs turn products into sums, and \\(\\ln L = -\\chi^2/2\\) is just your familiar chi-squared."))))

    S.append(("mcmc", "MCMC", section("mcmc", "Sampling", "Markov chain Monte Carlo", prose(
        "You can't evaluate the posterior on a fine grid when there are many parameters. MCMC instead takes a random walk "
        "through parameter space that spends time in each region in proportion to its posterior probability. The "
        "simplest version (Metropolis–Hastings):")
        + '<div class="steps">'
          '<div class="step"><h4>Propose</h4><p>Jump from \\(\\theta\\) to a nearby random \\(\\theta\'\\).</p></div>'
          '<div class="step"><h4>Compare</h4><p>If \\(\\theta\'\\) is more probable, always move there.</p></div>'
          '<div class="step"><h4>Sometimes go downhill</h4><p>If less probable, move with probability \\(p(\\theta\')/p(\\theta)\\); otherwise stay.</p></div>'
          '<div class="step"><h4>Repeat</h4><p>After a burn-in, the visited points are samples of the posterior.</p></div>'
          '</div>'
        + prose("A full from-scratch version, fitting a phase curve, is on the "
                "<a href=\"diss-pipeline.html#mcmc\">dissertation pipeline page</a>. In practice, use <code>emcee</code>, "
                "which runs many \"walkers\" that learn the shape of the posterior from each other:")
        + code(EMCEE_LINE, "python", "line_mcmc.py · needs emcee, corner")
        + needs("emcee corner")
        + callout("gotcha", "Burn-in and convergence", "Walkers start in a tiny ball and need time to spread out. Plot the chains "
                  "(<code>sampler.get_chain()</code>) to check they look like stationary noise, and discard several "
                  "autocorrelation times (<code>sampler.get_autocorr_time()</code>) as burn-in."))))

    S.append(("bootstrap", "Bootstrapping", section("bootstrap", "No assumptions", "Bootstrapping: errors by resampling", prose(
        "When you don't trust the error bars, or the model is awkward, <b>bootstrap</b>: make many fake data sets by "
        "picking points from your data at random (with replacement), fit each one, and look at the spread of the results.")
        + code(C.BOOTSTRAP, "python", "bootstrap.py")
        + output("bootstrap")
        + img("bootstrap.png", "The bootstrap distribution of the slope compared with curve_fit's Gaussian estimate. The bootstrap is wider here: it sees the actual scatter in the data rather than trusting the quoted error bars.")
        + callout("tip", "Which to use", "<b>curve_fit</b>: quick, fine when errors are Gaussian and the fit is well behaved. "
                  "<b>Bootstrap</b>: few assumptions, good sanity check. <b>MCMC</b>: when parameters are correlated, priors "
                  "matter, or the posterior is lopsided (e.g. a quantity that must be positive)."))))

    register("code-bayes.html", G, "Bayesian fitting & MCMC · Joana's Physics Notebook", "Coding to learn · statistics",
             "Bayesian fitting &amp; <em>MCMC</em>",
             "Likelihoods, priors and posteriors, how MCMC works, emcee in practice, and bootstrapping as a quick alternative.",
             S, nav="Bayesian fitting & MCMC", after=nav(1))


# ---------------------------------------------------------------- scipy
def scipy_page():
    S = []
    S.append(("example", "Four tools", section("example", "Worked example", "Four tools in one script", prose(
        "<b>solve_ivp</b> integrates differential equations (and can stop at an event), <b>least_squares</b> does fits "
        "with a robust loss that shrugs off outliers, <b>quad</b> integrates functions (even to infinity), and "
        "<b>brentq</b> finds roots.")
        + code(C.SCIPY, "python", "scipy_tools.py")
        + output("scipy_tools")
        + img("scipy_tools.png", "Left: projectile with quadratic drag for four drag constants; each run stops exactly when it lands. Right: an ordinary fit is dragged by three bad points; the robust fit recovers tau close to 3."))))

    S.append(("ivp", "solve_ivp", section("ivp", "ODEs", "solve_ivp in detail", prose(
        "Write any ODE as a first-order system \\(\\dot{\\mathbf s} = f(t, \\mathbf s)\\). A second-order equation like "
        "\\(\\ddot x = -\\omega^2 x\\) becomes two first-order ones by using \\(\\mathbf s = (x, v)\\).")
        + table(["Argument", "Does"], [
            ["<code>t_eval=np.linspace(...)</code>", "Times at which you want the solution returned"],
            ["<code>rtol=1e-8, atol=1e-10</code>", "Tighter accuracy (the default <code>rtol=1e-3</code> is loose for orbits)"],
            ["<code>method='Radau'</code> or <code>'LSODA'</code>", "For stiff problems (very different timescales, e.g. chemistry, circuits)"],
            ["<code>events=f</code>", "Record (and optionally stop at) the times where <code>f</code> crosses zero"],
            ["<code>args=(k,)</code>", "Extra parameters passed to your function"],
        ])
        + callout("gotcha", "Energy drift", "Over many orbits, an explicit method slowly gains or loses energy. Check a conserved "
                  "quantity; if it drifts, tighten <code>rtol</code> or use a symplectic integrator (like the leapfrog on the "
                  "<a href=\"anim-methods.html\">numerical methods page</a> of the animation course)."))))

    S.append(("more", "More of SciPy", section("more", "Reference", "Other SciPy functions worth knowing",
        table(["Function", "Does", "Example use"], [
            ["<code>optimize.minimize</code>", "Minimise any function of several variables", "Maximum-likelihood fits, design optimisation"],
            ["<code>optimize.curve_fit</code>", "Least-squares fit with parameter covariance", "Every lab"],
            ["<code>signal.find_peaks</code>", "Peaks with height, distance, prominence filters", "Spectra, diffraction patterns"],
            ["<code>interpolate.CubicSpline</code>", "Smooth interpolation through points", "Calibration curves"],
            ["<code>integrate.cumulative_trapezoid</code>", "Running integral of sampled data", "Velocity from acceleration data"],
            ["<code>stats.norm</code>, <code>stats.poisson</code>", "Distributions: pdf, cdf, random samples", "Counting statistics, p-values"],
            ["<code>constants</code>", "Physical constants (CODATA)", "<code>from scipy.constants import h, c, k</code>"],
            ["<code>special</code>", "Bessel, Legendre, gamma, erf …", "Diffraction, quantum mechanics"],
        ])
        + callout("gotcha", "brentq needs a sign change", "The function must have opposite signs at the two ends of the "
                  "bracket. Plot the function first to choose a bracket around exactly one root."))))

    register("code-scipy.html", G, "The SciPy toolbox · Joana's Physics Notebook", "Coding to learn · SciPy",
             "The SciPy <em>toolbox</em>",
             "Differential equations with events, robust fitting, integrals and root finding, plus a reference table of other useful functions.",
             S, nav="The SciPy toolbox", after=nav(2))


# ---------------------------------------------------------------- signals
LOMB = r'''
import numpy as np
from astropy.timeseries import LombScargle

# t, flux, flux_err: unevenly sampled data (gaps, missing points), e.g. a light curve
frequency, power = LombScargle(t, flux, flux_err).autopower(minimum_frequency=1 / 20, maximum_frequency=10)
best_period = 1 / frequency[np.argmax(power)]
print(f'strongest period: {best_period:.4f} d')
'''


def signals():
    S = []
    S.append(("fft", "The FFT", section("fft", "Frequencies", "What the FFT tells you", prose(
        "The Fourier transform rewrites a signal as a sum of sine waves. For \\(N\\) samples taken every \\(\\Delta t\\):")
        + '<div class="math">\\[X_k = \\sum_{n=0}^{N-1} x_n\\, e^{-2\\pi i k n/N}, \\qquad f_k = \\frac{k}{N\\Delta t}, \\qquad f_{\\rm Nyquist} = \\frac{1}{2\\Delta t}\\]</div>'
        + prose("The power \\(|X_k|^2\\) shows how much of each frequency is present. Frequency resolution is "
                "\\(1/(N\\Delta t)\\): longer observations separate closer frequencies.")
        + code(C.FFT, "python", "fft_filtering.py")
        + img("fft_filtering.png", "Left: the power spectrum reveals the 12 Hz and 40 Hz components hidden in the noise. Right: a zero-phase Butterworth low-pass and a Savitzky–Golay filter recover the 12 Hz wave.")
        + table(["Function", "Use"], [
            ["<code>np.fft.rfft</code>, <code>rfftfreq</code>", "Real signals: returns only the positive frequencies"],
            ["<code>np.hanning(N)</code>", "Window: tapers the ends so a non-periodic chunk doesn't smear power across frequencies (leakage)"],
            ["<code>butter</code> + <code>filtfilt</code>", "Clean low/high/band-pass; <code>filtfilt</code> runs forwards and backwards so peaks don't shift in time"],
            ["<code>savgol_filter</code>", "Smoothing that keeps peak heights and shapes better than a moving average"],
        ]))))

    S.append(("aliasing", "Aliasing", section("aliasing", "Sampling", "Aliasing: when sampling lies", prose(
        "If a signal contains frequencies above the Nyquist frequency, they don't disappear: they fold back and appear as "
        "false lower frequencies. Sampling a 9 Hz wave at 10 Hz produces a convincing 1 Hz wave:")
        + code(C.ALIASING, "python", "aliasing.py")
        + img("aliasing.png", "A 9 Hz sine sampled at 40 Hz (fine) and at 10 Hz (aliased: the samples trace out a 1 Hz wave).")
        + callout("mine", "Why this matters for TESS", "With 30-minute full-frame images, anything varying faster than once an "
                  "hour (e.g. some stellar pulsations) can alias into the frequencies where you're looking for planet signals. "
                  "This is one reason to prefer 2-minute data when it exists."))))

    S.append(("uneven", "Uneven sampling", section("uneven", "Real data", "Uneven sampling: Lomb–Scargle", prose(
        "The FFT assumes equally spaced samples with no gaps. Real light curves have gaps (data downlinks, flagged "
        "points), so astronomers use the <b>Lomb–Scargle periodogram</b>, which fits sinusoids at each trial frequency "
        "directly to the data points.")
        + code(LOMB, "python", "lomb_scargle.py · needs astropy")
        + needs("astropy")
        + table(["Periodogram", "Looks for", "Use for"], [
            ["Lomb–Scargle", "Sinusoids", "Stellar rotation, pulsations, phase curves"],
            ["Box Least Squares", "Short box-shaped dips", "Transits (see the <a href=\"diss-pipeline.html#period\">pipeline</a>)"],
        ]))))

    register("code-signals.html", G, "FFTs & filtering · Joana's Physics Notebook", "Coding to learn · signals",
             "FFTs, filters &amp; <em>periodograms</em>",
             "Finding frequencies in data, cleaning noisy signals, avoiding aliasing, and periodograms for unevenly sampled light curves.",
             S, nav="FFTs & filtering", after=nav(3))


# ---------------------------------------------------------------- astropy
UNITS = r'''
import numpy as np
import astropy.units as u
import astropy.constants as const

T_star = 6400 * u.K
R_star = 1.2 * const.R_sun
a = 0.02 * u.au

T_eq = T_star * np.sqrt(R_star / (2 * a))      # full redistribution, zero albedo
print(T_eq.to(u.K))                            # astropy cancels R_sun against au for you

P = 0.94 * u.day
M_star = 1.2 * const.M_sun
a_kepler = ((const.G * M_star * P**2) / (4 * np.pi**2))**(1 / 3)
print(a_kepler.to(u.au), (a_kepler / R_star).decompose())
'''

TIME = r'''
from astropy.time import Time

t = Time('2026-12-01T12:00:00', scale='utc')
print(t.jd, t.mjd)                       # Julian Date, Modified Julian Date

# TESS times are BTJD = BJD_TDB - 2457000
btjd = 1354.512
t_bjd = Time(btjd + 2457000, format='jd', scale='tdb')
print(t_bjd.iso)
'''

FITS = r'''
import numpy as np
from astropy.io import fits

with fits.open('tess2018206045859-s0001-0000000100100827-0120-s_lc.fits') as hdul:
    hdul.info()                                  # list the extensions
    header = hdul[0].header
    print(header['OBJECT'], header['SECTOR'])
    data = hdul[1].data
    t = data['TIME']
    flux = data['PDCSAP_FLUX']
    flux_err = data['PDCSAP_FLUX_ERR']
    quality = data['QUALITY']

good = (quality == 0) & np.isfinite(flux)
t, flux, flux_err = t[good], flux[good], flux_err[good]
flux_err = flux_err / np.median(flux)
flux = flux / np.median(flux)
'''

COORDS = r'''
from astropy.coordinates import SkyCoord
import astropy.units as u

target = SkyCoord(ra=24.354 * u.deg, dec=-45.678 * u.deg)
print(target.to_string('hmsdms'))
print(target.galactic)                           # same point in galactic coordinates

other = SkyCoord('01h37m30s -45d40m00s')
print(target.separation(other).to(u.arcsec))     # angle between two objects
'''

SCIPY_CONST = r'''
import numpy as np
from scipy.constants import G, au      # plain floats in SI units
R_sun, M_sun = 6.957e8, 1.989e30       # scipy.constants has no solar values: add them yourself

T_eq = 6400 * np.sqrt(1.2 * R_sun / (2 * 0.02 * au))
a = (G * 1.2 * M_sun * (0.94 * 86400)**2 / (4 * np.pi**2))**(1 / 3)
print(f'T_eq = {T_eq:.0f} K, a = {a / au:.4f} au')
'''


def astropy_page():
    S = []
    S.append(("why", "Why astropy", section("why", "Overview", "Why astropy", prose(
        "<code>astropy</code> is the core package of Python astronomy. Most of the dissertation tools (lightkurve "
        "included) are built on it. The four parts used most are units, time, coordinates and file input/output.")
        + code("pip install astropy", "bash", "Terminal"))))

    S.append(("units", "Units & constants", section("units", "units", "Units and constants that check your algebra", prose(
        "Attach units to numbers and astropy carries them through every calculation. A wrong formula gives wrong units, "
        "which is an instant error check:")
        + code(UNITS, "python", "units.py · needs astropy")
        + needs("astropy")
        + prose("Without astropy, <code>scipy.constants</code> gives the same constants as plain SI numbers (this one was run):")
        + code(SCIPY_CONST, "python", "constants_si.py")
        + code("T_eq = 2391 K, a = 0.0200 au", "text", "Output")
        + callout("tip", "Converting", "<code>.to(u.km)</code> converts; <code>.value</code> strips the unit for "
                  "matplotlib or SciPy; <code>.decompose()</code> simplifies ratios to dimensionless numbers."))))

    S.append(("time", "Time", section("time", "time", "Times: JD, MJD and BJD",
        code(TIME, "python", "times.py · needs astropy")
        + callout("why", "Why BJD", "Light from a star reaches Earth up to ~8 minutes earlier or later depending on where Earth "
                  "is in its orbit. <b>Barycentric</b> Julian Date corrects every timestamp to the Solar System's centre of "
                  "mass, so transit times from different months can be compared. TESS and Kepler files are already in BJD "
                  "(minus an offset: BTJD = BJD − 2457000, BKJD = BJD − 2454833)."))))

    S.append(("fits", "FITS files", section("fits", "io.fits", "Reading a TESS light-curve file", prose(
        "Astronomical data come as <b>FITS</b> files: a list of \"extensions\", each with a header (keywords) and data "
        "(an image or a table). lightkurve does this for you, but it's worth knowing what's underneath:")
        + code(FITS, "python", "read_fits.py · needs astropy")
        + callout("gotcha", "Byte order", "FITS data are big-endian. Most NumPy maths is fine, but pandas may complain; "
                  "convert with <code>np.asarray(flux, dtype=float)</code> first."))))

    S.append(("coords", "Coordinates", section("coords", "coordinates", "Sky coordinates",
        code(COORDS, "python", "coords.py · needs astropy"))))

    register("code-astropy.html", G, "astropy · Joana's Physics Notebook", "Coding to learn · astronomy",
             "<em>astropy</em> essentials",
             "Units that check your algebra, astronomical times, FITS light-curve files and sky coordinates.",
             S, nav="astropy", after=nav(4))


# ---------------------------------------------------------------- git
GIT_CLI = r'''
# once per computer
git config --global user.name "Your Name"
git config --global user.email "you@example.com"

# start tracking a folder
cd ~/Documents/dissertation
git init
git add .
git commit -m "First version of the analysis notebooks"

# connect to an empty repository made on github.com, then upload
git remote add origin https://github.com/your-username/dissertation.git
git branch -M main
git push -u origin main

# the everyday loop
git status                     # what changed?
git add analysis.ipynb         # choose what goes in the next snapshot
git commit -m "Fit phase curve with polynomial detrending"
git push                       # upload
git log --oneline              # history
'''

GITIGNORE = r'''
# Python
__pycache__/
.ipynb_checkpoints/

# LaTeX build files
*.aux
*.log
*.out
*.toc
*.bbl
*.blg
*.synctex.gz
*.fdb_latexmk
*.fls

# Big downloaded data (download again with lightkurve instead)
*.fits
data/

# Mac
.DS_Store
'''


def git():
    S = []
    S.append(("what", "What Git is", section("what", "Concepts", "What Git and GitHub are", prose(
        "<b>Git</b> is a program that keeps snapshots (\"commits\") of a folder, so you can see what changed and go back to "
        "any earlier version. <b>GitHub</b> is a website that stores a copy of that folder online, so it's backed up, "
        "shareable, and can even be hosted as a website (that's how this site works).")
        + table(["Word", "Means"], [
            ["Repository (repo)", "A folder tracked by Git, with its whole history"],
            ["Commit", "A saved snapshot, with a message saying what changed"],
            ["Push / pull", "Upload your commits to GitHub / download changes from GitHub"],
            ["Clone", "Download a whole repository to your computer"],
            ["Branch", "A parallel line of work (you can ignore these at first: just use <code>main</code>)"],
            [".gitignore", "A list of files Git should never track"],
        ]))))

    S.append(("desktop", "GitHub Desktop", section("desktop", "Easiest", "The easy way: GitHub Desktop", prose(
        "GitHub Desktop is a free Mac app that does everything with buttons:")
        + '<div class="steps">'
          '<div class="step"><h4>Install &amp; sign in</h4><p>Download from desktop.github.com and sign in with your GitHub account.</p></div>'
          '<div class="step"><h4>Add a folder</h4><p>File → Add Local Repository (or New Repository) and pick your dissertation folder.</p></div>'
          '<div class="step"><h4>Commit</h4><p>Changed files appear on the left. Write a short summary at the bottom-left and click <b>Commit to main</b>.</p></div>'
          '<div class="step"><h4>Publish / Push</h4><p>The first time, click <b>Publish repository</b> (tick <i>Keep this code private</i> if you like). After that, <b>Push origin</b>.</p></div>'
          '</div>'
        + callout("tip", "Commit little and often", "A commit every time something works (\"BLS finds the right period\") "
                  "gives you safe points to return to when a later change breaks things."))))

    S.append(("cli", "Command line", section("cli", "Terminal", "The command-line way",
        code(GIT_CLI, "bash", "Terminal")
        + callout("gotcha", "Passwords don't work for push", "GitHub no longer accepts your account password on the command "
                  "line. Signing in through GitHub Desktop (or the <code>gh auth login</code> command from GitHub's CLI) sets up "
                  "the credentials for you."))))

    S.append(("ignore", ".gitignore", section("ignore", "Keep it clean", "What not to track",
        code(GITIGNORE, "text", ".gitignore")
        + callout("gotcha", "Big files", "GitHub warns about files over 50 MB and rejects files over 100 MB, and the website's "
                  "upload page takes 25 MB per file. Keep raw data out of the repository and save the code that downloads it "
                  "instead."))))

    S.append(("pages", "Hosting this site", section("pages", "GitHub Pages", "How this website is hosted", prose(
        "GitHub Pages turns a repository of HTML files into a website for free:")
        + '<div class="steps">'
          '<div class="step"><h4>Make the repository</h4><p>On github.com: <b>New repository</b>, named <code>your-username.github.io</code>, Public.</p></div>'
          '<div class="step"><h4>Upload the site</h4><p><b>Add file → Upload files</b>: first the <code>assets</code> folder, commit; then the <code>.html</code> files, commit (the upload page takes 100 files at a time). <code>index.html</code> must end up at the top level.</p></div>'
          '<div class="step"><h4>Turn on Pages</h4><p><b>Settings → Pages</b> → Source: <i>Deploy from a branch</i> → Branch: <code>main</code>, folder <code>/ (root)</code> → Save.</p></div>'
          '<div class="step"><h4>Visit</h4><p>After a minute or two the site is live at <code>https://your-username.github.io</code>.</p></div>'
          '</div>'
        + callout("tip", "Updating the site", "Upload changed files the same way (same names replace the old ones), or keep the "
                  "repository in GitHub Desktop and push. The site updates within a minute or two.")
        + callout("why", "Student benefits", "With a university email, the GitHub Student Developer Pack gives free extras "
                  "(including GitHub Pro). Not needed for any of this, but worth claiming."))))

    register("code-git.html", G, "Git & GitHub · Joana's Physics Notebook", "Coding to learn · version control",
             "Git &amp; <em>GitHub</em> from zero",
             "Version control for the dissertation code, the easy way (GitHub Desktop) and the command-line way, plus how this site is hosted.",
             S, nav="Git & GitHub", after=nav(5), maths=False)


def build():
    better(); bayes(); scipy_page(); signals(); astropy_page(); git()
