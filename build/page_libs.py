"""Python libraries: one reference page per library (what it is, how it works, key functions, examples, gotchas)."""
from common import *

G = "libraries"
LIBS = [("lib-numpy.html", "NumPy"), ("lib-scipy.html", "SciPy"), ("lib-matplotlib.html", "Matplotlib"),
        ("lib-pandas.html", "pandas"), ("lib-astropy.html", "astropy"), ("lib-lightkurve.html", "lightkurve"),
        ("lib-batman.html", "batman"), ("lib-emcee.html", "emcee & corner")]


def nav(i):
    prev = LIBS[i - 1] if i > 0 else None
    nxt = LIBS[i + 1] if i + 1 < len(LIBS) else None
    h = '<div class="pager">'
    if prev:
        h += f'<a href="{prev[0]}"><span class="k">← Previous</span>{prev[1]}</a>'
    if nxt:
        h += f'<a class="next" href="{nxt[0]}"><span class="k">Next →</span>{nxt[1]}</a>'
    return h + "</div>"


def card(rows):
    """Small facts table at the top of each library page."""
    return table(["", ""], rows)


def docs(url, label):
    return f'<p class="muted small">Documentation: <a href="{url}" target="_blank" rel="noopener">{label}</a></p>'


def reg(i, eyebrow, h1, lede, S, maths=True):
    file, name = LIBS[i]
    register(file, G, f"{name} · Python libraries · Physics Notebook", eyebrow, h1, lede, S, nav=name,
             after=nav(i), art="coding", maths=maths)


