from common import *


def build(collect=False):
    S = []

    # ------------------------------------------------------------------ setup
    S.append(("setup", "Notebook setup", section("setup", "Setup", "Notebook setup", prose(
        "One Jupyter notebook per experiment (VS Code with a project virtual environment works well). "
        "The first cell is usually the same: NumPy, pandas, Matplotlib and SciPy's <code>curve_fit</code>, "
        "plus a bigger default figure size so plots are readable while working.")
        + code("""
            import numpy as np
            import pandas as pd
            import matplotlib.pyplot as plt
            from scipy.optimize import curve_fit

            plt.rcParams['figure.figsize'] = [10, 6]
            """, "python", "first cell of every lab notebook")
        + prose("Extra imports depend on the lab:")
        + table(["Import", "Used for", "Labs"], [
            ["<code>from scipy.stats import linregress</code>", "Quick straight-line fits with slope error", "Surface tension"],
            ["<code>from scipy.signal import find_peaks</code>", "Locating spectral lines and maxima", "CCD, Diffraction"],
            ["<code>from scipy.special import j1</code>", "Bessel function for the Airy pattern", "Diffraction"],
            ["<code>from astropy.io import fits</code>", "Reading telescope/CCD images", "CCD, Astronomical imaging"],
            ["<code>from photutils... import ...</code>", "Finding stars, aperture photometry", "Astronomical imaging"],
            ["<code>from astropy.timeseries import LombScargle</code>", "Periods from unevenly sampled data", "Astronomical imaging (TESS)"],
            ["<code>from glob import glob</code>", "Grabbing every file matching a pattern", "CCD, Astronomical imaging"],
            ["<code>from matplotlib.collections import PolyCollection</code>", "3D waterfall plots", "Newton's cooling"],
            ["<code>import scienceplots</code>", "Journal-style plot theme", "Modulus of Rigidity, Electronics"],
        ])
        + callout("tip", "Make notebooks portable", "Long absolute paths (e.g. into OneDrive) break on any "
                  "other computer. Keeping the data in a <code>data</code> folder next to the notebook and using short "
                  "relative paths fixes that:"
                  + code("""
                      df = pd.read_csv('data/NMR_raw - glycerin (T1).csv')      # relative to the notebook
                      files = sorted(glob('data/Surface_Tension_Raw - *.csv'))
                      """, "python")))))

    # ------------------------------------------------------------------ loading
    S.append(("loading", "Loading data", section("loading", "02 · Data", "Loading data",
        "<h3>One sample per dictionary entry</h3>"
        + prose("A reliable pattern: a dictionary of <i>label → file</i>, one loop to load them all, "
                "and column names that include their units. Every later step can then loop over "
                "<code>data.items()</code> instead of repeating code per sample.")
        + code("""
            samples = {
                'Light Mineral Oil': 'NMR_raw - light mineral oil (T1).csv',
                'Heavy Mineral Oil': 'NMR_raw - heavy mineral oil (T1).csv',
                'Glycerin':          'NMR_raw - glycerin (T1).csv',
            }

            data = {}
            for name, path in samples.items():
                df = pd.read_csv(path)
                df.columns = ['tau (ms)', 'amplitude (V)', 'V_err']   # units in the names
                df['tau (s)'] = df['tau (ms)'] / 1000                 # converting to s
                data[name] = df

            data['Glycerin'].head()
            """, "python", "NMR: loading three samples")
        + "<h3>Cleaning a messy spreadsheet export</h3>"
        + prose("Lab spreadsheets mix numbers, notes and constants in one sheet. This loader from the surface tension "
                "lab strips stray spaces, turns anything non-numeric into <code>NaN</code>, keeps only real data rows "
                "and pulls labelled constants (like <code>h</code> and <code>l</code>) out of the last column.")
        + code("""
            def load(filename):
                raw = pd.read_csv(filename)
                raw.columns = [c.strip() for c in raw.columns]          # stray spaces in headers
                f  = pd.to_numeric(raw['frequency (Hz)'], errors='coerce')  # words/blanks -> NaN
                d1 = pd.to_numeric(raw['d1 (mm)'], errors='coerce')
                df = raw.loc[f.notna() & d1.notna(),
                             ['frequency (Hz)', 'd1 (mm)', 'd2 (mm)', 'd3 (mm)']].astype(float)
                df.columns = ['f', 'd1_mm', 'd2_mm', 'd3_mm']
                df = df.reset_index(drop=True)

                # constants stored as "label" then value underneath, in the last column
                last = raw['h (m)'].tolist()
                consts = {'h': float(last[0])}
                for i, j in enumerate(last[:-1]):
                    if isinstance(j, str) and not j.replace('.', '', 1).isdigit():
                        nxt = last[i + 1]
                        if pd.notna(nxt) and str(nxt).strip():
                            consts[j.strip()] = float(nxt)
                return df, consts
            """, "python", "surface tension: robust CSV loader")
        + "<h3>Plain text files and many files at once</h3>"
        + code("""
            # whitespace-separated text from the oscilloscope / signal analyser
            ex7 = np.loadtxt('ex7.txt', skiprows=1)        # skip the header line
            freq, gain = ex7[:, 0], ex7[:, 1]

            # or unpack columns straight into variables
            freq, amp = np.loadtxt('brass 60C', unpack=True)

            # every file matching a pattern, in a predictable order
            from glob import glob
            mercury = sorted(glob('mercury_*.fit'))
            """, "python", "np.loadtxt and glob")
        + callout("gotcha", None, "<code>glob</code> returns files in whatever order the operating system gives them. "
                  "In the CCD lab the bias list came back as 031, 038, 039, 030… Always wrap it in <code>sorted()</code> "
                  "when order matters (pairs of frames, time series).")
        + callout("tip", "Keep errors with the data", "Store error columns right next to the data (<code>V_err</code>, <code>σ(°C)</code>) so "
                  "they travel with it through every function. For many sensors, stack °C, K and σ into one "
                  "DataFrame with <code>pd.concat([...], axis=1, keys=['°C', 'K', 'σ(°C)'])</code>, so "
                  "<code>df['K']</code> gives every thermocouple in kelvin."))))

    # ------------------------------------------------------------------ fitting
    S.append(("fitting", "Fitting", section("fitting", "03 · Fitting", "Fitting models to data",
        "<h3>curve_fit, piece by piece</h3>"
        + code("""
            def model(x, a, b):              # x FIRST, then the parameters to fit
                return a * np.exp(-x / b)

            popt, pcov = curve_fit(model, x, y,
                                   p0=[y[0], 20],          # starting guesses
                                   sigma=y_err,            # error bar on each point
                                   absolute_sigma=True)    # treat sigma as real units

            perr = np.sqrt(np.diag(pcov))    # 1-sigma uncertainties on each parameter
            a, b = popt
            a_err, b_err = perr
            print(f'b = {b:.2f} ± {b_err:.2f}')
            """, "python", "the anatomy of a fit")
        + table(["Piece", "What it is"], [
            ["<code>popt</code>", "Best-fit parameters, in the order they appear in the model's signature"],
            ["<code>pcov</code>", "Covariance matrix: diagonal = variances, off-diagonal = how parameters move together"],
            ["<code>np.sqrt(np.diag(pcov))</code>", "Standard errors of the parameters"],
            ["<code>sigma</code>", "Uncertainty on each y value. Without it every point counts equally"],
            ["<code>absolute_sigma=True</code>", "Use your error bars as they are. With <code>False</code> (default), errors are rescaled by the scatter of the data (\\(\\chi^2_\\nu\\)), which is what you want only if you don't trust your error bars"],
            ["<code>p0</code>", "Starting guesses. Essential for exponentials, Gaussians and Lorentzians"],
        ])
        + callout("gotcha", "The x-first rule", "<code>curve_fit</code> always passes x as the <b>first</b> argument. In "
                  "older notebooks the model was written <code>def fit(m, x, c): return m*x + c</code>. It only worked because "
                  "multiplication doesn't care about order: the variable called <code>m</code> was secretly x, and "
                  "<code>popt[0]</code> was really the slope stored in <code>x</code>. Any non-linear model written this way "
                  "would silently give nonsense. Always write <code>def linear(x, m, c)</code>.")
        + "<h3>Good starting guesses (p0)</h3>"
        + prose("Read guesses straight off the data rather than typing numbers in. From the Modulus of Rigidity "
                "resonance fits and the RC circuit decay:")
        + code("""
            # Lorentzian resonance: peak position, rough width, area, baseline
            p0 = [f[np.argmax(amp)], 0.5, (amp.max() - amp.min()) * 0.5, amp.min()]

            # exponential approach to a final value: V(t) = V_inf - A exp(-t/tau)
            V_inf_guess = np.mean(v[-50:])          # average of the last 50 points
            p0 = (V_inf_guess, v[0] - V_inf_guess, 0.01)

            # Gaussian line: height, centre, width, offset
            p0 = [y.max(), x[np.argmax(y)], 1, y.min()]
            """, "python", "data-driven p0")
        + "<h3>Common lab models</h3>"
        + table(["Model", "Formula", "Lab"], [
            ["Straight line", "\\(y = mx + c\\)", "Compton, calibrations, linearised NMR"],
            ["Exponential to an asymptote", "\\(V(t) = V_\\infty - A e^{-t/\\tau}\\)", "Electronics (RC)"],
            ["Exponential decay", "\\(M(t) = M_0 e^{-t/T_2}\\)", "NMR, Muon"],
            ["Gaussian", "\\(a\\,e^{-(x-x_0)^2/2\\sigma^2} + c\\)", "CCD spectral lines"],
            ["Lorentzian", "\\(y_0 + \\dfrac{2A}{\\pi}\\dfrac{w}{4(x-x_0)^2 + w^2}\\)", "Modulus of Rigidity"],
            ["Log-linear", "\\(\\ln[T(z)-T_R] = \\ln A - \\beta z\\)", "Newton's cooling"],
            ["Power law (log-log)", "\\(\\ln\\omega = \\tfrac32\\ln k + \\tfrac12\\ln(\\sigma/\\rho)\\)", "Surface tension"],
        ])
        + code("""
            def linear(x, m, c):
                return m * x + c

            def exp_model(t, Vinf, A, tau):
                return Vinf - A * np.exp(-t / tau)

            def gaussian(x, a, x0, sigma, offset):
                return a * np.exp(-(x - x0)**2 / (2 * sigma**2)) + offset

            def lorentz_fit(x, x0, w, A, y0):
                # x0 = peak, w = full width at half max, A = area, y0 = baseline
                return y0 + (2 * A / np.pi) * w / (4 * (x - x0)**2 + w**2)
            """, "python", "models.py")
        + "<h3>Linearise or fit directly?</h3>"
        + prose("For NMR, \\(T_1\\) can be found by linearising the inversion-recovery curve and fitting a line, and "
                "\\(T_2\\) by taking logs of the echo heights. Both work, but each changes the error bars:")
        + pair(r"""
            \ln\!\left(\frac{M_{eq} - M(\tau)}{2M_{eq}}\right) = -\frac{\tau}{T_1}
            \qquad
            \sigma_{\ln y} = \frac{\sigma_y}{y}
            """, "\\[\\ln\\!\\left(\\frac{M_{eq} - M(\\tau)}{2M_{eq}}\\right) = -\\frac{\\tau}{T_1}\\]"
                 "\\[\\sigma_{\\ln y} = \\frac{\\sigma_y}{y}\\]", title="what linearising does")
        + table(["Approach", "Pros", "Cons"], [
            ["Linearise + straight line", "Always converges; slope is easy to interpret; shows deviations from the model as curvature",
             "Points near zero blow up (log of small or negative numbers); need to propagate errors into log space"],
            ["Fit the curve directly", "Uses the error bars as measured; no bias from transforming", "Needs good starting guesses"],
        ])
        + callout("mine", "Two methods, one answer?", "In an NMR measurement, \\(T_1\\) found two ways (linearised fit and the "
                  "zero-crossing, \\(\\tau_{null} = T_1\\ln 2\\)). disagreed by up to 4 ms while each had ~0.1 ms "
                  "uncertainty, which showed that systematic effects dominate. Using two methods is one of the best "
                  "checks you can do.")
        + "<h3>Quick straight lines: polyfit and linregress</h3>"
        + code("""
            # numpy: slope and intercept (add cov=True to get uncertainties)
            (m, c), cov = np.polyfit(x, y, 1, cov=True)
            m_err, c_err = np.sqrt(np.diag(cov))

            # scipy: slope, intercept, r value and the slope's standard error in one go
            from scipy.stats import linregress
            fit = linregress(k**3, omega**2 * rho)
            sigma, sigma_err = fit.slope, fit.stderr
            """, "python", "two shortcuts")
        + callout("gotcha", None, "Neither <code>polyfit</code> nor <code>linregress</code> uses your error bars "
                  "(<code>polyfit</code> takes weights <code>w = 1/sigma</code>, not sigma). If points have different "
                  "uncertainties, use <code>curve_fit</code> with <code>sigma=</code>.")
        + "<h3>Fitting only part of the data</h3>"
        + code("""
            # only the mid-frequency range where the skin-depth model holds
            sel = slice(5, 12)
            m, c = np.polyfit(x[sel], y[sel], 1)

            # or select by value, e.g. points near the zero crossing
            near0 = np.abs(amp) < 5
            popt, pcov = curve_fit(linear, tau[near0], amp[near0], sigma=err[near0], absolute_sigma=True)
            """, "python", "restricting the fit range")
        + "<h3>Errors on x as well as y</h3>"
        + prose("<code>curve_fit</code> ignores x errors completely, even when they are plotted (Compton angles, "
                "Ramsauer voltages). When x errors matter, orthogonal distance regression handles both:")
        + code("""
            from scipy.odr import ODR, Model, RealData

            def line_odr(B, x):              # careful: ODR wants parameters FIRST, then x
                return B[0] * x + B[1]

            out = ODR(RealData(x, y, sx=x_err, sy=y_err), Model(line_odr), beta0=[1.0, 0.0]).run()
            m, c = out.beta
            m_err, c_err = np.sqrt(np.diag(out.cov_beta))   # unscaled, like absolute_sigma=True
            """, "python", "scipy.odr for x and y errors")
        + "<h3>Is it a good fit? Reduced chi-squared</h3>"
        + pair(r"\chi^2_\nu = \frac{1}{N - p}\sum_i \left(\frac{y_i - f(x_i)}{\sigma_i}\right)^2",
               "\\[\\chi^2_\\nu = \\frac{1}{N - p}\\sum_i \\left(\\frac{y_i - f(x_i)}{\\sigma_i}\\right)^2\\]")
        + code("""
            def reduced_chi2(y, y_fit, sigma, n_params):
                chi2 = np.sum(((y - y_fit) / sigma)**2)
                return chi2 / (len(y) - n_params)
            """, "python")
        + table(["\\(\\chi^2_\\nu\\)", "Meaning"], [
            ["≈ 1", "Model and error bars are consistent"],
            ["≫ 1", "Model is wrong, or error bars are too small (e.g. systematic effects not included)"],
            ["≪ 1", "Error bars are too large (over-estimated)"],
        ]))))

    # ------------------------------------------------------------------ errors
    S.append(("errors", "Uncertainties", section("errors", "04 · Uncertainties", "Propagating uncertainties",
        "<h3>The rules</h3>"
        + table(["Result", "Uncertainty"], [
            ["\\(z = x \\pm y\\)", "\\(\\sigma_z = \\sqrt{\\sigma_x^2 + \\sigma_y^2}\\)"],
            ["\\(z = xy\\) or \\(x/y\\)", "\\(\\dfrac{\\sigma_z}{|z|} = \\sqrt{\\left(\\dfrac{\\sigma_x}{x}\\right)^2 + \\left(\\dfrac{\\sigma_y}{y}\\right)^2}\\)"],
            ["\\(z = x^n\\)", "\\(\\dfrac{\\sigma_z}{|z|} = |n|\\dfrac{\\sigma_x}{|x|}\\)"],
            ["\\(z = \\ln x\\)", "\\(\\sigma_z = \\dfrac{\\sigma_x}{x}\\)"],
            ["\\(z = e^{x}\\)", "\\(\\sigma_z = z\\,\\sigma_x\\)"],
            ["\\(z = 1/m\\) (e.g. \\(T = -1/\\text{slope}\\))", "\\(\\sigma_z = \\dfrac{\\sigma_m}{m^2}\\)"],
            ["General \\(f(x_1, x_2, \\dots)\\)", "\\(\\sigma_f^2 = \\sum_i \\left(\\dfrac{\\partial f}{\\partial x_i}\\right)^2\\sigma_i^2 + 2\\sum_{i&lt;j}\\dfrac{\\partial f}{\\partial x_i}\\dfrac{\\partial f}{\\partial x_j}\\,\\mathrm{cov}(x_i, x_j)\\)"],
        ])
        + "<h3>By hand, term by term</h3>"
        + prose("Surface tension: \\(k = \\pi h d / \\lambda(h^2 + l^2)\\) depends on three measured lengths, so take the "
                "partial derivative with respect to each and add in quadrature.")
        + code("""
            k = np.pi * h * d / (lam * (h**2 + l**2))

            dk_dd = np.pi * h / (lam * (h**2 + l**2))
            dk_dh = np.pi * d * (l**2 - h**2) / (lam * (h**2 + l**2)**2)
            dk_dl = -2 * np.pi * d * h * l / (lam * (h**2 + l**2)**2)

            dk = np.sqrt((dk_dd * dd)**2 + (dk_dh * dh)**2 + (dk_dl * dl)**2)
            x_err = 3 * k**2 * dk            # error on k^3, for the x axis
            """, "python", "surface tension: partial derivatives")
        + "<h3>When parameters are correlated: use the covariance</h3>"
        + prose("The slope and intercept of a fit are almost always correlated. If a result uses both, ignoring "
                "<code>pcov[0, 1]</code> gives the wrong error. Two ways to handle it:")
        + code("""
            # Newton's cooling: thermocouple calibration T = mV + c
            # sigma_T^2 = V^2 sigma_m^2 + sigma_c^2 + 2 V cov(m, c) + m^2 sigma_V^2
            def volt_to_C_err(v, v_err=0.0):
                T = v * slopes + intercs
                var = (v**2) * slopes_err**2 + intercs_err**2 + 2 * v * mccov_TC + slopes**2 * v_err**2
                return T, np.sqrt(var)
            """, "python", "calibration with covariance")
        + code("""
            # NMR zero crossing: tau_null = -c/m depends on BOTH m and c
            m, c = popt
            tau_null = -c / m
            J = np.array([c / m**2, -1 / m])          # [d tau/dm, d tau/dc]
            tau_null_err = np.sqrt(J @ pcov @ J)      # J · Cov · J^T
            T1, T1_err = tau_null / np.log(2), tau_null_err / np.log(2)
            """, "python", "the Jacobian way (works for any function)")
        + callout("why", "Why J · Cov · Jᵀ?", "It's the general formula in the table above written as matrices. The "
                  "diagonal of <code>pcov</code> gives the squared-derivative terms and the off-diagonal gives the "
                  "covariance terms, all at once. Works for any number of parameters.")
        + code("""
            # Ramsauer-Townsend: where two fitted lines cross, x = (c2 - c1)/(m1 - m2)
            Vc = (c2 - c1) / (m1 - m2)
            M = m1 - m2
            Vc_var = (1 / M**2) * (var_c1 + var_c2 + Vc**2 * var_m1 + Vc**2 * var_m2
                                   + 2 * Vc * cov_m1c1 + 2 * Vc * cov_m2c2)
            Vc_err = np.sqrt(Vc_var)
            """, "python", "intersection of two fitted lines")
        + "<h3>Monte Carlo: when the algebra gets ugly</h3>"
        + prose("For the entropy production in Newton's cooling, the analytical propagation through sums of differences "
                "of inverse temperatures was hopeless. Monte Carlo propagation is simpler: jiggle every input by its "
                "uncertainty, recompute, repeat a few hundred times, and take the spread.")
        + code("""
            def entropy_mcunc(df, TL, unc_TL, Troom, Terr, l, beta, unc_beta, n_trials=500, seed=0):
                rng = np.random.default_rng(seed)               # seeded = reproducible
                T_meas, unc_T = df['°C'].values, df['σ(°C)'].values
                nt, m = T_meas.shape
                diS_trials = np.empty((n_trials, nt))
                deS_trials = np.empty((n_trials, nt))

                for k in range(n_trials):
                    T_sample = T_meas + rng.normal(0, unc_T) + 273.15   # noisy copy of the data, in K
                    T0 = rng.normal(TL, unc_TL) + 273.15
                    Tn = rng.normal(Troom, Terr) + 273.15
                    b = rng.normal(beta, unc_beta)
                    diS_trials[k], deS_trials[k] = entropies(T_sample, T0, Tn, l, b)

                return (diS_trials.mean(axis=0), diS_trials.std(axis=0),
                        deS_trials.mean(axis=0), deS_trials.std(axis=0))
            """, "python", "Monte Carlo error propagation")
        + code("""
            # the same idea in five lines, for any formula
            rng = np.random.default_rng(0)
            N = 10_000
            k_s   = rng.normal(k, dk, N)
            rho_s = rng.normal(rho, 0.005 * rho, N)
            gamma_s = rho_s * omega**2 / k_s**3
            print(f'gamma = {gamma_s.mean():.4f} ± {gamma_s.std():.4f}')
            """, "python", "minimal Monte Carlo")
        + "<h3>Statistical vs systematic</h3>"
        + prose("In the surface tension lab, \\(h\\) and \\(l\\) shift <i>every</i> point the same way, so their "
                "effect doesn't show up in the scatter or the fit error. Keep them separate and combine at the end:")
        + code("""
            fit = linregress(k**3, omega**2 * rho)
            sigma, fit_err = fit.slope, fit.stderr                          # statistical
            sys_h = 3 * abs(1 - 2 * h**2 / (h**2 + l**2)) * dh / h * sigma  # systematic, from h
            sys_l = 3 * (2 * l**2 / (h**2 + l**2)) * dl / l * sigma         # systematic, from l
            total = np.sqrt(fit_err**2 + sys_h**2 + sys_l**2 + (relunc_rho * sigma)**2)
            """, "python", "keeping the two kinds apart")
        + "<h3>Comparing with a literature value</h3>"
        + code("""
            pct_diff = abs(value - lit) / lit * 100
            z = abs(value - lit) / np.sqrt(err**2 + lit_err**2)   # how many combined sigmas apart
            print(f'{pct_diff:.1f}% from literature, {z:.1f} sigma')
            # z < 2: consistent;  z > 3: a real discrepancy worth discussing
            """, "python", "percentage difference and agreement")
        + callout("tip", None, "Saying a result is \"within uncertainty\" needs the z-score, not just the percentage. "
                  "Water's 70.9 ± 5.4 mN/m vs 72.7 mN/m is 2.5% off and only 0.3σ away, so it agrees. A 2.5% "
                  "difference with a 0.5% error bar would be a 5σ disagreement."))))

    # ------------------------------------------------------------------ plotting
    S.append(("plotting", "Plotting", section("plotting", "Plotting", "A consistent plot style",
        prose("A consistent look across a report: error bars with caps, dashed light grid, a fit drawn on "
              "a fine grid of x values, LaTeX-style labels with units, and one colour per sample that stays the same "
              "across every figure in a report.")
        + code("""
            fig, ax = plt.subplots(figsize=(10, 6))

            ax.errorbar(x, y, xerr=x_err, yerr=y_err, fmt='o', markersize=5, capsize=5,
                        color='tab:green', label='Data')
            x_fine = np.linspace(x.min(), x.max(), 300)          # smooth curve, not joined dots
            ax.plot(x_fine, model(x_fine, *popt), '-', color='tab:red', label='Fit')

            ax.set_xlabel(r'$\\tau$ (ms)')                         # raw string for LaTeX
            ax.set_ylabel(r'$\\ln\\left(\\dfrac{M_{eq}-M(\\tau)}{2M_{eq}}\\right)$')
            ax.legend(framealpha=0.6)
            ax.grid(True, linestyle='--', alpha=0.4)
            plt.tight_layout()
            plt.show()
            """, "python", "a typical figure")
        + "<h3>Data, fit and residuals</h3>"
        + code("""
            fig, (ax, axr) = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True,
                                          gridspec_kw={'height_ratios': [3, 1]})
            ax.errorbar(t, y, yerr=y_err, fmt='o', markersize=4, capsize=3, color='tab:green', label='Data')
            ax.plot(t_fine, decay(t_fine, *popt), '-', color='tab:red',
                    label=fr'Fit: $T_2$ = {popt[1]:.1f} ± {perr[1]:.1f} ms')
            ax.set_ylabel('Echo amplitude (V)')

            axr.errorbar(t, y - decay(t, *popt), yerr=y_err, fmt='o', markersize=4, capsize=3, color='tab:green')
            axr.axhline(0, color='grey', lw=0.8)
            axr.set_xlabel('2τ (ms)')
            axr.set_ylabel('Residual (V)')
            for a in (ax, axr):
                a.grid(True, linestyle='--', alpha=0.4)
            ax.legend()
            fig.tight_layout()
            """, "python", "two panels sharing the x axis")
        + fig("assets/fig/fit_residuals.png", "Illustrative data. Residuals scattered evenly around zero mean the model "
              "fits; a curve in the residuals (like the mineral-oil T₂ decays) means it doesn't.", "Data, fit and residuals plot")
        + "<h3>One panel per sample, same colours everywhere</h3>"
        + code("""
            colours = {'Light Mineral Oil': 'tab:blue', 'Heavy Mineral Oil': 'tab:orange', 'Glycerin': 'tab:green'}

            fig, axes = plt.subplots(1, 3, figsize=(15, 5))
            for ax, (name, res) in zip(axes, results.items()):
                tau_ms = res['tau_mask'] * 1000
                ax.errorbar(tau_ms, res['y_mask'], yerr=res['y_err_mask'], fmt='o', markersize=3,
                            capsize=2, color=colours[name], label='Data')
                tau_line = np.linspace(tau_ms.min(), tau_ms.max(), 200)
                ax.plot(tau_line, linear(tau_line / 1000, *res['popt']), '-', color='tab:red', label='Fit')
                ax.set_xlabel(r'$\\tau$ (ms)')
                ax.set_title(f"{name}\\nT1 = {res['T1']*1000:.1f} ± {res['T1_err']*1000:.1f} ms")
                ax.grid(True, linestyle='--', alpha=0.4)
                ax.legend()
            axes[0].set_ylabel(r'$\\ln\\left(\\dfrac{M_{eq}-M(\\tau)}{2M_{eq}}\\right)$')
            plt.tight_layout()
            """, "python", "NMR: subplots in a loop")
        + "<h3>Many datasets on one plot</h3>"
        + code("""
            # 7 liquids: distinct colours AND markers, so it works in black and white too
            colours = [c for j, c in enumerate(plt.cm.tab10.colors) if j not in (5, 7, 8)][:len(rows)]
            markers = 'osd^v<>'
            for i, row in enumerate(rows):
                ax.errorbar(x, y, fmt=markers[i % len(markers)], color=colours[i], label=row['Sample'])

            # 16 thermocouples: a colour map, sampled evenly
            colors = plt.cm.viridis(np.linspace(0, 1, 16))
            for i in range(16):
                ax.plot(t, T[:, i], color=colors[i], label=f'TCouple {i+1}')
            ax.legend(ncol=2, fontsize=8)
            """, "python", "colours and markers for many series")
        + fig("assets/fig/colormaps.png", "Same 16 curves. <code>jet</code> creates false bands (bright yellow/cyan) and "
              "isn't readable in greyscale or by colour-blind readers; <code>viridis</code> changes smoothly in "
              "brightness. Prefer viridis (or magma, cividis) to jet.", "jet vs viridis comparison")
        + "<h3>Log axes and frequency responses</h3>"
        + code("""
            gain_dB = 20 * np.log10(v_out / v_in)
            fig, ax = plt.subplots(2, 1, sharex=True)
            ax[0].semilogx(freq, gain_dB, label='Gain')
            ax[0].scatter(cutoff, -3, color='red', s=80, marker='x', zorder=4, label='-3 dB')
            ax[1].semilogx(freq, phase_deg)
            ax[0].grid(True, which='both', linestyle='--', alpha=0.4)   # which='both' adds minor log lines
            """, "python", "Bode plot (Electronics)")
        + fig("assets/fig/bode.png", "An RC high-pass filter: the −3 dB point found by interpolation (see Signals below) lands on \\(1/2\\pi RC\\).", "Bode plot")
        + "<h3>Images: CCD frames and FITS</h3>"
        + code("""
            # stretch by percentiles so a few hot pixels don't wash out the image
            vmin, vmax = np.percentile(img, [1, 99])
            plt.imshow(img, cmap='viridis', vmin=vmin, vmax=vmax, origin='lower')
            plt.colorbar(shrink=0.8)
            plt.axis('off')

            # a grid of frames to pick the best exposure
            fig, axes = plt.subplots(2, 5, figsize=(20, 8))
            for ax, file in zip(axes.flatten(), files[:10]):
                d = fits.getdata(file)
                ax.imshow(d, vmin=np.percentile(d, 1), vmax=np.percentile(d, 99))
                ax.set_title(file, fontsize=8)
                ax.axis('off')
            """, "python", "imshow habits")
        + callout("gotcha", None, "Astronomical images need <code>origin='lower'</code> so pixel (0, 0) is at the bottom "
                  "left, matching the coordinates that source finders return.")
        + "<h3>3D waterfall plots</h3>"
        + prose("To show many heating curves (e.g. thermocouples along a rod) side by side in depth, "
                "Each curve becomes a filled polygon placed at its position along the rod:")
        + code("""
            from matplotlib.collections import PolyCollection
            import matplotlib.colors as mcolors

            def waterfall(t, z, T, ax, cmap='viridis'):
                baseline = T.min() - 0.05 * (T.max() - T.min())      # floor just below the data
                norm = mcolors.Normalize(vmin=z.min(), vmax=z.max())
                for j in np.argsort(-z):                             # far curves first
                    verts = [(t[0], baseline)] + list(zip(t, T[:, j])) + [(t[-1], baseline)]
                    poly = PolyCollection([verts], facecolor=plt.get_cmap(cmap)(norm(z[j])),
                                          edgecolor='black', alpha=0.8)
                    ax.add_collection3d(poly, zs=z[j], zdir='y')
                ax.set_xlim(t.min(), t.max()); ax.set_ylim(z.min(), z.max())
                ax.set_zlim(baseline, T.max() * 1.02)
                ax.view_init(elev=25, azim=-65)
                ax.invert_yaxis()                                    # oven end at the back
                return ax

            fig = plt.figure(figsize=(8, 6))
            ax = fig.add_subplot(projection='3d')
            waterfall(df.index.values, z_pos, df['°C'].values, ax)
            """, "python", "Newton's cooling: waterfall plot")
        + "<h3>Themes and saving</h3>"
        + code("""
            # journal look (pip install SciencePlots), used in Modulus of Rigidity
            import scienceplots
            plt.style.use('science')
            plt.rcParams['text.usetex'] = False        # no LaTeX install needed

            # minor gridlines, lighter than the major ones
            plt.minorticks_on()
            plt.grid(True, which='major', linewidth=0.8, color='#DDDDDD')
            plt.grid(True, which='minor', linewidth=0.5, color='#EEEEEE', linestyle='--')

            # save for the report: PDF stays sharp at any zoom
            fig.savefig('figures/T1_fit.pdf', bbox_inches='tight')
            fig.savefig('figures/T1_fit.png', dpi=300, bbox_inches='tight')   # for slides
            """, "python", "styles and export")
        + callout("tip", "Sizing for a two-column report", "A figure made at <code>figsize=(10, 6)</code> and shrunk to "
                  "one column ends up with tiny text. For a column-width figure use about <code>figsize=(3.4, 2.6)</code> "
                  "with font size 9–10, or keep (10, 6) and bump <code>plt.rcParams['font.size'] = 18</code>."))))

    # ------------------------------------------------------------------ tables
    S.append(("tables", "Results tables", section("tables", "06 · Results", "Results tables",
        prose("Every analysis function returns a dictionary, and a dictionary comprehension turns the results "
              "into a neat summary table with the ± already formatted.")
        + code("""
            results = {name: t1(df) for name, df in data.items()}     # one dict per sample

            summary = pd.DataFrame({
                name: {
                    'T1 linear (ms)':        f"{results[name]['T1']*1000:.2f} ± {results[name]['T1_err']*1000:.2f}",
                    'T1 zero-crossing (ms)': f"{zc[name]['T1']*1000:.2f} ± {zc[name]['T1_err']*1000:.2f}",
                    'T2 MG (ms)':            f"{t2_mg[name]['T2']*1000:.2f} ± {t2_mg[name]['T2_err']*1000:.2f}",
                }
                for name in data
            }).T                       # .T so samples are rows
            summary
            """, "python", "NMR: the 'all together now' table")
        + code("""
            # keep the raw numbers too, for saving and for LaTeX
            table = pd.DataFrame(rows)                       # rows = list of dicts from analyse()
            table.to_csv('surface_tension_table.csv', index=False)

            with pd.option_context('display.width', 200, 'display.max_columns', None):
                print(table.round({'sigma (N/m)': 4, 'total err': 4}).to_string(index=False))

            print(table.to_latex(index=False, float_format='%.4f'))   # paste into Overleaf (needs jinja2)
            """, "python", "saving and printing")
        + callout("tip", None, "Store numbers and format them only at the end. A table of strings like "
                  "\"29.60 ± 0.11\" looks great but can't be plotted or compared any more."))))

    # ------------------------------------------------------------------ signals
    S.append(("signals", "Signals & peaks", section("signals", "07 · Signals", "Peaks, crossings and periods",
        "<h3>Where does a curve cross a value?</h3>"
        + prose("Used for the −3 dB cut-off in Electronics, and the same trick finds zero crossings or half maxima: "
                "find where the sign of (curve − target) flips, then interpolate between the two neighbouring points.")
        + code("""
            def find_cutoff(f, mag, target):
                f, mag = np.asarray(f), np.asarray(mag)
                idx = np.where(np.diff(np.sign(mag - target)))[0]   # sign flips
                if len(idx) == 0:
                    return None                                     # never crosses
                i = idx[0]
                f1, f2, m1, m2 = f[i], f[i + 1], mag[i], mag[i + 1]
                return f1 + (target - m1) * (f2 - f1) / (m2 - m1)   # linear interpolation

            cutoff = find_cutoff(freq, gain_dB, -3)
            """, "python", "crossing points by interpolation")
        + "<h3>Finding spectral lines</h3>"
        + code("""
            from scipy.signal import find_peaks
            peaks, props = find_peaks(spectrum, height=0.2 * spectrum.max(), distance=10)
            print('Peak pixels:', peaks)

            # then fit a Gaussian around each to get the centre and width properly
            window = 15
            xs, ys = wavelengths[p - window:p + window], spectrum[p - window:p + window]
            popt, pcov = curve_fit(gaussian, xs, ys, p0=[ys.max(), wavelengths[p], 1, ys.min()])
            fwhm = 2 * np.sqrt(2 * np.log(2)) * abs(popt[2])        # = 2.355 sigma
            R = popt[1] / fwhm                                       # resolving power
            """, "python", "CCD: peak finding → Gaussian → resolving power")
        + "<h3>Periods from uneven time series</h3>"
        + code("""
            from astropy.timeseries import LombScargle
            freq, power = LombScargle(time, flux).autopower(minimum_frequency=1 / 1.0,
                                                            maximum_frequency=1 / 0.02)
            best_period = 1 / freq[np.argmax(power)]
            plt.plot(1 / freq, power)
            plt.xlabel('Period (days)')
            """, "python", "NN Ser: Lomb–Scargle periodogram (TESS)")
        + callout("gotcha", "Eclipsing binaries", "For an eclipsing binary the strongest periodogram peak is often at "
                  "<b>half</b> the true orbital period (primary and secondary eclipses look alike). Phase-fold on both "
                  "candidates and look."))))

    # ------------------------------------------------------------------ astro
    S.append(("astro", "Astronomy pipeline", section("astro", "08 · Astronomy", "CCD reduction and photometry",
        prose("The same pipeline served the CCD characterisation, M91 and NN Ser. Biases remove the electronic "
              "offset, flats remove pixel-to-pixel sensitivity differences.")
        + pair(r"\text{reduced} = \frac{\text{raw} - \overline{\text{bias}}}{\overline{\text{flat} - \text{bias}}\,/\,\langle\cdot\rangle}",
               "\\[\\text{reduced} = \\frac{\\text{raw} - \\overline{\\text{bias}}}{\\overline{\\text{flat} - \\text{bias}}\\,/\\,\\text{mean}}\\]",
               title="what the pipeline does")
        + code("""
            from astropy.io import fits
            from glob import glob

            bias_files = sorted(glob('bias/*.fits'))
            master_bias = np.mean(np.stack([fits.getdata(f).astype(float) for f in bias_files]), axis=0)

            flat_files = sorted(glob('flats/B/*.fits'))
            flats = np.stack([fits.getdata(f).astype(float) - master_bias for f in flat_files])
            master_flat = np.mean(flats, axis=0)
            flat_norm = np.clip(master_flat / np.mean(master_flat), 1e-6, None)   # mean 1, no zeros

            def reduce(file):
                raw = fits.getdata(file).astype(float)
                return ((raw - master_bias) / flat_norm)[:, 50:]    # crop the overscan strip
            """, "python", "master bias, master flat, reduce")
        + code("""
            # CCD gain and read noise from a PAIR of biases and a pair of flats
            b1, b2, f1, f2 = (fits.getdata(x).astype(float) for x in (bias1, bias2, flat1, flat2))
            gain = ((f1.mean() + f2.mean()) - (b1.mean() + b2.mean())) / (np.std(f1 - f2)**2 - np.std(b1 - b2)**2)
            readnoise = gain * np.std(b1 - b2) / np.sqrt(2)          # in electrons
            """, "python", "gain and read noise (Janesick method)")
        + code("""
            from astropy.stats import mad_std
            from photutils.detection import DAOStarFinder
            from photutils.aperture import aperture_photometry, CircularAperture, CircularAnnulus

            bkg = mad_std(img)                                       # robust noise estimate
            sources = DAOStarFinder(fwhm=6.0, threshold=3.5 * bkg)(img)
            pos = np.transpose((sources['xcentroid'], sources['ycentroid']))

            aper = CircularAperture(pos, r=6.0)
            ann = CircularAnnulus(pos, r_in=10.0, r_out=15.0)        # sky background ring
            phot = aperture_photometry(img, [aper, ann])
            sky = phot['aperture_sum_1'] / ann.area * aper.area
            flux = phot['aperture_sum_0'] - sky
            flux[flux <= 0] = np.nan
            mag_inst = -2.5 * np.log10(flux)

            # zero point from comparison stars of known magnitude
            ZP = np.mean([15.8 - mag_inst[iA], 15.1 - mag_inst[iB], 13.7 - mag_inst[iC]])
            mag_target = mag_inst[iNN] + ZP
            """, "python", "NN Ser: finding stars and aperture photometry")
        + code("""
            from astropy.visualization import make_lupton_rgb

            def scaledimg(img):
                clean = np.nan_to_num(img, nan=0.0, posinf=1e6)
                clean[clean < 0] = 0
                top = np.percentile(clean, 98.5)
                return clean / top if top > 0 else clean

            rgb = make_lupton_rgb(scaledimg(Ha), scaledimg(V), scaledimg(B), stretch=1.75, Q=0.5)
            plt.imshow(rgb, origin='lower'); plt.axis('off')
            """, "python", "M91: colour composite")
        + callout("tip", "Tuning by eye", "To choose <code>stretch</code> and <code>Q</code> for a colour image, plot a 3 × 3 "
                  "grid of combinations side by side and pick by eye. Plotting a grid of parameter choices is a "
                  "quick way to tune anything visual."))))

    # ------------------------------------------------------------------ simulation
    S.append(("simulation", "Simulations", section("simulation", "09 · Simulation", "Simulating physics",
        prose("The Diffraction project computed patterns directly from the Huygens–Fresnel principle: every point in the "
              "aperture is a source of spherical wavelets, and the field on the screen is their sum.")
        + pair(r"E(P) \propto \sum_{\text{aperture}} \frac{e^{ikr}}{r}\,\Delta A,\qquad I = |E|^2",
               "\\[E(P) \\propto \\sum_{\\text{aperture}} \\frac{e^{ikr}}{r}\\,\\Delta A,\\qquad I = |E|^2\\]")
        + code("""
            w, h = 1e-3, 3e-3              # slit width and height (m)
            L, lam = 200e-3, 500e-9        # screen distance, wavelength (m)
            k = 2 * np.pi / lam

            # aperture as a grid of point sources
            x_ap = np.linspace(-w / 2, w / 2, 300)
            y_ap = np.linspace(-h / 2, h / 2, 900)
            xx, yy = np.meshgrid(x_ap, y_ap)
            dA = (x_ap[1] - x_ap[0]) * (y_ap[1] - y_ap[0])
            xs, ys = xx.ravel(), yy.ravel()

            def huygens_1d(screen=np.linspace(-1.75e-3, 1.75e-3, 1000)):
                I = []
                for x in screen:                                  # one screen point at a time
                    r = np.sqrt((x - xs)**2 + ys**2 + L**2)
                    I.append(np.abs(np.sum(np.exp(1j * k * r) / r * dA))**2)
                I = np.array(I)
                return screen, I / I.max()

            def fraunhofer_1d(screen):
                beta = np.pi * w / lam * np.sin(np.arctan(screen / L))
                return np.sinc(beta / np.pi)**2                   # np.sinc includes the pi
            """, "python", "Diffraction: Huygens–Fresnel sum vs Fraunhofer")
        + callout("tip", "Vectorise the loop", "The loop over screen points can go entirely: broadcasting a column of "
                  "screen points against a row of sources makes the whole (screen × aperture) grid in one go. "
                  "Watch memory: 1000 × 270 000 complex numbers is ~4 GB, so do it in chunks of ~50 screen points."
                  + code("""
                      def huygens_1d_fast(screen, chunk=50):
                          I = np.empty(screen.size)
                          for s in range(0, screen.size, chunk):
                              x = screen[s:s + chunk, None]                    # column
                              r = np.sqrt((x - xs[None, :])**2 + ys[None, :]**2 + L**2)
                              I[s:s + chunk] = np.abs((np.exp(1j * k * r) / r).sum(axis=1) * dA)**2
                          return I / I.max()
                      """, "python"))
        + callout("why", "Fresnel or Fraunhofer?", "The Fresnel number \\(N_F = a^2/(L\\lambda)\\) decides: "
                  "\\(N_F \\gg 1\\) is the near field (Fresnel effects visible), \\(N_F \\ll 1\\) is the far field where the "
                  "sinc² holds. For \\(a = 0.5\\) mm, \\(L = 200\\) mm, \\(\\lambda = 500\\) nm, \\(N_F = 2.5\\): "
                  "near-field effects are expected, which is what the simulations showed."))))

    # ------------------------------------------------------------------ evolution
    S.append(("evolution", "How my code evolved", section("evolution", "10 · Progress", "How my code has evolved",
        prose("Reading the code appendices back in date order shows real progress. The same tasks, done better each time:")
        + '<div class="timeline">'
          '<div class="tl"><span class="when">Sep 2025 · Diffraction</span><h4>Scripts with functions</h4><p>Simulation written as a .py with <code># %%</code> cells and functions with default arguments. Comments explain the physics line by line.</p></div>'
          '<div class="tl"><span class="when">Oct–Nov 2025 · Electronics, Modulus of Rigidity</span><h4>One block per dataset</h4><p>The same Lorentzian fit pasted for each metal and temperature (15 times). SciencePlots for styling.</p></div>'
          '<div class="tl"><span class="when">Jan–Feb 2026 · CCD, Astronomical imaging</span><h4>Pipelines and loops</h4><p><code>glob</code> + list comprehensions to stack frames; a function for reduction; a loop tracking stars across hundreds of images with quality flags.</p></div>'
          '<div class="tl"><span class="when">Mar–Apr 2026 · Skin depth, Ramsauer, Compton</span><h4>Error propagation gets serious</h4><p>Proper uncertainties on derived quantities, the intersection of two fits with covariance, theory curves (Klein–Nishina) on top of data.</p></div>'
          '<div class="tl"><span class="when">Sep 2026 · Newton\'s cooling</span><h4>Covariance and Monte Carlo</h4><p>Per-sensor calibration in a loop, covariance in the calibration error, Monte Carlo propagation, 3D waterfall plots, multi-level DataFrames.</p></div>'
          '<div class="tl"><span class="when">Oct 2026 · NMR</span><h4>Dictionaries of samples</h4><p>Load all samples in one loop; analysis functions return dicts; summary tables by comprehension; two independent methods compared; Jacobian error propagation.</p></div>'
          '<div class="tl"><span class="when">Nov 2026 · Surface tension</span><h4>A full pipeline in <code>main()</code></h4><p>Robust loader, one <code>analyse()</code> per liquid, statistical vs systematic errors separated, everything saved to CSV and plotted by loops.</p></div>'
          '</div>'
        + callout("tip", "Next steps", "<ul style='margin:6px 0 0;padding-left:18px'>"
                  "<li>Move reusable functions (<code>linear</code>, <code>reduced_chi2</code>, plot style) into a <code>labtools.py</code> and <code>import</code> it in every notebook (see <a href=\'code-better.html#modules\'>how</a>).</li>"
                  "<li>Short relative paths (<code>'data/file.csv'</code>) so notebooks run on any machine.</li>"
                  "<li>Try the <code>uncertainties</code> package, which propagates errors automatically: <code>ufloat(2.56, 0.05) ** 2</code>.</li>"
                  "<li>Use <code>scipy.odr</code> when x errors are comparable to y errors.</li></ul>"))))

    # ------------------------------------------------------------------ library
    snips = [
        snippet("Percentage error vs literature", ["stats"], "Useful at the end of most analyses.",
                code("""
                    pct = abs(value - lit) / lit * 100
                    print(f'Percentage error: {pct:.2f}%')
                    """)),
        snippet("Weighted mean", ["stats"], "Combine repeated measurements with different error bars.",
                code("""
                    def weighted_mean(values, errors):
                        w = 1 / np.asarray(errors)**2
                        mean = np.sum(w * np.asarray(values)) / np.sum(w)
                        return mean, 1 / np.sqrt(np.sum(w))
                    """)),
        snippet("Estimate M_eq from the first point", ["fitting", "nmr"], "Luis's suggestion: take the equilibrium magnetisation from the amplitude at the shortest τ.",
                code("""
                    def estimate_Meq(tau, amp, amp_err):
                        i_min = np.argmin(tau)
                        return np.abs(amp[i_min]), amp_err[i_min]
                    """)),
        snippet("Safe logs (skip zeros and negatives)", ["fitting"], "Linearising data that crosses zero gives -inf/NaN; mask them out.",
                code("""
                    with np.errstate(invalid='ignore', divide='ignore'):
                        y = np.log(diff / (2 * M_eq))
                    mask = np.isfinite(y)
                    tau, y, y_err = tau[mask], y[mask], y_err[mask]
                    """)),
        snippet("Histogram with Poisson errors", ["stats", "muon"], "For counting experiments (muon decays, gamma spectra).",
                code("""
                    counts, edges = np.histogram(times, bins=40, range=(0, 20))
                    centres = 0.5 * (edges[1:] + edges[:-1])
                    errors = np.sqrt(np.maximum(counts, 1))          # avoid zero error bars
                    plt.errorbar(centres, counts, yerr=errors, fmt='o', capsize=2)
                    """)),
        snippet("Exponential + background fit", ["fitting", "muon"], "Muon lifetime model.",
                code("""
                    def decay(t, N0, tau, B):
                        return N0 * np.exp(-t / tau) + B
                    popt, pcov = curve_fit(decay, centres, counts, p0=[counts[0], 2.2, counts[-1]],
                                           sigma=errors, absolute_sigma=True)
                    """)),
        snippet("Klein–Nishina cross-section", ["theory", "compton"], "Theory curve from the Compton lab.",
                code("""
                    def KN(theta_deg, E=0.6617):                  # MeV
                        a = E / 0.511
                        c = np.cos(np.radians(theta_deg))
                        r0 = 2.82e-13                             # cm
                        p1 = (1 + c**2) / (1 + a * (1 - c))**2
                        p2 = 1 + (a**2 * (1 - c)**2) / ((1 + c**2) * (1 + a * (1 - c)))
                        return r0**2 / 2 * p1 * p2               # cm^2 / sr
                    """)),
        snippet("Phase-fold a light curve", ["astro", "photometry"], "For eclipsing binaries and exoplanet phase curves.",
                code("""
                    def phase_fold(time, period, t0):
                        return ((time - t0) / period + 0.5) % 1 - 0.5    # phase in [-0.5, 0.5)
                    """)),
        snippet("Convert UT header times to datetimes", ["astro", "plotting"], "Plot light curves against clock time.",
                code("""
                    import matplotlib.dates as mdates
                    t = pd.to_datetime(times, format='%H:%M:%S.%f')
                    ax.plot(t, mags, 'o')
                    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
                    ax.invert_yaxis()                                # brighter = smaller magnitude
                    """)),
        snippet("Thermocouple calibration in a loop", ["fitting"], "16 sensors, one straight-line fit each, keeping the covariance.",
                code("""
                    slopes, intercs = np.zeros(16), np.zeros(16)
                    slopes_err, intercs_err, cov_mc = np.zeros(16), np.zeros(16), np.zeros(16)
                    for i in range(16):
                        popt, pcov = curve_fit(linear, volts[:, i], temps,
                                               sigma=np.full_like(temps, Terr), absolute_sigma=True)
                        slopes[i], intercs[i] = popt
                        slopes_err[i], intercs_err[i] = np.sqrt(np.diag(pcov))
                        cov_mc[i] = pcov[0, 1]
                    """)),
        snippet("Check a physical law holds everywhere", ["stats"], "e.g. entropy production never negative.",
                code("""
                    print('Second law satisfied:', np.all(diS_dt >= 0))
                    """)),
        snippet("Print a fit nicely", ["fitting"], "Uniform output format for every fit.",
                code("""
                    names = ['M0', 'T1']
                    for n, v, e in zip(names, popt, np.sqrt(np.diag(pcov))):
                        print(f'{n:>4} = {v:.4g} ± {e:.2g}')
                    """)),
    ]
    S.append(("library", "Snippet library", section("library", "11 · Library", "Snippet library",
        prose("Small, reusable pieces. Search or filter by tag.") + library(snips))))

    if collect:
        return S
    return doc_page("python.html", "Python · Joana's Physics Notebook", "python.html",
                    "Python · Jupyter", "Python for <em>lab analysis</em>",
                    "Everything I do in a lab notebook, taken from my own code across eleven experiments: loading "
                    "messy data, fitting models, propagating uncertainties properly, and making figures that go "
                    "straight into a report.", S)


if __name__ == "__main__":
    build()
