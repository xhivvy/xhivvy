"""The home page: hero, a note, section tiles and shortcuts."""
import json
from common import *

NOTES = [
    "You don't have to finish the degree today. Just the next small thing.",
    "Every photon in a TESS light curve travelled for years to reach you. Your data has patience; you can too.",
    "Rest is part of the method. Sleep consolidates what you studied today.",
    "Confusion is what learning feels like from the inside.",
    "The Sun's light takes about 8 minutes to reach Earth. Take 8 minutes for a cup of tea.",
    "A messy first draft is still a draft. Editing is easier than starting.",
    "Hot Jupiters orbit their stars in a day or two and still keep going. Small steps, many orbits.",
    "You have already done every lab report you once thought you couldn't.",
    "Error bars are allowed in life too.",
    "One paragraph of the literature review is real progress.",
    "The atoms in you were made in stars. Stardust is allowed a slow day.",
    "Ask for help early: supervisors, friends, the counselling service. It's what they're there for.",
    "Close the laptop, look up. The sky is the same one you're writing about.",
    "Comparing yourself with others is like comparing light curves taken with different telescopes.",
    "Done is a perfectly good state for a figure to be in.",
    "Somewhere a cat is asleep in a sunbeam. Be a bit more like the cat.",
]


def build_home():
    def n(g):
        return sum(1 for p in PAGES if p["group"] == g)

    tiles = [
        ("dissertation", "dissertation", "dr-overview.html", "Dissertation",
         "Transit timing of WASP-12b to test for tidal orbital decay: pipeline, flowcharts, timing analysis and labs, plus background on tidally locked planets.",
         f"{n('dissertation')} pages · project + background"),
        ("python", "python", "python.html", "Python",
         "Loading data, better code, plotting, fitting and uncertainties, signals, numerics, astronomy images and Git.",
         f"{n('python')} pages · guides"),
        ("libraries", "coding", "lib-numpy.html", "Python libraries",
         "NumPy, SciPy, Matplotlib, pandas, astropy, lightkurve, batman and emcee: what each does and how to use it.",
         f"{n('libraries')} libraries · reference"),
        ("latex", "latex", "latex.html", "LaTeX",
         "Lab reports, maths and tables, references and BibTeX, a dissertation template, and fixes for common errors.",
         f"{n('latex')} pages · templates"),
        ("animation", "animation", "animation.html", "Animation",
         "A course in Matplotlib animation: from first plots to numerical methods, waves and quantum simulations.",
         f"{n('animation')} parts · GIFs"),
        ("medical", "medical", "med-interactions.html", "Medical physics",
         "Radiation and matter, dose and radiobiology, CT and MRI, and medical images in Python.",
         f"{n('medical')} pages · primer"),
    ]
    tiles_html = "".join(
        f'<a class="card art" href="{h}" style="--c: var(--c-{g})"><img src="assets/art/{art}.jpg" alt="" loading="lazy">'
        f'<div class="in"><span class="k">{meta}</span><h3>{t}</h3><p>{d}</p><span class="go">Open →</span></div></a>'
        for g, art, h, t, d, meta in tiles)

    quick = [
        ("dissertation", "diss-planets.html", "Results by planet", "Published eclipse depths, offsets and temperatures."),
        ("dissertation", "diss-theory.html#energy", "Energy balance", "Dayside and nightside temperatures from \\(A_B\\) and \\(\\varepsilon\\)."),
        ("libraries", "lib-lightkurve.html", "lightkurve", "Download and clean TESS light curves."),
        ("python", "py-fitting.html", "Fitting & MCMC", "curve_fit, error propagation and posterior sampling."),
        ("latex", "latex-thesis.html", "Dissertation template", "A compiling LaTeX project for Overleaf."),
        ("latex", "latex-refs.html", "BibTeX from ADS", "Citations with natbib and Zotero."),
    ]
    quick_html = "".join(f'<a class="card" href="{h}" style="--c: var(--c-{g})"><span class="k">Shortcut</span>'
                         f'<h3>{t}</h3><p>{d}</p></a>' for g, h, t, d in quick)

    chips = [(0, "dissertation", "dr-overview.html", "Dissertation"),
             (1, "home", "diss-explorer.html", "Phase-curve explorer"),
             (2, "python", "python.html", "Python"),
             (3, "libraries", "lib-numpy.html", "Libraries"),
             (4, "latex", "latex.html", "LaTeX"),
             (5, "animation", "animation.html", "Animation"),
             (6, "medical", "med-interactions.html", "Medical physics")]
    chips_html = "".join(f'<a class="chip" data-cosmos="{i}" href="{h}" style="--c: var(--c-{g})"><i></i>{t}</a>'
                         for i, g, h, t in chips)
    labs = [
        ("dissertation", "diss-explorer.html", "Phase-curve explorer", "Transit, phase curve and eclipse from a few sliders, for real or made-up planets."),
        ("dissertation", "diss-atlas.html", "Planet atlas", "Published temperatures and offsets against irradiation. Click a planet to explore it."),
        ("dissertation", "diss-detect.html", "Can I detect it?", "TESS signal-to-noise from magnitude, depth and sectors."),
        ("dissertation", "diss-fit.html", "Fit it yourself", "Fit a noisy phase curve by hand while χ² updates."),
        ("python", "py-fourier.html", "Fourier & aliasing", "Cadence, gaps, Nyquist and aliases in a live spectrum."),
        ("python", "py-mcmc.html", "MCMC in action", "Watch Metropolis and an emcee-style ensemble explore a posterior."),
        ("medical", "med-mri-lab.html", "MRI k-space", "Erase or corrupt k-space and see blurring, ringing and fold-over."),
        ("medical", "med-ct-lab.html", "CT reconstruction", "Back-project from more and more angles, with and without the ramp filter."),
    ]
    labs_html = "".join(f'<a class="card lab-card" href="{h}" style="--c: var(--c-{g})"><span class="k">Interactive</span>'
                        f'<h3>{t}</h3><p>{d}</p><span class="go">Open →</span></a>' for g, h, t, d in labs)
    body = f"""<header class="hero cosmos"><img class="bg" src="assets/art/home.jpg" alt="" loading="eager">
<canvas id="cosmos" aria-label="Interactive 3D map of the notebook's sections"></canvas>
<div class="wrap"><span class="eyebrow">Joana Adão · UCD Physics</span>
<h1>Physics <em>notebook</em></h1>
<p class="lede">Reference notes for physics with astronomy: tidally locked exoplanets, Python and
its scientific libraries, LaTeX, animation and medical physics.</p>
<nav class="chips">{chips_html}</nav>
<span class="hint">Drag to rotate · click an object to open it</span>
</div></header>
<script src="assets/cosmos.js" defer></script>
<div class="wrap"><article class="content">
<section class="s" id="note"><header><span class="eyebrow">A note for today</span></header>
<div class="card note" style="--c: var(--c-home)"><p id="daily-note"></p><span class="k">A new one each visit</span></div>
<script>(function(){{var n={json.dumps(NOTES)};var el=document.getElementById("daily-note");if(el){{el.textContent=n[Math.floor(Math.random()*n.length)];}}}})();</script></section>
<section class="s" id="labs"><header><span class="eyebrow">Play</span><h2>Interactive labs</h2></header><div class="grid labs">{labs_html}</div></section>
<section class="s" id="explore"><header><span class="eyebrow">Sections</span><h2>What's here</h2></header><div class="grid explore">{tiles_html}</div></section>
<section class="s" id="quick"><header><span class="eyebrow">Shortcuts</span><h2>Most used</h2></header><div class="grid quick">{quick_html}</div></section>
</article></div>"""
    register("index.html", "home", "Physics Notebook · Joana Adão", "", "Home", "",
             [("note", "A note for today", ""), ("labs", "Interactive labs", ""), ("explore", "What's here", ""), ("quick", "Most used", "")],
             nav="Home", body=body, maths=True)