# ================================================================ NumPy
def numpy_page():
    S = []
    S.append(("about", "What it is", section("about", "Overview", "What NumPy is", prose(
        "NumPy provides the <b>ndarray</b>: a block of numbers of one type laid out contiguously in memory, plus fast "
        "functions that operate on whole arrays at once. Operations such as <code>a * b</code> or <code>np.sin(a)</code> "
        "run as compiled loops in C, which is why array code is typically tens of times faster than Python loops.")
        + code("pip install numpy", "bash", "Terminal") + code("import numpy as np", "python", "import"))))

    S.append(("arrays", "Arrays", section("arrays", "Core idea", "Arrays: shape, dtype, axis", code("""
        a = np.array([[1.0, 2.0, 3.0],
                      [4.0, 5.0, 6.0]])
        a.shape          # (2, 3): 2 rows, 3 columns
        a.dtype          # float64
        a.sum()          # 21.0   all elements
        a.sum(axis=0)    # [5. 7. 9.]   down the rows (one value per column)
        a.sum(axis=1)    # [ 6. 15.]    across the columns (one value per row)

        x = np.linspace(0, 1, 101)     # 101 points including both ends
        k = np.arange(0, 10, 2)         # [0 2 4 6 8]  (end excluded)
        z = np.zeros((3, 4)); o = np.ones(5); e = np.full(4, np.nan)
        """, "python", "arrays.py")
        + callout("tip", "Reading axis", "<code>axis=0</code> collapses the first index (rows), leaving one value per "
                  "column. For a stack of images with shape <code>(n, ny, nx)</code>, <code>np.median(stack, axis=0)</code> "
                  "gives the median image."))))

    S.append(("vectorise", "Vectorising & masks", section("vectorise", "Speed", "Vectorising, masks and broadcasting", code("""
        t = np.linspace(0, 10, 1000)
        y = np.exp(-t / 2) * np.cos(5 * t)        # whole array at once, no loop

        good = (y > 0) & np.isfinite(y)            # boolean mask: & | ~ with brackets
        y_pos = y[good]                            # select
        y_clip = np.where(y > 0, y, 0)             # choose element by element

        # broadcasting: shapes (3, 1) and (1, 4) combine to (3, 4)
        r = np.array([1, 2, 3])[:, None]
        theta = np.linspace(0, np.pi, 4)[None, :]
        x = r * np.cos(theta)                      # every r with every theta
        """, "python", "vectorise.py")
        + prose("More, with timings, on <a href=\"py-code.html#vectorise\">writing better code</a>."))))

    S.append(("views", "Views & copies", section("views", "Gotcha", "Views versus copies", code("""
        a = np.arange(5)
        b = a[1:4]        # a VIEW: shares memory with a
        b[0] = 99
        print(a)          # [ 0 99  2  3  4]  a changed too

        c = a[1:4].copy() # an independent copy
        d = a[a > 2]      # boolean/fancy indexing always returns a copy
        """, "python", "views.py")
        + callout("gotcha", "Integer arrays", "<code>np.array([1, 2, 3])</code> is an integer array; assigning 0.5 into it "
                  "silently stores 0. Create float arrays with <code>dtype=float</code> or use decimals in the data."))))

    S.append(("random", "Random numbers", section("random", "Simulation", "Random numbers", code("""
        rng = np.random.default_rng(42)            # seeded generator: reproducible
        noise = rng.normal(0, 0.1, size=1000)      # Gaussian
        counts = rng.poisson(lam=20, size=1000)    # counting statistics
        u = rng.uniform(0, 1, size=10)
        idx = rng.choice(100, size=100, replace=True)   # bootstrap resampling
        """, "python", "random.py")
        + callout("tip", "Prefer the Generator", "<code>np.random.default_rng()</code> is the modern interface; the older "
                  "<code>np.random.seed</code>/<code>np.random.normal</code> functions still work but share global state."))))

    S.append(("functions", "Key functions", section("functions", "Reference", "Functions used most in physics",
        table(["Task", "Function"], [
            ["Load a text/CSV file of numbers", "<code>np.loadtxt(f, delimiter=',', skiprows=1)</code>, <code>np.genfromtxt</code> (handles gaps)"],
            ["Statistics that ignore NaN", "<code>np.nanmean</code>, <code>np.nanmedian</code>, <code>np.nanstd</code>"],
            ["Standard deviation of a sample", "<code>np.std(x, ddof=1)</code> (ddof=1 for the sample estimate)"],
            ["Polynomial fit", "<code>np.polyfit(x, y, deg, w=1/sigma, cov=True)</code>"],
            ["Histogram", "<code>counts, edges = np.histogram(x, bins=30)</code>"],
            ["Numerical derivative / integral", "<code>np.gradient(y, x)</code>, <code>np.trapezoid(y, x)</code>"],
            ["Sorting and searching", "<code>np.argsort</code>, <code>np.argmax</code>, <code>np.searchsorted</code>"],
            ["Linear algebra", "<code>np.linalg.solve</code>, <code>np.linalg.eig</code>, <code>A @ B</code>"],
            ["FFT", "<code>np.fft.rfft</code>, <code>np.fft.rfftfreq</code> (see <a href=\"py-signals.html\">signals</a>)"],
            ["Save / load arrays", "<code>np.save</code>, <code>np.load</code>, <code>np.savetxt</code>"],
        ])
        + docs("https://numpy.org/doc/stable/", "numpy.org/doc"))))
    reg(0, "Python libraries · arrays", "<em>NumPy</em>", "Arrays and fast numerical operations: the foundation every other scientific library builds on.", S)


