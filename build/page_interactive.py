"""Interactive labs for the Python and Medical physics sections (the dissertation labs live in page_diss.py)."""
from common import *

KIT = '<script src="assets/labkit.js" defer></script>'


def fourier():
    lab = """<div class="lab" id="fourier">
<div class="panel wide"><canvas id="fr-plot" aria-label="Samples, amplitude spectrum and spectral window"></canvas><p class="lab-info" id="fr-note"></p></div>
<div class="panel"><h4>Signal</h4><div class="ctrls one" id="fr-sig"></div><div class="presets"><button type="button" id="fr-new">New noise</button></div></div>
<div class="panel"><h4>Sampling</h4><div class="ctrls one" id="fr-samp"></div><h4 style="margin-top:12px">Gaps</h4><div class="presets" id="fr-gaps"></div>
<h4 style="margin-top:12px">Numbers</h4><div class="readouts two" id="fr-read"></div></div>
</div>""" + KIT + '<script src="assets/fourier.js" defer></script>'
    S = [("lab", "Lab", section("lab", "Interactive", "Sampling, Nyquist and aliasing", prose(
            "Two sine waves plus noise, sampled at a cadence you choose, with optional gaps. The amplitude spectrum is "
            "computed directly from the samples, so it works with gaps the same way a Lomb–Scargle periodogram does.") + lab)),
         ("ideas", "The ideas", section("ideas", "Behind the lab", "Four things to see", prose(
            "<ul><li><b>Nyquist frequency.</b> Sampling every \\(\\Delta t\\) can only represent frequencies up to "
            "\\(f_N=1/(2\\Delta t)\\). Above it, a signal at \\(f\\) shows up at \\(|f-kf_s|\\) for whole numbers \\(k\\).</li>"
            "<li><b>Resolution.</b> Two peaks closer than about \\(1/T\\) merge, however fine the cadence.</li>"
            "<li><b>Spectral window.</b> The sampling pattern on its own has a spectrum; every real peak in the data is "
            "copied with that shape. Daily gaps from the ground give the familiar 1-per-day aliases.</li>"
            "<li><b>Noise.</b> White noise spreads evenly over all frequencies, so longer data sets lower the noise floor "
            "in the spectrum as \\(1/\\sqrt{N}\\).</li></ul>"
            "<p>The same ideas apply to finding a planet's period with BLS: see <a href=\"py-signals.html\">signals &amp; "
            "periodograms</a> and <a href=\"lib-lightkurve.html\">lightkurve</a>.</p>")))]
    register("py-fourier.html", "python", "Fourier & aliasing lab · Python · Physics Notebook", "Python · interactive",
             "Fourier &amp; <em>aliasing</em> lab",
             "Change the cadence, duration and gaps of a sampled signal and watch its spectrum, the Nyquist limit and the aliases.",
             S, nav="Fourier & aliasing lab", maths=True)


