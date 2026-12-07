"""Python topic guides and LaTeX pages, assembled from section builders in other modules."""
from common import *
import course_diss as D
import page_python, page_latex, page_coding, page_research

STORE = {}


def collect(module, fn):
    """Run a page builder but capture its sections instead of registering a page."""
    real = module.register
    module.register = lambda file, group, title, eyebrow, h1, lede, sections=(), **kw: STORE.__setitem__(file, list(sections))
    try:
        fn()
    finally:
        module.register = real


def pick(S, *ids):
    d = {sid: (sid, nav, html) for sid, nav, html in S}
    return [d[i] for i in ids]


def pager(pages, i):
    prev = pages[i - 1] if i > 0 else None
    nxt = pages[i + 1] if i + 1 < len(pages) else None
    h = '<div class="pager">'
    if prev:
        h += f'<a href="{prev[0]}"><span class="k">← Previous</span>{prev[1]}</a>'
    if nxt:
        h += f'<a class="next" href="{nxt[0]}"><span class="k">Next →</span>{nxt[1]}</a>'
    return h + "</div>"


PY = [("python.html", "Setup & data"), ("py-code.html", "Writing better code"), ("py-plotting.html", "Plotting"),
      ("py-fitting.html", "Fitting & uncertainties"), ("py-signals.html", "Signals & time series"),
      ("py-numerics.html", "Simulation & numerics"), ("py-astro.html", "Astronomy images"),
      ("py-git.html", "Git & GitHub"), ("py-snippets.html", "Snippet library")]

TEX = [("latex.html", "Lab reports"), ("latex-typesetting.html", "Maths, figures & tables"),
       ("latex-refs.html", "References & BibTeX"), ("latex-thesis.html", "Dissertation template"),
       ("latex-errors.html", "Errors & snippets")]


def build_python():
    P = page_python.build(collect=True)
    collect(page_coding, page_coding.build)

    bls = ("bls", "BLS from scratch", section("bls", "Transits", "Box least squares from scratch", prose(
        "BLS slides a box-shaped dip across the folded light curve for many trial periods and durations and scores the "
        "improvement in fit; the highest peak is the best period. Library version: "
        "<a href=\"lib-lightkurve.html#period\">lightkurve</a>.")
        + code(D.BLS, "python", "bls_from_scratch.py")
        + fig("assets/diss/bls_from_scratch.png", "Top: a simulated TESS sector. Bottom left: the BLS periodogram recovers the injected period; smaller peaks are aliases. Bottom right: folded and binned.", "BLS periodogram")
        + callout("tip", "Aliases", "Peaks at \\(2P\\), \\(P/2\\) and simple ratios always appear; check the folded light "
                  "curve at each candidate.")))
    mcmc = ("mcmc-scratch", "MCMC from scratch", section("mcmc-scratch", "Bayesian fitting", "Metropolis–Hastings from scratch",
        code(D.MCMC, "python", "mcmc_from_scratch.py") + output("mcmc_phase_curve")
        + fig("assets/diss/mcmc_phase_curve.png", "Left: corner plot of the posterior. Right: posterior draws over the simulated phase curve.", "MCMC corner plot")
        + prose("Library version: <a href=\"lib-emcee.html\">emcee &amp; corner</a>.")))

    pages = {
        "python.html": (pick(P, "setup", "loading", "tables"), "Python · basics", "Setup &amp; <em>loading data</em>",
                        "Notebook setup, loading data files into tidy DataFrames, and building results tables."),
        "py-code.html": (pick(STORE["code-better.html"], "functions", "modules", "vectorise", "numba", "fstrings"), "Python · habits",
                         "Writing <em>better code</em>", "Functions, a module of reusable lab tools, vectorising with NumPy, numba for loops, and formatted output."),
        "py-plotting.html": (pick(P, "plotting"), "Python · figures", "<em>Plotting</em> for reports",
                             "A consistent style, error bars and residuals, colour, log axes, 3D and multi-panel figures."),
        "py-fitting.html": (pick(P, "fitting", "errors") + pick(STORE["code-bayes.html"], "idea", "mcmc", "bootstrap") + [mcmc],
                            "Python · analysis", "Fitting &amp; <em>uncertainties</em>",
                            "Least-squares fits, error propagation, Bayesian inference with MCMC, and bootstrapping."),
        "py-signals.html": (pick(P, "signals") + pick(STORE["code-signals.html"], "fft", "aliasing", "uneven") + [bls],
                            "Python · time series", "Signals &amp; <em>time series</em>",
                            "Peaks and periods, Fourier transforms, filtering, aliasing, and periodograms for light curves."),
        "py-numerics.html": (pick(STORE["code-scipy.html"], "example", "ivp", "more") + pick(P, "simulation"),
                             "Python · numerics", "Simulation &amp; <em>numerics</em>",
                             "Differential equations, robust fitting, integrals, roots, and simulating physics from first principles."),
        "py-astro.html": (pick(P, "astro"), "Python · astronomy", "Astronomy <em>images</em>",
                          "CCD reduction, stacking, aperture photometry and colour images."),
        "py-git.html": (STORE["code-git.html"], "Python · tools", "Git &amp; <em>GitHub</em>",
                        "Version control for analysis code, and hosting a website with GitHub Pages."),
        "py-snippets.html": (pick(P, "library"), "Python · reference", "Snippet <em>library</em>",
                             "Small reusable pieces of code, searchable by tag."),
    }
    for i, (file, nav_) in enumerate(PY):
        S, eyebrow, h1, lede = pages[file]
        register(file, "python", f"{nav_} · Python · Physics Notebook", eyebrow, h1, lede, S, nav=nav_,
                 after=pager(PY, i), maths=file not in ("py-git.html", "py-snippets.html"))
    return STORE["code-astropy.html"]