# ================================================================ SciPy
def scipy_page():
    S = []
    S.append(("about", "What it is", section("about", "Overview", "What SciPy is", prose(
        "SciPy is a collection of numerical algorithms built on NumPy arrays: fitting, root finding, integration, "
        "differential equations, interpolation, signal processing, statistics and physical constants. Each area is a "
        "submodule that is imported on its own.")
        + code("pip install scipy", "bash", "Terminal")
        + code("from scipy.optimize import curve_fit\nfrom scipy.integrate import solve_ivp\nfrom scipy import stats, constants", "python", "import"))))

    S.append(("modules", "Submodules", section("modules", "Map", "Which submodule does what",
        table(["Submodule", "Main tools", "Where it's used here"], [
            ["<code>optimize</code>", "<code>curve_fit</code>, <code>least_squares</code>, <code>minimize</code>, <code>brentq</code>", "<a href=\"py-fitting.html\">Fitting</a>, <a href=\"py-numerics.html\">numerics</a>"],
            ["<code>integrate</code>", "<code>solve_ivp</code>, <code>quad</code>, <code>cumulative_trapezoid</code>", "<a href=\"py-numerics.html#ivp\">ODEs</a>"],
            ["<code>interpolate</code>", "<code>CubicSpline</code>, <code>make_interp_spline</code>, <code>RegularGridInterpolator</code>", "Calibration curves"],
            ["<code>signal</code>", "<code>find_peaks</code>, <code>butter</code>, <code>filtfilt</code>, <code>savgol_filter</code>, <code>lombscargle</code>", "<a href=\"py-signals.html\">Signals</a>"],
            ["<code>stats</code>", "<code>norm</code>, <code>poisson</code>, <code>chi2</code>, <code>linregress</code>", "p-values, counting statistics"],
            ["<code>odr</code>", "Orthogonal distance regression (x and y errors)", "<a href=\"py-fitting.html\">Fitting</a>"],
            ["<code>constants</code>", "CODATA constants in SI: <code>h, c, k, e, G</code>", "Everywhere"],
            ["<code>special</code>", "Bessel, Legendre, gamma, erf", "Diffraction, quantum mechanics"],
            ["<code>fft</code>, <code>linalg</code>, <code>ndimage</code>", "Transforms, matrices, image filters", "Images, PDEs"],
        ]))))

    S.append(("curvefit", "curve_fit", section("curvefit", "Most used", "curve_fit in detail", code("""
        import numpy as np
        from scipy.optimize import curve_fit

        def decay(t, N0, tau, bg):           # x FIRST, then the parameters
            return N0 * np.exp(-t / tau) + bg

        popt, pcov = curve_fit(decay, t, counts, p0=[1000, 2.2, 10],
                               sigma=np.sqrt(counts), absolute_sigma=True)
        perr = np.sqrt(np.diag(pcov))        # 1-sigma errors
        chi2_red = np.sum(((counts - decay(t, *popt)) / np.sqrt(counts))**2) / (len(t) - len(popt))
        """, "python", "curve_fit.py")
        + table(["Argument", "Meaning"], [
            ["<code>p0</code>", "Starting guess; essential for non-linear models"],
            ["<code>sigma</code>", "y uncertainties (one per point)"],
            ["<code>absolute_sigma=True</code>", "Treat sigma as real errors; otherwise pcov is rescaled by \\(\\chi^2_\\nu\\)"],
            ["<code>bounds=([lo...], [hi...])</code>", "Keep parameters physical (switches to a trust-region method)"],
            ["<code>maxfev</code>", "More function evaluations if it fails to converge"],
        ])
        + callout("why", "How it works", "<code>curve_fit</code> minimises \\(\\chi^2 = \\sum (y_i - f(x_i))^2/\\sigma_i^2\\) "
                  "with Levenberg–Marquardt, and estimates the covariance from the curvature of \\(\\chi^2\\) at the minimum. "
                  "That estimate assumes Gaussian errors and a well-behaved minimum; for anything else, see "
                  "<a href=\"py-fitting.html#bootstrap\">bootstrapping</a> or <a href=\"lib-emcee.html\">MCMC</a>."))))

    S.append(("more", "Worked examples", section("more", "Examples", "Worked examples elsewhere", prose(
        "<a href=\"py-numerics.html\">Simulation &amp; numerics</a>: <code>solve_ivp</code> with events, robust "
        "<code>least_squares</code>, <code>quad</code> and <code>brentq</code>. "
        "<a href=\"py-signals.html\">Signals</a>: filters, FFTs and periodograms. "
        "<a href=\"py-fitting.html\">Fitting</a>: <code>curve_fit</code>, ODR and error propagation.")
        + docs("https://docs.scipy.org/doc/scipy/", "docs.scipy.org"))))
    reg(1, "Python libraries · algorithms", "<em>SciPy</em>", "Fitting, integration, ODEs, interpolation, signal processing and statistics: what each submodule does and how curve_fit works.", S)