def mcmc():
    lab = """<div class="lab" id="mcmc">
<div class="panel wide"><canvas id="mc-plot" aria-label="Samples on the posterior, marginal histograms and trace plots"></canvas><p class="lab-info" id="mc-note"></p></div>
<div class="panel"><h4>Posterior</h4><div class="presets" id="mc-target"></div><h4 style="margin-top:12px">Sampler</h4><div class="presets" id="mc-sampler"></div>
<div class="presets" style="margin-top:12px"><button type="button" id="mc-play">Pause</button><button type="button" id="mc-burst">+2000 steps</button><button type="button" id="mc-reset">Reset</button></div></div>
<div class="panel"><h4>Settings</h4><div class="ctrls one" id="mc-ctrls"></div><h4 style="margin-top:12px">Numbers</h4><div class="readouts two" id="mc-read"></div></div>
</div>""" + KIT + '<script src="assets/mcmc.js" defer></script>'
    S = [("lab", "Lab", section("lab", "Interactive", "Watch a sampler explore a posterior", prose(
            "The blue map is the posterior; the red dot is the chain (or the walkers). Every accepted or repeated position "
            "becomes a sample, and the histograms and trace plots fill in as it runs.") + lab)),
         ("how", "How it works", section("how", "Behind the lab", "Metropolis–Hastings and the stretch move", prose(
            "Metropolis–Hastings proposes \\(\\theta'=\\theta+\\sigma\\,\\mathcal N(0,1)\\) and accepts it with probability "
            "\\(\\min\\!\\left(1,\\,p(\\theta')/p(\\theta)\\right)\\); otherwise the chain stays put and the old position is "
            "counted again. The step size \\(\\sigma\\) matters: too small and the chain crawls, too large and almost "
            "nothing is accepted.",
            "The ensemble sampler used by emcee moves each walker along the line through another walker, "
            "\\(\\theta'=\\theta_j+z(\\theta_k-\\theta_j)\\) with \\(z\\) drawn from \\(g(z)\\propto1/\\sqrt z\\) on "
            "\\([1/a,a]\\), and accepts with probability \\(\\min\\!\\left(1,\\,z^{\\,n-1}p(\\theta')/p(\\theta)\\right)\\) "
            "(here \\(n=2\\)). It is unchanged by stretching or shearing the parameter space, which is why it copes with "
            "correlated and curved posteriors.",
            "The integrated autocorrelation time \\(\\tau\\) says how many steps it takes to get an independent sample; "
            "\\(N/\\tau\\) is the effective sample size. See <a href=\"py-fitting.html#mcmc\">fitting &amp; MCMC</a> and "
            "<a href=\"lib-emcee.html\">emcee</a>.") +
            callout("tip", "Things to try", "On the banana, compare Metropolis with the ensemble at the same number of "
                    "steps. On the two peaks, watch a small-step Metropolis chain get stuck in one peak: the histogram "
                    "looks converged but is wrong. That is why running several chains matters."))),
         ]
    register("py-mcmc.html", "python", "MCMC lab · Python · Physics Notebook", "Python · interactive",
             "MCMC <em>in action</em>",
             "A Metropolis sampler and an emcee-style ensemble exploring three posteriors, with trace plots, acceptance rate and autocorrelation.",
             S, nav="MCMC lab", maths=True)


def mri():
    lab = """<div class="lab" id="mri">
<div class="panel wide"><div class="presets" id="mr-mode"></div><canvas id="mr-plot" style="margin-top:10px;touch-action:none" aria-label="Original image, k-space and reconstruction"></canvas>
<p class="lab-info" id="mr-note"></p></div>
<div class="panel"><h4>Settings</h4><div class="ctrls one" id="mr-ctrls"></div></div>
<div class="panel"><h4>Erase by hand</h4><p class="lab-info" style="margin-top:0">Drag across the k-space panel to delete parts of it.</p>
<div class="ctrl"><label for="mr-brush">Brush size</label><input type="range" id="mr-brush" min="1" max="14" value="4"></div>
<div class="presets" style="margin-top:8px"><button type="button" id="mr-clear">Clear erasing</button></div>
<h4 style="margin-top:12px">Numbers</h4><div class="readouts two" id="mr-read"></div></div>
</div>""" + KIT + '<script src="assets/phantom.js" defer></script><script src="assets/mri.js" defer></script>'
    S = [("lab", "Lab", section("lab", "Interactive", "Explore k-space", prose(
            "An MRI scanner records the image's spatial-frequency content, k-space, one line at a time; the image is its "
            "inverse Fourier transform. Choose which parts are kept, add noise or a single corrupted point, or erase "
            "k-space by hand, and watch the image change.") + lab)),
         ("how", "How it works", section("how", "Behind the lab", "Signal equation and k-space", prose(
            "With gradients \\(G_x,G_y\\) switched on, the signal at time \\(t\\) samples the Fourier transform of the "
            "magnetisation \\(\\rho(x,y)\\):"
            "\\[S(k_x,k_y)=\\iint\\rho(x,y)\\,e^{-2\\pi i(k_xx+k_yy)}\\,dx\\,dy,\\qquad k_x=\\frac{\\gamma}{2\\pi}\\int_0^tG_x\\,dt'.\\]"
            "One line of \\(k_x\\) is read per excitation, so the number of phase-encode lines (\\(k_y\\)) sets the scan "
            "time. The field of view is \\(1/\\Delta k\\), so skipping lines (larger \\(\\Delta k\\)) shrinks it and the "
            "image folds over; the extent of k-space sets the resolution, so keeping only the centre blurs the image.",
            "The phantom is the modified Shepp–Logan head phantom on a 128 × 128 grid. See "
            "<a href=\"med-imaging.html\">CT, MRI &amp; ultrasound</a> for the physics of the scanner.")))]
    register("med-mri-lab.html", "medical", "MRI k-space lab · Medical physics · Physics Notebook", "Medical physics · interactive",
             "MRI <em>k-space</em> lab",
             "Keep, remove or corrupt parts of k-space and see the blurring, ringing, ghosts and fold-over that result.",
             S, nav="MRI k-space lab", maths=True)


