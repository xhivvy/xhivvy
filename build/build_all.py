"""Build every page into ../site. Run: python3 build_all.py"""
import re
import page_project, page_diss, page_py, page_libs, page_course, page_med, page_interactive, page_home
from common import PAGES, render_all

page_project.build()            # project pages first, so they head the Dissertation group
page_diss.build()
astropy_sections = page_py.build_python()
page_libs.build(astropy_sections)
page_py.build_latex()
page_course.build()
page_med.build()
page_interactive.build()
page_home.build_home()          # last: it counts the other pages

# links from older page names to where that content lives now
LINKMAP = {
    "code-better.html": "py-code.html", "code-bayes.html": "py-fitting.html", "code-scipy.html": "py-numerics.html",
    "code-signals.html": "py-signals.html", "code-astropy.html": "lib-astropy.html", "code-git.html": "py-git.html",
    "diss-pipeline.html#mcmc": "py-fitting.html#mcmc-scratch", "diss-pipeline.html#period": "py-signals.html#bls",
    "diss-pipeline.html": "lib-lightkurve.html", "diss-physics.html#phase-curves": "diss-theory.html#phase",
    "diss-physics.html": "diss-theory.html", "diss-data-review.html#flowchart": "latex-thesis.html#flowchart",
    "diss-data-review.html": "diss-data.html", "research-thesis.html": "latex-thesis.html",
    "research-zotero.html": "latex-refs.html", "research-papers.html": "diss-data.html#searching",
    "research-litreview.html": "diss-findings.html", "python.html#fitting": "py-fitting.html#fitting",
    "python.html#plotting": "py-plotting.html#plotting", "python.html#signals": "py-signals.html#signals",
    "python.html#errors": "py-fitting.html#errors", "python.html#simulation": "py-numerics.html#simulation",
    "python.html#astro": "py-astro.html#astro", "python.html#library": "py-snippets.html#library",
    "latex.html#maths": "latex-typesetting.html#maths", "latex.html#units": "latex-typesetting.html#units",
    "latex.html#figures": "latex-typesetting.html#figures", "latex.html#tables": "latex-typesetting.html#tables",
    "latex.html#refs": "latex-refs.html#refs", "latex.html#errors": "latex-errors.html#errors",
}
pat = re.compile(r'href=(\\?["\'])(' + "|".join(re.escape(k) for k in sorted(LINKMAP, key=len, reverse=True)) + r')')
eyebrow_num = re.compile(r'(class="eyebrow">)\d\d · ')


def fix(html):
    html = pat.sub(lambda m: f'href={m.group(1)}{LINKMAP[m.group(2)]}', html)
    return eyebrow_num.sub(r"\1", html)


# the older dissertation pages become the "Background" sub-group
for p in PAGES:
    if p["group"] == "dissertation" and not p.get("subgroup"):
        p["subgroup"] = "Background: tidal locking &amp; phase curves"
        p["eyebrow"] = p["eyebrow"].replace("Dissertation · ", "Background · ")
        p["title"] = p["title"].replace("· Dissertation ·", "· Background ·")

# "Try it" links from reference pages to the interactive labs (shown above the page's first section)
LABLINKS = {
    "diss-planets.html": [("diss-atlas.html", "Planet atlas: these results plotted, click a planet to explore it")],
    "diss-theory.html": [("diss-explorer.html", "Phase-curve explorer: the equations on this page, live")],
    "diss-models.html": [("diss-fit.html", "Fit it yourself: fit the harmonic model to simulated data")],
    "diss-data.html": [("diss-detect.html", "Can I detect it? TESS signal-to-noise for any planet")],
    "py-fitting.html": [("diss-fit.html", "Fit it yourself: χ² and least squares, by hand"), ("py-mcmc.html", "MCMC in action")],
    "py-signals.html": [("py-fourier.html", "Fourier & aliasing lab")],
    "lib-emcee.html": [("py-mcmc.html", "MCMC in action: watch the stretch move")],
    "med-imaging.html": [("med-mri-lab.html", "MRI k-space lab"), ("med-ct-lab.html", "CT reconstruction lab")],
    "med-python.html": [("med-mri-lab.html", "MRI k-space lab"), ("med-ct-lab.html", "CT reconstruction lab")],
    "dr-overview.html": [("dr-planner.html", "Transit-window planner: the March 2027 nights"), ("dr-oc.html", "O−C explorer")],
    "dr-timing.html": [("dr-oc.html", "O−C explorer: the three models, live"), ("dr-precision.html", "Timing-precision calculator"),
                       ("dr-animations.html", "Animations")],
}
for p in PAGES:
    if p["file"] in LABLINKS and p["sections"]:
        chips = "".join(f'<a class="chip try" href="{h}"><i></i>{t}</a>' for h, t in LABLINKS[p["file"]])
        sid, t, h = p["sections"][0]
        p["sections"][0] = (sid, t, f'<div class="trylabs"><span>Try it</span>{chips}</div>' + h)

for p in PAGES:
    p["sections"] = [(sid, t, fix(h)) for sid, t, h in p["sections"]]
    p["after"] = fix(p["after"])
    if p["body"]:
        p["body"] = fix(p["body"])

files = render_all()
print(len(PAGES), "pages built")