# ================================================================ Matplotlib
def mpl_page():
    S = []
    S.append(("about", "What it is", section("about", "Overview", "How Matplotlib is organised", prose(
        "A <b>Figure</b> is the whole image; it contains one or more <b>Axes</b> (individual plots), each with its own "
        "x and y <b>Axis</b>, lines, labels and legend. The object-oriented style keeps a handle on each Axes, which makes "
        "multi-panel figures, styling and animation straightforward.")
        + code("pip install matplotlib", "bash", "Terminal") + code("import matplotlib.pyplot as plt", "python", "import"))))

    S.append(("oo", "Figures & axes", section("oo", "Core idea", "The object-oriented pattern", code("""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 6), sharex=True,
                                       gridspec_kw={'height_ratios': [3, 1]})
        ax1.errorbar(x, y, yerr=sy, fmt='o', ms=4, capsize=3, label='data')
        ax1.plot(xf, model(xf, *popt), label='fit')
        ax1.set_ylabel(r'Voltage $V$ (V)')
        ax1.legend()
        ax2.errorbar(x, y - model(x, *popt), yerr=sy, fmt='o', ms=3)
        ax2.axhline(0, color='grey', lw=1)
        ax2.set_xlabel(r'Time $t$ (s)'); ax2.set_ylabel('Residual')
        fig.tight_layout()
        fig.savefig('fit.pdf')                 # vector PDF for LaTeX
        """, "python", "fit_residuals.py")
        + table(["Need", "Use"], [
            ["Grid of panels", "<code>plt.subplots(nrows, ncols)</code>; irregular layouts with <code>fig.add_gridspec</code> or <code>plt.subplot_mosaic</code>"],
            ["Second y axis", "<code>ax.twinx()</code>"],
            ["Log axis", "<code>ax.set_xscale('log')</code> or <code>ax.loglog</code>"],
            ["Image or 2D data", "<code>ax.imshow(img, origin='lower')</code>, <code>ax.pcolormesh(X, Y, Z)</code> + <code>fig.colorbar</code>"],
            ["Shaded uncertainty band", "<code>ax.fill_between(x, lo, hi, alpha=0.3)</code>"],
            ["Text and arrows", "<code>ax.annotate('peak', xy=(x0, y0), xytext=(...), arrowprops=dict(arrowstyle='->'))</code>"],
        ]))))

    S.append(("style", "Style", section("style", "Appearance", "Styles, rcParams and colours", code("""
        plt.rcParams.update({'font.size': 11, 'axes.grid': True, 'grid.linestyle': '--',
                             'grid.alpha': 0.4, 'errorbar.capsize': 3, 'savefig.dpi': 300})
        plt.style.use('default')        # reset; plt.style.available lists built-in styles
        """, "python", "style.py")
        + prose("Use perceptually uniform colormaps (<code>viridis</code>, <code>magma</code>, <code>cividis</code>) for "
                "data, and a diverging one (<code>RdBu</code>, <code>berlin</code>) when values have a meaningful zero. "
                "The full plotting guide is on the <a href=\"py-plotting.html\">plotting page</a>.")
        + callout("gotcha", "Saving for reports", "Save as PDF for line plots (sharp at any zoom) and PNG at 300 dpi for "
                  "images. <code>bbox_inches='tight'</code> trims white space. Call <code>savefig</code> before "
                  "<code>plt.show()</code>, which clears the figure in scripts."))))

    S.append(("animation", "Animation", section("animation", "Motion", "Animation", prose(
        "<code>matplotlib.animation.FuncAnimation</code> calls an update function for each frame; the full course is in "
        "the <a href=\"animation.html\">Animation</a> section.")
        + docs("https://matplotlib.org/stable/", "matplotlib.org"))))
    reg(2, "Python libraries · plotting", "<em>Matplotlib</em>", "Figures and axes, the object-oriented pattern, styles and colormaps, and saving figures for reports.", S)