def build_latex():
    L = page_latex.build(collect=True)
    collect(page_research, page_research.zotero)
    collect(page_research, page_research.thesis)
    import thesis_template as T
    flow = ("flowchart", "Flowcharts", section("flowchart", "Diagrams", "Flowcharts with TikZ", prose(
        "TikZ draws diagrams in the same fonts as the document and keeps them editable as text. Styles for data "
        "(parallelogram), processes (rounded box), decisions (diamond) and results (box):")
        + code(D.FLOWCHART_TEX, "latex", "flowchart.tex")
        + fig("assets/diss/flowchart.png", "The compiled flowchart.", "TikZ flowchart")
        + callout("tip", "Inside a larger document", "Put <code>\\usetikzlibrary{...}</code> and the <code>\\tikzset</code> "
                  "styles in the preamble and the <code>tikzpicture</code> inside a <code>figure</code>, as the dissertation "
                  "template does with <code>\\input{figures/flowchart}</code>.")
        + callout("gotcha", "Reserved names", "Don't name a TikZ style <code>step</code>: it is a built-in key, and boxes "
                  "using it silently fail to draw.")))
    pages = {
        "latex.html": (pick(L, "workflow", "template", "twocol", "code", "workshop"), "LaTeX · Overleaf",
                       "Writing <em>lab reports</em>", "Report structure, a complete two-column template, layout tips and putting code in an appendix."),
        "latex-typesetting.html": (pick(L, "maths", "units", "figures", "tables"), "LaTeX · typesetting",
                                   "Maths, figures &amp; <em>tables</em>", "Equations, units and uncertainties with siunitx, figures and tables that behave in two columns."),
        "latex-refs.html": (pick(L, "refs") + STORE["research-zotero.html"], "LaTeX · references",
                            "References &amp; <em>BibTeX</em>", "Cross-references, natbib citations, BibTeX from NASA ADS, and Zotero with Better BibTeX."),
        "latex-thesis.html": (STORE["research-thesis.html"] + [flow], "LaTeX · dissertation",
                              "Dissertation <em>template</em>", "A complete, compiling LaTeX project for a dissertation, and flowcharts with TikZ."),
        "latex-errors.html": (pick(L, "errors", "library"), "LaTeX · debugging",
                              "Errors &amp; <em>snippets</em>", "What common LaTeX errors mean and how to fix them, plus a searchable snippet library."),
    }
    for i, (file, nav_) in enumerate(TEX):
        S, eyebrow, h1, lede = pages[file]
        register(file, "latex", f"{nav_} · LaTeX · Physics Notebook", eyebrow, h1, lede, S, nav=nav_, after=pager(TEX, i))