def ct():
    lab = """<div class="lab" id="ct">
<div class="panel wide"><canvas id="ct-plot" aria-label="Phantom, sinogram and reconstruction"></canvas><p class="lab-info" id="ct-note"></p></div>
<div class="panel"><h4>Reconstruction filter</h4><div class="presets" id="ct-filter"></div><div class="ctrls one" id="ct-ctrls" style="margin-top:12px"></div>
<div class="presets" style="margin-top:8px"><button type="button" id="ct-play">Animate: add angles one by one</button></div></div>
<div class="panel"><h4>Numbers</h4><div class="readouts two" id="ct-read"></div></div>
</div>""" + KIT + '<script src="assets/phantom.js" defer></script><script src="assets/ct.js" defer></script>'
    S = [("lab", "Lab", section("lab", "Interactive", "Build a CT image from projections", prose(
            "Each projection is the set of line integrals of attenuation through the object at one angle; stacked by "
            "angle they form the sinogram. Back-project them from more and more angles, with and without the ramp "
            "filter.") + lab)),
         ("how", "How it works", section("how", "Behind the lab", "Radon transform and filtered back-projection", prose(
            "A parallel-beam projection at angle \\(\\theta\\) is the Radon transform"
            "\\[p_\\theta(s)=\\iint\\mu(x,y)\\,\\delta(x\\cos\\theta+y\\sin\\theta-s)\\,dx\\,dy.\\]"
            "Simply smearing each projection back across the image gives \\(\\mu\\) blurred by \\(1/r\\). Filtered "
            "back-projection first convolves each projection with a ramp filter \\(|\\omega|\\) (the Ram-Lak kernel), "
            "then back-projects:"
            "\\[\\mu(x,y)\\approx\\frac{\\pi}{K}\\sum_{k=1}^{K}q_{\\theta_k}(x\\cos\\theta_k+y\\sin\\theta_k),\\qquad q_\\theta=p_\\theta*h.\\]"
            "The Shepp–Logan filter rolls the ramp off at high frequency, trading a little sharpness for less noise. "
            "Projections here are computed exactly from the phantom's ellipses.",
            "See <a href=\"med-imaging.html\">CT, MRI &amp; ultrasound</a> and the reconstruction code on "
            "<a href=\"med-python.html\">medical images in Python</a>.")))]
    register("med-ct-lab.html", "medical", "CT reconstruction lab · Medical physics · Physics Notebook", "Medical physics · interactive",
             "CT <em>reconstruction</em> lab",
             "Projections, the sinogram and filtered back-projection: add angles and filters and watch the streaks disappear.",
             S, nav="CT reconstruction lab", maths=True)


def build():
    fourier(); mcmc(); mri(); ct()