# ================================================================ pandas
def pandas_page():
    S = []
    S.append(("about", "What it is", section("about", "Overview", "What pandas is", prose(
        "pandas provides the <b>DataFrame</b>: a table with named columns (each a <b>Series</b>) and an index. It is the "
        "easiest way to read messy CSV and Excel files, select and transform columns, group data and write tables out "
        "again. Numerical work then usually continues in NumPy via <code>df['col'].to_numpy()</code>.")
        + code("pip install pandas", "bash", "Terminal") + code("import pandas as pd", "python", "import"))))

    S.append(("read", "Reading files", section("read", "Input", "Reading files", code("""
        df = pd.read_csv('data/run1.csv')                        # header row used as column names
        df = pd.read_csv('data/scope.csv', skiprows=2, names=['t', 'V1', 'V2'])
        df = pd.read_csv('data/eu.csv', sep=';', decimal=',')    # European number format
        df = pd.read_excel('data/log.xlsx', sheet_name='Run 3')   # needs openpyxl

        df.head(); df.info(); df.describe()                       # first look
        """, "python", "read.py")
        + callout("gotcha", "Numbers read as text", "If a column contains a stray string (units, 'N/A'), pandas reads it "
                  "as text. <code>pd.to_numeric(df['V'], errors='coerce')</code> turns bad entries into NaN."))))

    S.append(("select", "Selecting & new columns", section("select", "Core idea", "Selecting rows and columns", code("""
        df['V']                     # one column (a Series)
        df[['t', 'V']]              # several columns
        df.loc[df['T'] > 300, 'V']  # rows by condition, column by name
        df.iloc[0:10, 1]            # rows and columns by position

        df['V_err'] = 0.01 * df['V'] + 0.005          # new column from others
        df = df.dropna(subset=['V'])                  # drop rows with missing V
        df = df.sort_values('t')
        """, "python", "select.py"))))

    S.append(("group", "Grouping & output", section("group", "Summaries", "Grouping, summaries and output", code("""
        summary = df.groupby('sample')['T1'].agg(['mean', 'std', 'count'])

        stacked = pd.concat([degC, kelvin, sigma], axis=1, keys=['°C', 'K', 'σ(°C)'])
        stacked['K']                                   # every sensor in kelvin

        summary.to_csv('results/T1_summary.csv')
        print(summary.to_latex(float_format='%.3g'))  # a LaTeX tabular to paste into Overleaf
        """, "python", "group.py")
        + table(["Method", "Does"], [
            ["<code>groupby(...).agg</code>", "Statistics per group"],
            ["<code>pd.concat</code>, <code>merge</code>", "Combine tables by rows/columns or by a key"],
            ["<code>pivot_table</code>", "Reshape long data into a grid"],
            ["<code>rolling(n).mean()</code>", "Moving averages"],
            ["<code>to_csv</code>, <code>to_latex</code>, <code>to_excel</code>", "Write results"],
        ])
        + docs("https://pandas.pydata.org/docs/", "pandas.pydata.org/docs"))))
    reg(3, "Python libraries · tables", "<em>pandas</em>", "DataFrames: reading messy files, selecting and transforming columns, grouping, and writing tables for reports.", S)


# ================================================================ astropy (sections reused from the coding module)
def astropy_page(sections):
    S = [("about", "What it is", section("about", "Overview", "What astropy is", prose(
        "<code>astropy</code> is the core package of Python astronomy. Most astronomy tools, lightkurve included, are "
        "built on it. The four parts used most are units and constants, times, FITS files and sky coordinates.")
        + code("pip install astropy", "bash", "Terminal")))]
    S += [s for s in sections if s[0] != "why"]
    S.append(("ref", "Key modules", section("ref", "Reference", "Key modules",
        table(["Module", "Does"], [
            ["<code>astropy.units</code>, <code>astropy.constants</code>", "Quantities with units; physical constants"],
            ["<code>astropy.time</code>", "JD, MJD, BJD; UTC/TDB time scales"],
            ["<code>astropy.io.fits</code>", "Read and write FITS images and tables"],
            ["<code>astropy.table</code>", "Tables with units; read many formats"],
            ["<code>astropy.coordinates</code>", "Sky positions, separations, frames"],
            ["<code>astropy.timeseries</code>", "Lomb–Scargle and BLS periodograms"],
            ["<code>astropy.modeling.models.BlackBody</code>", "Planck function with units"],
        ])
        + docs("https://docs.astropy.org/en/stable/", "docs.astropy.org"))))
    reg(4, "Python libraries · astronomy", "<em>astropy</em>", "Units that check your algebra, astronomical time scales, FITS files and sky coordinates.", S)


# ================================================================ lightkurve
LK_DOWNLOAD = r'''
import numpy as np
import lightkurve as lk

search = lk.search_lightcurve('WASP-18', mission='TESS', author='SPOC', exptime=120)
print(search)                          # a table of every available sector

lcs = search.download_all()            # cadences with bad QUALITY flags are dropped by default
lc = lcs.stitch()                      # normalise each sector and join them
lc.plot()
'''

LK_CLEAN = r'''
lc = lc.remove_nans()
# clip only UPWARD outliers (cosmic rays, flares): a symmetric clip would delete transits
lc = lc.remove_outliers(sigma_upper=4, sigma_lower=50)

# mask transits so the detrending ignores them
in_transit = lc.create_transit_mask(period=P, transit_time=t0, duration=1.5 * duration)
flat = lc.flatten(window_length=1441, mask=in_transit)    # 1441 x 2 min ~ 2 days
'''

LK_BLS = r'''
pg = lc.to_periodogram(method='bls', period=np.linspace(0.5, 10, 20000), duration=[0.05, 0.08, 0.12])
P = pg.period_at_max_power.value
t0 = pg.transit_time_at_max_power.value
duration = pg.duration_at_max_power.value
print(f'P = {P:.5f} d, t0 = {t0:.4f}, duration = {duration * 24:.2f} h')

folded = flat.fold(period=P, epoch_time=t0)
folded.scatter(alpha=0.1)
folded.bin(time_bin_size=0.005).plot()      # 0.005 d ~ 7 minutes
'''


def lightkurve_page():
    S = []
    S.append(("about", "What it is", section("about", "Overview", "What lightkurve does", prose(
        "lightkurve searches the MAST archive for Kepler, K2 and TESS data, downloads light curves and target pixel files, "
        "and provides cleaning, folding, binning and periodograms. A <code>LightCurve</code> behaves like a table with "
        "<code>time</code> (an astropy Time in BTJD/BKJD), <code>flux</code> and <code>flux_err</code> columns.")
        + code("pip install lightkurve", "bash", "Terminal") + code("import lightkurve as lk", "python", "import"))))
    S.append(("download", "Download", section("download", "Step 1", "Search and download",
        code(LK_DOWNLOAD, "python", "download.py")
        + table(["Choice", "Options", "Advice"], [
            ["<code>author</code>", "SPOC (2-min targets), TESS-SPOC and QLP (full-frame images)", "SPOC 2-min when available"],
            ["<code>exptime</code>", "20, 120, 200, 600, 1800 s", "120 s for bright stars"],
            ["Flux column", "<code>pdcsap_flux</code> (default) or <code>sap_flux</code>", "Compare both: PDC can alter long-period signals"],
        ]))))
    S.append(("clean", "Clean & detrend", section("clean", "Step 2", "Clean and detrend",
        code(LK_CLEAN, "python", "clean.py")
        + callout("gotcha", "flatten removes phase curves", "<code>flatten</code> divides out a smooth trend, which is fine "
                  "for transits but also removes signals on the orbital timescale. For phase curves, fit a slow polynomial "
                  "per segment together with the astrophysical model instead (see <a href=\"diss-models.html#systematics\">systematics</a>)."))))
    S.append(("period", "Periodograms", section("period", "Step 3", "Periodograms and folding",
        code(LK_BLS, "python", "period.py")
        + prose("The from-scratch version of BLS is on the <a href=\"py-signals.html#bls\">signals page</a>."))))
    S.append(("objects", "Objects", section("objects", "Reference", "Main objects and methods",
        table(["Object / method", "Does"], [
            ["<code>search_lightcurve</code>, <code>search_targetpixelfile</code>", "Query MAST; returns a SearchResult table"],
            ["<code>LightCurve.normalize()</code>, <code>.remove_nans()</code>, <code>.remove_outliers()</code>", "Basic cleaning"],
            ["<code>.flatten()</code>, <code>.create_transit_mask()</code>", "Detrending with masked transits"],
            ["<code>.fold()</code>, <code>.bin()</code>", "Phase-fold and bin"],
            ["<code>.to_periodogram(method='ls' or 'bls')</code>", "Lomb–Scargle or box least squares"],
            ["<code>TargetPixelFile.to_lightcurve(aperture_mask=...)</code>", "Custom apertures from pixel data"],
            ["<code>.to_pandas()</code>, <code>.time.value</code>, <code>.flux.value</code>", "Plain arrays and tables"],
        ])
        + docs("https://lightkurve.github.io/lightkurve/", "lightkurve.github.io"))))
    reg(5, "Python libraries · TESS & Kepler", "<em>lightkurve</em>", "Search, download, clean, fold and analyse Kepler and TESS light curves.", S, maths=False)


# ================================================================ batman
BATMAN = r'''
import numpy as np
import batman

params = batman.TransitParams()
params.t0 = 0.0             # time of mid-transit (days)
params.per = 0.94           # orbital period (days)
params.rp = 0.097           # Rp / R*
params.a = 3.5              # a / R*
params.inc = 84.0           # inclination (degrees)
params.ecc = 0.0
params.w = 90.0             # argument of periastron (degrees)
params.limb_dark = 'quadratic'
params.u = [0.35, 0.25]
params.fp = 380e-6          # planet-to-star flux ratio (eclipse depth)
params.t_secondary = params.per / 2

t = np.linspace(-0.1, 1.0, 5000)
transit = batman.TransitModel(params, t).light_curve(params)
eclipse = batman.TransitModel(params, t, transittype='secondary').light_curve(params)
'''


def batman_page():
    S = []
    S.append(("about", "What it is", section("about", "Overview", "What batman does", prose(
        "batman computes transit light curves analytically (Mandel &amp; Agol) for any limb-darkening law, and secondary "
        "eclipses for a uniformly bright planet disc. It is fast enough to be called thousands of times inside an MCMC fit.")
        + code("pip install batman-package", "bash", "Terminal")
        + code("import batman", "python", "import (the pip name differs from the import name)"))))
    S.append(("example", "Transit & eclipse", section("example", "Usage", "Transit and secondary eclipse", code(BATMAN, "python", "transit_model.py")
        + table(["Parameter", "Meaning"], [
            ["<code>t0</code>, <code>per</code>", "Mid-transit time and period"],
            ["<code>rp</code>", "\\(R_p/R_\\star\\)"],
            ["<code>a</code>, <code>inc</code>", "\\(a/R_\\star\\) and inclination in degrees"],
            ["<code>ecc</code>, <code>w</code>", "Eccentricity and argument of periastron"],
            ["<code>limb_dark</code>, <code>u</code>", "'uniform', 'linear', 'quadratic', 'nonlinear', ... and their coefficients"],
            ["<code>fp</code>, <code>t_secondary</code>", "Eclipse depth and time (for <code>transittype='secondary'</code>)"],
        ]))))
    S.append(("fitting", "In a fit", section("fitting", "Fitting", "Using batman inside a fit", code("""
        m = batman.TransitModel(params, t)          # set up ONCE (slow part)

        def model(theta):
            params.rp, params.a, params.inc = theta
            return m.light_curve(params)            # fast: reuse m with new parameters
        """, "python", "fit_model.py")
        + callout("gotcha", "Long cadences", "For 10- or 30-minute data, average the model over each exposure: "
                  "<code>batman.TransitModel(params, t, supersample_factor=7, exp_time=30/60/24)</code>.")
        + callout("tip", "Phase curves", "batman provides the transit and eclipse shapes; the sinusoidal phase variation is "
                  "added separately (see the <a href=\"diss-models.html#harmonic\">harmonic model</a>).")
        + docs("https://lkreidberg.github.io/batman/docs/html/index.html", "batman documentation"))))
    reg(6, "Python libraries · transit models", "<em>batman</em>", "Fast analytic transit and secondary-eclipse models for fitting exoplanet light curves.", S)


# ================================================================ emcee
EMCEE = r'''
import numpy as np
import emcee
import corner

def log_prior(theta):
    F0, A, delta = theta
    if 0 < A < 1e-3 and -np.pi < delta < np.pi:
        return 0.0
    return -np.inf

def log_posterior(theta, phase, flux, err):
    lp = log_prior(theta)
    if not np.isfinite(lp):
        return -np.inf
    F0, A, delta = theta
    model = 1 + F0 - A * np.cos(2 * np.pi * phase + delta)
    return lp - 0.5 * np.sum(((flux - model) / err)**2)

ndim, nwalkers = 3, 32
p0 = np.array([150e-6, 100e-6, 0.0]) + np.array([1e-6, 1e-6, 1e-3]) * np.random.randn(nwalkers, ndim)

sampler = emcee.EnsembleSampler(nwalkers, ndim, log_posterior, args=(phase, flux, err))
sampler.run_mcmc(p0, 5000, progress=True)
print('acceptance:', sampler.acceptance_fraction.mean())
print('autocorrelation times:', sampler.get_autocorr_time())

flat = sampler.get_chain(discard=1000, thin=10, flat=True)
corner.corner(flat, labels=['F0', 'A', 'delta'], quantiles=[0.16, 0.5, 0.84], show_titles=True)
'''


def emcee_page():
    S = []
    S.append(("about", "What it is", section("about", "Overview", "What emcee does", prose(
        "emcee samples a probability distribution (usually a posterior) with an <b>ensemble</b> of walkers. Each walker "
        "proposes moves along the line to another walker (the affine-invariant stretch move), so the ensemble adapts to "
        "correlated and differently scaled parameters without tuning. <code>corner</code> plots the result: each "
        "parameter's distribution and every pair's correlation.")
        + code("pip install emcee corner", "bash", "Terminal"))))
    S.append(("example", "Phase-curve fit", section("example", "Usage", "Fitting a phase curve", code(EMCEE, "python", "mcmc_emcee.py")
        + prose("The same fit written from scratch (Metropolis–Hastings) is on the "
                "<a href=\"py-fitting.html#mcmc-scratch\">fitting page</a>, with its corner plot."))))
    S.append(("checks", "Checks", section("checks", "Good practice", "Checking an MCMC run",
        table(["Check", "Target"], [
            ["Walkers", "At least 2 × number of parameters; 32–64 is typical"],
            ["Acceptance fraction", "Roughly 0.2–0.5"],
            ["Autocorrelation time \\(\\tau\\)", "Chain length ≳ 50 \\(\\tau\\); discard a few \\(\\tau\\) as burn-in"],
            ["Trace plots", "<code>sampler.get_chain()</code> per parameter should look like stationary noise"],
            ["Result", "Median with 16th and 84th percentiles, e.g. \\(158^{+5}_{-6}\\) ppm"],
        ])
        + callout("gotcha", "Starting positions", "Start walkers in a small ball around a sensible solution (e.g. the "
                  "least-squares result). Walkers that start where <code>log_prob</code> is <code>-inf</code> never move.")
        + docs("https://emcee.readthedocs.io/", "emcee.readthedocs.io"))))
    reg(7, "Python libraries · MCMC", "<em>emcee</em> &amp; corner", "Ensemble MCMC sampling for parameter uncertainties, and corner plots of the results.", S)


def build(astropy_sections):
    numpy_page(); scipy_page(); mpl_page(); pandas_page(); astropy_page(astropy_sections)
    lightkurve_page(); batman_page(); emcee_page()
