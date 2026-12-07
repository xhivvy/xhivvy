"""Dissertation project: ground-based transit timing of a hot Jupiter to test for tidal orbital decay.
   Source of truth: the data review report (Data Review Report: Transit-Timing Methodology for Tidal Interaction
   in Hot-Jupiter Hosts). Anything assumed (2027 dates, telescope) is labelled as such on the pages."""
from common import *
import flowcharts as FC

G = "dissertation"
SUB = "Project: transit timing"
PAGES_ = [("dr-overview.html", "Project overview"), ("dr-pipeline.html", "Pipeline & flowcharts"),
          ("dr-timing.html", "Timing analysis"), ("dr-oc.html", "O−C explorer"), ("dr-planner.html", "Transit-window planner"),
          ("dr-precision.html", "Timing precision"), ("dr-animations.html", "Animations"), ("dr-python.html", "Python skeletons"), ("dr-references.html", "References")]

ASSUMED = '<span class="st assumed">assumed</span>'


def st(kind, text):
    return f'<span class="st {kind}">{text}</span>'


# citations: plain text in stage 1; the references page (stage 2) turns them into links
CITES = {}
LINK_REFS = True


def c(*items):
    """c("yee2020", "biswas2026") -> (Yee et al. 2020; Biswas et al. 2026)"""
    parts = []
    for k in items:
        label = CITES.get(k, k)
        parts.append(f'<a class="cite" href="dr-references.html#ref-{k}">{label}</a>' if LINK_REFS else label)
    return "(" + "; ".join(parts) + ")"


def cn(k):
    """A citation without brackets, for table cells."""
    return c(k)[1:-1]


def pager(i):
    prev = PAGES_[i - 1] if i > 0 else None
    nxt = PAGES_[i + 1] if i + 1 < len(PAGES_) else None
    h = '<div class="pager">'
    if prev:
        h += f'<a href="{prev[0]}"><span class="k">← Previous</span>{prev[1]}</a>'
    if nxt:
        h += f'<a class="next" href="{nxt[0]}"><span class="k">Next →</span>{nxt[1]}</a>'
    return h + "</div>"


def reg(file, title, eyebrow, h1, lede, S, i):
    register(file, G, f"{title} · Project · Physics Notebook", eyebrow, h1, lede, S, nav=PAGES_[i][1],
             after=pager(i), maths=True)
    PAGES[-1]["subgroup"] = SUB


CITES.update({
    "yee2020": "Yee et al. 2020", "biswas2026": "Biswas et al. 2026", "winn2025": "Winn &amp; Stefánsson 2025",
    "lopes2026": "Lopes &amp; do Nascimento 2026", "tejada2021": "Tejada Arevalo et al. 2021", "carter2008": "Carter et al. 2008",
    "damiani2015": "Damiani &amp; Lanza 2015", "nediyedath2023": "Nediyedath et al. 2023", "kokori2023": "Kokori et al. 2023",
    "poddany2010": "Poddaný et al. 2010", "patra2017": "Patra et al. 2017", "gimenez1995": "Giménez &amp; Bastero 1995",
    "eastman2010": "Eastman et al. 2010", "kreidberg2015": "Kreidberg 2015", "fm2013": "Foreman-Mackey et al. 2013",
    "collins2017": "Collins et al. 2017", "adao2026": "Adão 2026", "weinberg2017": "Weinberg et al. 2017",
    "albrecht2012": "Albrecht et al. 2012", "basturk2025": "Baştürk et al. 2025", "sodickson2025": "Sodickson &amp; Grunblatt 2025",
    "barnes2017": "Barnes 2017", "hut1981": "Hut 1981", "mandel2002": "Mandel &amp; Agol 2002",
})


# ------------------------------------------------------------------ overview
def overview():
    S = []
    S.append(("project", "The project", section("project", "Project", "What the project measures", prose(
        "Ground-based <b>transit-timing photometry</b> of a hot Jupiter with a G- or F-type host star, to test for tidal "
        "<b>orbital decay</b>. Each new mid-transit time is added to the published timing baseline, and the combined set "
        "is fitted with linear, orbital-decay and apsidal-precession models. The result is then cross-checked against "
        "population-level stellar spin-up. Imaging photometry is the only new data required " + c("adao2026") + ".",
        "The primary target is <b>WASP-12b</b>. The pages under <a href=\"diss-overview.html\">Background: tidal locking "
        "&amp; phase curves</a> are reference reading for the wider topic; this section is the project itself.")
        + '<div class="qcards">'
        '<div class="qcard"><span class="k">Primary question · timing</span><p>Can new ground-based transit-timing '
        'photometry of a G/F-type host strengthen the orbital-decay evidence for ongoing tidal interaction?</p></div>'
        '<div class="qcard"><span class="k">Secondary question · spin-up</span><p>Is the target\'s timing behaviour '
        'consistent with the spin-up pattern for its spectral type?</p></div></div>'
        + callout("gotcha", "What a decay result can and can't say",
                  "The project measures the orbit, not the planet's spin. A preference for the decay model shows the system "
                  "is tidally interacting, not that the planet is synchronously rotating. Light-travel-time effects from an "
                  "unseen companion can't be fully separated from decay with photometry alone " + c("winn2025") + ", so a "
                  "decay preference is reported as <b>consistent with</b> tidal decay, never as proof."))))

    S.append(("measure", "What's measured", section("measure", "Measurables", "One number per transit", prose(
        "The one primary measurable is the <b>mid-transit time</b> \\(T_c \\pm \\sigma\\), in BJD<sub>TDB</sub>. Everything "
        "else is either needed to get \\(T_c\\) or derived from the full set of mid-times. The expected precision is about "
        "<b>1 minute</b> including red noise, from the Carter et al. (2008) approximation (see "
        "<a href=\"dr-pipeline.html\">the pipeline</a>).")
        + table(["Kind", "Quantities"], [
            ["<b>Measured directly</b>, per night", "Time-stamped CCD frames of the field; from them, the target's flux relative to comparison stars, plus airmass, FWHM, sky level and centroid drift"],
            ["<b>Fitted</b> from each light curve", "\\(T_c\\), depth \\((R_p/R_\\star)^2\\), \\(a/R_\\star\\), inclination, residual rms and red-noise factor \\(\\beta\\). Depth and shape are checks: they must agree with published values before \\(T_c\\) is trusted"],
            ["<b>Derived</b> from the timing set", "Period \\(P\\), period derivative \\(dP/dE\\) (and so \\(dP/dt\\)), apsidal-precession parameters, \\(\\Delta\\)BIC between models and, if decay is preferred, \\(Q'_\\star\\)"],
            ["<b>From the literature</b>", "Published mid-times; the host's spectral type, rotation period or \\(v\\sin i\\); the population rotation distributions " + c("lopes2026")],
        ]))))

    S.append(("data", "New vs archive", section("data", "Data", "New observations and archive data", prose(
        "The module allows a mix of new observations and archive data, and the archive data can be ready to use.")
        + '<div class="split" role="img" aria-label="Data split placeholder"><div style="flex:1;background:#ff9e5e">X % new</div>'
          '<div style="flex:3;background:#6cb8ff">Y % archive</div></div>'
        + '<p class="small muted" style="margin-top:6px">Split to be fixed: X and Y are placeholders, and the bar widths are not to scale.</p>'
        + table(["Source", "What it gives", "Notes"], [
            ["New observations " + ASSUMED, "Five nights in mid-March 2027 at a 1 m-class telescope near 37°N (assumed: Calar Alto 1.23 m, to be confirmed)", "One \\(T_c\\) per usable transit"],
            ["Published mid-times", "The literature baseline " + c("yee2020", "biswas2026"), "Tables via VizieR or the journal"],
            ["ETD", "Thousands of amateur and professional mid-times, with quality flags " + c("poddany2010"), "Often in HJD<sub>UTC</sub>: convert"],
            ["ExoClock", "Homogeneous mid-times and light curves " + c("kokori2023"), ""],
            ["TESS", "Light curves refitted homogeneously with the same pipeline", "Via lightkurve from MAST"],
        ])
        + callout("tip", "Two rules for combining data",
                  "<b>Combine at the level of mid-times, never raw flux.</b> Each data set is reduced and fitted on its own; "
                  "only the resulting \\(T_c \\pm \\sigma\\) values are merged.<br><b>Everything on BJD<sub>TDB</sub>.</b> "
                  "ETD times are often HJD<sub>UTC</sub>, and the TDB−UTC offset alone is about 69 s " + c("eastman2010")
                  + ": the same size as the signal."))))

    stages = [
        ["1", "Planning", "Ephemeris, coordinates, site, allocated dates", "ExoClock, TESS Transit Finder, astroplan", "Night plan: target, start/stop UT, airmass curve"],
        ["2", "Acquisition", "Night plan, telescope + CCD + filter", "Telescope control software", "Raw science frames; bias, dark and flat frames; observing log"],
        ["3", "Calibration", "Raw frames", "ccdproc, astropy.io.fits", "Bias-, dark- and flat-corrected frames"],
        ["4", "Photometry", "Calibrated frames, comparison-star list (Gaia DR3)", "photutils or AstroImageJ", "Fluxes of target and comparisons per frame, with sky, FWHM, centroids"],
        ["5", "Light curve", "Fluxes, frame timestamps", "astropy.time, numpy", "Normalised relative light curve: BJD<sub>TDB</sub>, flux, σ"],
        ["6", "Transit fit", "Light curve, priors, limb-darkening coefficients", "batman, emcee", "\\(T_c \\pm \\sigma\\), depth, residual rms, \\(\\beta\\)"],
        ["7", "Timing set", "New \\(T_c\\), published and archival mid-times", "pandas, astroquery, lightkurve", "Homogeneous table: epoch \\(E\\), \\(T_c\\), σ, source"],
        ["8", "Model comparison", "Timing table", "scipy.optimize, emcee", "Linear, decay and apsidal fits; ΔBIC; \\(dP/dt\\); \\(Q'_\\star\\)"],
        ["9", "Spin-up check", "Spectral type, \\(P_{\\rm rot}\\) or \\(v\\sin i\\), population KDEs", "Literature, scipy.stats", "Host's position relative to the spin-up trend for its spectral type"],
    ]
    S.append(("stages", "Stages", section("stages", "Workflow", "Inputs and outputs of each stage", prose(
        "Each stage's output is the next stage's input. Stages 1–2 happen before and at the telescope; 3–6 run in "
        "quick-look form on the same night, so a failed sequence can be repeated on a spare night; 7–9 can be prepared "
        "now on archival data.")
        + table(["#", "Stage", "Input", "Tool", "Output"], stages)
        + '<p class="small muted" style="margin-top:8px">Flowcharts of these stages: <a href="dr-pipeline.html">Pipeline &amp; flowcharts</a>.</p>')))

    tg = [
        ["<b>WASP-12b</b>", "Late F, \\(T_{\\rm eff}\\approx6300\\) K", "11.7", "1.4%", "3.0", "1.0914", st("ok", "primary") + " Usable 9 and 21 Mar; partials 8, 11, 20 Mar; <b>none 12–19 Mar</b>"],
        ["XO-3b", "F-type", "9.9", "≈ 0.9%", "3.0", "3.1915", st("ok", "backup") + " 9 Mar (same night as WASP-12b) and 25 Mar"],
        ["TrES-3b", "G-type", "12.4", "2.7%", "1.3", "1.3062", st("ok", "backup") + " Full transit 15 Mar, 03:40 UT: the only G/F option mid-month"],
        ["WASP-43b", "K7V", "12.4", "2.7%", "1.2", "0.8135", st("open", "fallback") + " 5, 14, 18, 23, 27 Mar, low altitude (31–43°); outside the G/F framing"],
        ["TrES-5b", "Cool dwarf", "13.7", "2.0%", "1.9", "1.4822", st("fail", "not feasible") + " Night-time transits all below 35°"],
        ["WASP-45b", "K2V", "12.0", "1.1%", "1.8", "3.1261", st("fail", "not feasible") + " Below the horizon whenever the Sun is below −12°"],
    ]
    S.append(("targets", "Targets", section("targets", "Targets", "Targets and March 2027 visibility", prose(
        "Visibility from a site at 37.2°N for March 2027 " + ASSUMED + ". A transit counts as usable if the target is "
        "above 30° (airmass &lt; 2) from ingress to egress with the Sun below −12°. Predicted times are good to roughly "
        "±10 min; confirm in ExoClock and the TESS Transit Finder once the dates are fixed. The WASP-12b ephemeris is from "
        + c("nediyedath2023") + ".")
        + table(["Target", "Host", "V", "Depth", "T₁₄ (h)", "P (d)", "March 2027 from 37°N"], tg)
        + callout("gotcha", "Which nights are allocated matters more than which target",
                  "WASP-12b has no night-time transits between 12 and 19 March. If all five nights fall there, the only "
                  "G/F-host option is TrES-3b on 15 March. Asking for at least one night on 8–11 or 20–21 March is the "
                  "single most useful thing to do now. Transits drift about 2.2 h later each night, which is why usable "
                  "nights come in short runs."))))

    feas = [
        ["Method needs only imaging photometry", "Mid-times from differential photometry; spin-up uses published data", st("ok", "confirmed")],
        ["Target bright and deep enough", "WASP-12b: V = 11.7, depth 1.4%: within reach of a 1 m-class telescope", st("ok", "confirmed")],
        ["Timing precision competitive", "≈ 1 min including red noise, comparable to archival points", st("ok", "estimate")],
        ["Full transit fits in a night", "3.0 h transit + baselines ≈ 4–5 h; fits on 9 and 21 March", st("ok", "for those dates")],
        ["Archival baseline available", "Hundreds of mid-times in ETD, ExoClock, TESS and published tables", st("ok", "confirmed")],
        ["Software free and available", "All packages open source", st("ok", "confirmed")],
        ["Backup TrES-5b", "All night-time transits below 35° in March", st("fail", "drop")],
        ["Backup WASP-45b", "Below the horizon during darkness", st("fail", "drop")],
        ["Backups for mid-March", "TrES-3b (15 Mar), WASP-43b (14, 18 Mar); add timing references", st("open", "proposed")],
        ["Allocated dates and telescope/camera", "Not yet known", st("open", "confirm with coordinator")],
    ]
    risks = [
        ["Clouds on the WASP-12b night", "Use the other WASP-12b date, or that night's backup"],
        ["Only ingress or only egress caught", "Fit the partial transit with a stronger prior on duration; \\(T_c\\) is still valid, with a larger error"],
        ["Systematics dominate (focus drift, guiding loss)", "Detrend against the logged covariates; if \\(\\beta > 3\\), report \\(T_c\\) as low weight"],
        ["No usable transit at all", "Feasibility-study fallback: run the full pipeline on archival data and quantify the precision a future observation needs"],
        ["Decay model preferred", "Report as consistent with decay; light-travel-time effects can't be excluded with photometry alone"],
    ]
    S.append(("feasible", "Feasibility", section("feasible", "Checks", "Feasibility and contingency", prose(
        "Feasible in a photometry-only module, with one condition: at least one of the five nights must fall on 8–11 or "
        "20–21 March 2027.")
        + table(["Check", "Result", "Status"], feas)
        + "<h3>Risks and responses</h3>" + table(["Risk", "Response"], risks)
        + prose("Every branch ends in something reportable: a full or partial mid-time, a logged reason for losing the "
                "night, or archival analysis that feeds the feasibility-study fallback."))))
    reg("dr-overview.html", "Project overview", "Dissertation · project", "Transit timing &amp; <em>orbital decay</em>",
        "Ground-based transit-timing photometry of WASP-12b to test for tidal orbital decay, cross-checked against stellar spin-up.",
        S, 0)


# ------------------------------------------------------------------ pipeline
LEGEND = ('<div class="flow-legend"><span><i style="background:rgba(255,158,94,.35)"></i>data</span>'
          '<span><i style="background:rgba(108,184,255,.3)"></i>process</span><span><i style="background:rgba(255,211,110,.35)"></i>decision</span>'
          '<span><i style="background:rgba(94,230,168,.35)"></i>result</span><span><i style="background:rgba(177,140,255,.35)"></i>start / end</span></div>')


def chart(key, caption):
    ch = FC.CHARTS[key]()
    preamble = ("% Preamble:\n% \\usepackage{tikz}\n% \\usetikzlibrary{positioning, arrows.meta, shapes.geometric, calc}\n"
                "\\begin{figure}[htbp]\n\\centering\n\\resizebox{\\linewidth}{!}{%\n")
    end = "}\n\\caption{" + caption + "}\n\\label{fig:" + key + "}\n\\end{figure}"
    body = "\n".join(l for l in ch.tikz().splitlines() if not l.startswith("%"))
    return (f'<div class="flowwrap">{ch.svg()}</div>{LEGEND}'
            f'<details class="tikz"><summary>TikZ source for the report<span class="k">LaTeX</span></summary><div class="in">'
            + code(preamble + body + "\n" + end, "latex", f"{key}-flowchart.tex")
            + '<p class="small muted">Compiles in Overleaf with the four libraries in the comment. The '
              '<code>\\resizebox</code> fits it to the text width; remove it to keep the natural size.</p></div></details>')


def pipeline():
    S = []
    S.append(("reduction", "Reduction pipeline", section("reduction", "Flowchart 1", "From raw frames to a mid-transit time", prose(
        "Reduction runs along the top row, back along the middle, and the fit along the bottom. The only inputs from "
        "outside the night's data are the calibration masters, the Gaia comparison list, and the site and target "
        "coordinates for the time conversion.")
        + chart("reduction", "Reduction pipeline: from raw CCD frames to a mid-transit time.")
        + "<h3>The steps</h3>" + table(["Step", "What happens", "Tool"], [
            ["Master calibrations", "Median-combine biases; bias-subtract and combine darks; bias- and dark-subtract, combine and normalise flats", "ccdproc"],
            ["Calibrate frames", "calibrated = (raw − bias − dark × t<sub>exp</sub>/t<sub>dark</sub>) / flat; inspect a few frames for cosmic rays, trails, frost", "ccdproc"],
            ["Align &amp; centroid", "Find target and comparisons from Gaia positions, refine centroids; record drift, FWHM, sky per frame", "photutils"],
            ["Aperture photometry", "Circular aperture plus sky annulus at several radii (e.g. 1.5–3 × FWHM); keep the radius with the lowest out-of-transit scatter", "photutils (or AstroImageJ)"],
            ["Ensemble differential", "Target flux ÷ summed comparison flux; drop any comparison whose own ratio shows trends", "numpy"],
            ["UTC → BJD<sub>TDB</sub>", "Convert each mid-exposure time with the site location and target coordinates " + c("eastman2010"), "astropy.time"],
            ["Clean &amp; normalise", "Sigma-clip (e.g. 4σ), drop clouded frames, divide by the out-of-transit median, set errors from out-of-transit rms", "astropy.stats"],
            ["Transit fit", "batman model × low-order airmass baseline; Gaussian priors on \\(R_p/R_\\star\\), \\(a/R_\\star\\), \\(i\\); tabulated limb darkening " + c("kreidberg2015"), "batman"],
            ["Posterior + red noise", "Sample with emcee; inflate errors by the time-averaging factor \\(\\beta\\); accept only if depth and duration match the literature within ~2σ " + c("fm2013"), "emcee"],
        ]))))
    S.append(("oc", "O−C comparison", section("oc", "Flowchart 2", "Building the O−C diagram and comparing models", prose(
        "The new \\(T_c\\) joins the archive at the level of mid-times. Three ephemeris models are fitted on equal footing, "
        "and decay is not assumed " + c("yee2020", "winn2025") + ". The model with the lowest BIC is preferred; "
        "\\(\\Delta\\)BIC &gt; 10 counts as very strong. Equations are on the timing-analysis page (stage 2).")
        + chart("oc", "Timing analysis: combining mid-times and comparing linear, decay and apsidal-precession models."))))
    S.append(("nightly", "Nightly decisions", section("nightly", "Flowchart 3", "What to do on each observing night", prose(
        "The order of checks for each of the five nights " + ASSUMED + ". Dates come from the March 2027 visibility "
        "table on the <a href=\"dr-overview.html#targets\">overview</a>.")
        + chart("nightly", "Nightly decision tree for the observing run.")
        + "<h3>Checklist</h3>" + prose(
            "<ul><li><b>Before the trip:</b> fix the dates and rerun the windows; make Gaia DR3 finder charts with 3–6 "
            "comparison stars within about 1 mag of the target; run the whole pipeline on an archival TESS or ETD light "
            "curve of WASP-12b.</li>"
            "<li><b>Afternoon:</b> ≥ 20 bias frames and ≥ 10 darks at the science exposure; check the clock synchronisation and note its offset.</li>"
            "<li><b>Evening twilight:</b> ≥ 10 sky flats in the science filter, peaking at 30–50% of full well.</li>"
            "<li><b>Acquisition:</b> centre the target with all comparisons on the chip; defocus slightly if needed to stay linear (XO-3, V = 9.9, almost certainly needs it).</li>"
            "<li><b>Sequence:</b> fixed exposure, cadence about 30–120 s, from ≥ 30–60 min before ingress to ≥ 30–60 min after egress; autoguide; no refocusing, filter changes or re-pointing (log the time if unavoidable).</li>"
            "<li><b>Quick look:</b> reduce roughly the same night and check the transit depth; flag the night for a repeat if it's missing.</li>"
            "<li><b>Morning:</b> dawn flats if the evening set failed, closing bias and darks, and copy the raw data to two places.</li></ul>"))))
    S.append(("tools", "Equipment & software", section("tools", "Tools", "Equipment, archives and software", table(["Item", "Purpose", "Notes"], [
        ["Telescope " + ASSUMED, "Transit time series", "Calar Alto 1.23 m f/8 Ritchey–Chrétien, 37.2°N, 2168 m; confirm with the module coordinator"],
        ["Optical CCD imager", "Target and comparisons in one field", "Field needs ≥ 3 comparisons of similar brightness"],
        ["Broadband filter (R/r′ or I/i′)", "One filter for the whole sequence", "Redder filters reduce limb darkening and extinction"],
        ["GPS/NTP-synchronised clock", "Absolute timestamps", "Timing error goes straight into \\(T_c\\); note whether DATE-OBS is the start or middle of the exposure"],
        ["Calibration frames", "Remove detector signatures", "Flats in the science filter, same night"],
        ["Observing log", "Clouds, seeing, focus changes, guiding losses", "Explains systematics later"],
    ]) + table(["Resource", "Used for", "Stage"], [
        ["ExoClock " + c("kokori2023"), "Ephemerides, predictions, homogeneous mid-times", "1, 7"],
        ["Exoplanet Transit Database " + c("poddany2010"), "Amateur and professional mid-times with quality flags", "1, 7"],
        ["TESS Transit Finder", "Transit windows with airmass for a site and date", "1"],
        ["NASA Exoplanet Archive", "System parameters for priors and \\(Q'_\\star\\)", "6, 8"],
        ["MAST (TESS)", "Space-based light curves to refit for mid-times", "7"],
        ["Gaia DR3", "Comparison stars: positions, magnitudes, colours, variability flags", "4"],
        ["SIMBAD", "Spectral types and identifiers", "9"],
    ]) + table(["Package", "Role"], [
        ["numpy, scipy, matplotlib, pandas", "Arrays, optimisation, statistics, plots, timing tables"],
        ["astropy (io.fits, time, coordinates, stats)", "FITS I/O, UTC → BJD<sub>TDB</sub>, sigma clipping"],
        ["ccdproc", "Master bias, dark and flat; calibrating science frames"],
        ["photutils", "Centroiding, aperture and sky-annulus photometry"],
        ["astroquery · astroplan", "Gaia, SIMBAD, VizieR, MAST and Exoplanet Archive queries · visibility and airmass"],
        ["lightkurve", "Downloading and cleaning TESS light curves"],
        ["batman · emcee (+ corner)", "Transit model " + c("kreidberg2015") + " · MCMC posteriors " + c("fm2013")],
        ["AstroImageJ (optional)", "Independent cross-check of photometry and fit; the standard tool for ETD/ExoClock submissions " + c("collins2017")],
    ]) + code("pip install astropy ccdproc photutils astroquery astroplan lightkurve batman-package emcee corner pandas", "bash", "install everything"))))
    reg("dr-pipeline.html", "Pipeline & flowcharts", "Dissertation · project", "Pipeline &amp; <em>flowcharts</em>",
        "The reduction pipeline, O−C model comparison and nightly decision tree, as diagrams with TikZ source for the report.",
        S, 1)


def build():
    overview(); pipeline(); timing(); oclab(); planner(); precision(); animations(); python_page(); references()


# ------------------------------------------------------------------ references (checked 6 Dec 2026)
ADS = "https://ui.adsabs.harvard.edu/abs/"
AX = "https://arxiv.org/abs/"
DOI = "https://doi.org/"
# key: (label, authors, year, title, venue, [(link text, url)], status, group, bibkey)
#  status: "ok" = checked against ADS / arXiv / publisher record; "check" = could not be verified yet
REFS = {
    "yee2020": ("Yee et al. 2020", "Yee, S. W., Winn, J. N., Knutson, H. A., et al.", 2020, "The orbit of WASP-12b is decaying",
                "ApJL 888, L5", [("DOI", DOI + "10.3847/2041-8213/ab5c16"), ("arXiv", AX + "1911.09131")], "ok", "wasp12", "Yee2020"),
    "biswas2026": ("Biswas et al. 2026", "Biswas, S., Jiang, I.-G., Yeh, L.-C., et al.", 2026,
                   "Revisiting the orbital dynamics of the hot Jupiter WASP-12 b with new transit times",
                   "arXiv:2510.06589 (v2, Mar 2026); journal version to check", [("arXiv", AX + "2510.06589")], "ok", "wasp12", "Biswas2026"),
    "winn2025": ("Winn &amp; Stefánsson 2025", "Winn, J. N., &amp; Stefánsson, G.", 2025,
                 "Orbital decay candidates reconsidered: WASP-4 b is not decaying and Kepler-1658 b is not a planet",
                 "PSJ 6, 300", [("DOI", DOI + "10.3847/PSJ/ae21db"), ("arXiv", AX + "2510.05229")], "ok", "wasp12", "WinnStefansson2025"),
    "patra2017": ("Patra et al. 2017", "Patra, K. C., Winn, J. N., Holman, M. J., et al.", 2017, "The apparently decaying orbit of WASP-12b",
                  "AJ 154, 4", [("ADS", ADS + "2017AJ....154....4P"), ("DOI", DOI + "10.3847/1538-3881/aa6d75")], "ok", "wasp12", "Patra2017"),
    "nediyedath2023": ("Nediyedath et al. 2023", "Nediyedath, A. S., Fowler, M. J., Norris, A., et al.", 2023,
                       "An orbital solution for WASP-12 b: updated ephemeris and evidence for decay leveraging citizen science data",
                       "JAAVSO 51(2)", [("arXiv", AX + "2306.17473")], "ok", "wasp12", "Nediyedath2023"),
    "wong2022": ("Wong et al. 2022", "Wong, I., et al.", 2022,
                 "TESS revisits WASP-12: updated orbital decay rate and constraints on atmospheric variability",
                 "AJ 163, 175", [("ADS", ADS + "2022AJ....163..175W"), ("arXiv", AX + "2201.08370")], "ok", "wasp12", "Wong2022"),
    "kutluay2026": ("Kutluay et al. 2026", "Kutluay, A. C., Baştürk, Ö., Barker, A. J., et al.", 2026,
                    "Chasing the tides: searching for orbital decay signatures in transit timing data and tidal models for 20 hot Jupiters",
                    "PASP 138, 024405", [("arXiv", AX + "2602.01446")], "ok", "decay", "Kutluay2026"),
    "basturk2025": ("Baştürk et al. 2025", "Baştürk, Ö., Kutluay, A. C., Barker, A., et al.", 2025, "The orbit of WASP-4 b is in decay",
                    "MNRAS 541, 714", [("arXiv", AX + "2506.15022")], "ok", "decay", "Basturk2025"),
    "sodickson2025": ("Sodickson &amp; Grunblatt 2025", "Sodickson, N., &amp; Grunblatt, S.", 2025,
                      "In search of decay: an analysis of transit times of hot Jupiters in main-sequence and post-main-sequence systems",
                      "ApJ 993, 78", [("DOI", DOI + "10.3847/1538-4357/adfd60"), ("arXiv", AX + "2508.18355")], "ok", "decay", "SodicksonGrunblatt2025"),
    "weinberg2017": ("Weinberg et al. 2017", "Weinberg, N. N., Sun, M., Arras, P., &amp; Essick, R.", 2017, "Tidal dissipation in WASP-12",
                     "ApJL 849, L11", [("DOI", DOI + "10.3847/2041-8213/aa9113"), ("arXiv", AX + "1710.00858")], "ok", "decay", "Weinberg2017"),
    "tejada2021": ("Tejada Arevalo et al. 2021", "Tejada Arevalo, R. A., Winn, J. N., &amp; Anderson, K. R.", 2021,
                   "Further evidence for tidal spin-up of hot Jupiter host stars", "ApJ (2021); volume and page to check",
                   [("DOI", DOI + "10.3847/1538-4357/ac1429"), ("arXiv", AX + "2107.05759")], "ok", "spin", "TejadaArevalo2021"),
    "lopes2026": ("Lopes &amp; do Nascimento 2026", "Lopes, …, &amp; do Nascimento, J.-D.", 2026, "(title from your references.bib)",
                  "not found in an ADS/arXiv search on 6 Dec 2026", [], "check", "spin", "Lopes2026"),
    "damiani2015": ("Damiani &amp; Lanza 2015", "Damiani, C., &amp; Lanza, A. F.", 2015,
                    "Evolution of angular-momentum-losing exoplanetary systems. Revisiting Darwin stability",
                    "A&amp;A 574, A39", [("DOI", DOI + "10.1051/0004-6361/201424318")], "ok", "spin", "DamianiLanza2015"),
    "albrecht2012": ("Albrecht et al. 2012", "Albrecht, S., Winn, J. N., Johnson, J. A., et al.", 2012,
                     "Obliquities of hot Jupiter host stars: evidence for tidal interactions and primordial misalignments",
                     "ApJ 757, 18", [("ADS", ADS + "2012ApJ...757...18A"), ("arXiv", AX + "1206.6105")], "ok", "spin", "Albrecht2012"),
    "barnes2017": ("Barnes 2017", "Barnes, R.", 2017, "Tidal locking of habitable exoplanets", "CeMDA 129, 509",
                   [("ADS", ADS + "2017CeMDA.129..509B"), ("arXiv", AX + "1708.02981")], "ok", "spin", "Barnes2017"),
    "hut1981": ("Hut 1981", "Hut, P.", 1981, "Tidal evolution in close binary systems", "A&amp;A 99, 126",
                [("ADS", ADS + "1981A&A....99..126H")], "ok", "spin", "Hut1981"),
    "carter2008": ("Carter et al. 2008", "Carter, J. A., Yee, J. C., Eastman, J., Gaudi, B. S., &amp; Winn, J. N.", 2008,
                   "Analytic approximations for transit light-curve observables, uncertainties, and covariances", "ApJ 689, 499",
                   [("arXiv", AX + "0805.0238")], "ok", "methods", "Carter2008"),
    "gimenez1995": ("Giménez &amp; Bastero 1995", "Giménez, A., &amp; Bastero, M.", 1995,
                    "A revision of the ephemeris-curve equations for eclipsing binaries with apsidal motion", "Ap&amp;SS 226, 99",
                    [("DOI", DOI + "10.1007/BF00626903")], "ok", "methods", "GimenezBastero1995"),
    "eastman2010": ("Eastman et al. 2010", "Eastman, J., Siverd, R., &amp; Gaudi, B. S.", 2010,
                    "Achieving better than 1 minute accuracy in the heliocentric and barycentric Julian dates", "PASP 122, 935",
                    [("ADS", ADS + "2010PASP..122..935E"), ("DOI", DOI + "10.1086/655938")], "ok", "methods", "Eastman2010"),
    "mandel2002": ("Mandel &amp; Agol 2002", "Mandel, K., &amp; Agol, E.", 2002, "Analytic light curves for planetary transit searches",
                   "ApJL 580, L171", [("ADS", ADS + "2002ApJ...580L.171M")], "ok", "methods", "MandelAgol2002"),
    "kreidberg2015": ("Kreidberg 2015", "Kreidberg, L.", 2015, "batman: BAsic Transit Model cAlculatioN in Python", "PASP 127, 1161",
                      [("ADS", ADS + "2015PASP..127.1161K")], "ok", "methods", "Kreidberg2015"),
    "fm2013": ("Foreman-Mackey et al. 2013", "Foreman-Mackey, D., Hogg, D. W., Lang, D., &amp; Goodman, J.", 2013,
               "emcee: the MCMC hammer", "PASP 125, 306", [("ADS", ADS + "2013PASP..125..306F"), ("arXiv", AX + "1202.3665")], "ok", "methods", "ForemanMackey2013"),
    "collins2017": ("Collins et al. 2017", "Collins, K. A., Kielkopf, J. F., Stassun, K. G., &amp; Hessman, F. V.", 2017,
                    "AstroImageJ: image processing and photometric extraction for ultra-precise astronomical light curves", "AJ 153, 77",
                    [("DOI", DOI + "10.3847/1538-3881/153/2/77"), ("arXiv", AX + "1601.02622")], "ok", "methods", "Collins2017"),
    "kokori2023": ("Kokori et al. 2023", "Kokori, A., Tsiaras, A., Edwards, B., et al.", 2023,
                   "ExoClock Project. III. 450 new exoplanet ephemerides from ground and space observations", "ApJS 265, 4",
                   [("arXiv", AX + "2209.09673")], "ok", "archives", "Kokori2023"),
    "poddany2010": ("Poddaný et al. 2010", "Poddaný, S., Brát, L., &amp; Pejcha, O.", 2010,
                    "Exoplanet Transit Database. Reduction and processing of the photometric data of exoplanet transits", "New Astron. 15, 297",
                    [("ADS", ADS + "2010NewA...15..297P"), ("arXiv", AX + "0909.2548")], "ok", "archives", "Poddany2010"),
    "adao2026": ("Adão 2026", "Adão, J.", 2026, "Literature review", "PHYC40890, University College Dublin (unpublished)", [], "own", "archives", "Adao2026"),
}
GROUPS_R = [("wasp12", "WASP-12b timing"), ("decay", "Orbital decay and tidal dissipation"), ("spin", "Tides and stellar spin"),
            ("methods", "Methods and software"), ("archives", "Archives and project documents")]
for k, v in REFS.items():
    CITES[k] = v[0]


def ref_item(k):
    lab, au, yr, ti, ve, links, stt, _, bk = REFS[k]
    chip = {"ok": st("ok", "checked"), "check": st("open", "to check"), "own": st("assumed", "own work")}[stt]
    ls = " · ".join(f'<a href="{u}">{t}</a>' for t, u in links)
    return (f'<li id="ref-{k}">{au} {yr}, <i>{ti}</i>, {ve}. {ls} {chip} '
            f'<span class="muted small">key: <code>{bk}</code></span></li>')


def bibtex():
    out = []
    for k, (lab, au, yr, ti, ve, links, stt, g, bk) in REFS.items():
        if stt != "ok":
            continue
        doi = next((u.replace(DOI, "") for t, u in links if t == "DOI"), None)
        ax = next((u.replace(AX, "") for t, u in links if t == "arXiv"), None)
        authors = au.replace("&amp;", "and").replace(", et al.", " and others").replace(" and and", " and")
        e = [f"@article{{{bk},", f"  author = {{{authors}}},", f"  title = {{{ti}}},", f"  year = {{{yr}}},",
             f"  note = {{{ve.replace('&amp;', chr(92) + '&')}}},"]
        if doi: e.append(f"  doi = {{{doi}}},")
        if ax: e.append(f"  eprint = {{{ax}}}, archivePrefix = {{arXiv}},")
        e.append("}")
        out.append("\n".join(e))
    return "\n\n".join(out)


def references():
    S = [("about", "About", section("about", "References", "Sources for the project pages", prose(
        "Each entry was checked on 6 December 2026 against an ADS, arXiv or publisher record: authors, year, title and "
        "journal details. Entries marked <span class=\"st open\">to check</span> could not be confirmed and should not be "
        "cited until they are. The <code>key</code> next to each entry is a suggestion; rename it to match your "
        "<code>references.bib</code>.")))]
    for g, title in GROUPS_R:
        keys = [k for k, v in REFS.items() if v[7] == g]
        S.append((g, title.split(" and ")[0], section(g, "References", title,
                  '<ol class="refs">' + "".join(ref_item(k) for k in keys) + "</ol>")))
    S.append(("bibtex", "BibTeX", section("bibtex", "Export", "BibTeX for the checked entries", prose(
        "A starting point only: author lists are shortened and the journal goes in <code>note</code>. For exact entries, "
        "open each record on ADS and use <b>Export → BibTeX</b>.") + code(bibtex(), "latex", "project-references.bib"))))
    reg("dr-references.html", "References", "Dissertation · project", "Project <em>references</em>",
        "Every source used on the project pages, checked against ADS or arXiv, with links and BibTeX.", S, len(PAGES_) - 1)


# ------------------------------------------------------------------ timing analysis
def timing():
    S = []
    S.append(("fit", "Fitting one transit", section("fit", "Step 1", "From a light curve to one mid-transit time", prose(
        "Each night's light curve is fitted with a transit model multiplied by a low-order baseline in airmass \\(X\\):"
        "\\[F(t)=F_{\\rm transit}\\big(t;\\,T_c,\\,R_p/R_\\star,\\,a/R_\\star,\\,i,\\,u_1,\\,u_2\\big)\\times\\big(c_0+c_1X(t)\\big).\\]"
        "The transit shape comes from batman " + c("kreidberg2015") + ", which uses the analytic Mandel &amp; Agol form "
        + c("mandel2002") + ". The period is fixed at the literature value; \\(R_p/R_\\star\\), \\(a/R_\\star\\) and \\(i\\) take "
        "Gaussian priors; \\(u_1, u_2\\) come from tables for the host's \\(T_{\\rm eff}\\), \\(\\log g\\) and the filter. emcee "
        + c("fm2013") + " samples the posterior, and \\(T_c\\) is its median with 16th–84th percentile errors.",
        "<b>Red noise.</b> Bin the residuals into groups of \\(N\\) points (on timescales near the ingress duration) and "
        "compare their rms \\(\\sigma_N\\) with the white-noise expectation:"
        "\\[\\sigma_N^{\\rm white}=\\frac{\\sigma_1}{\\sqrt N}\\sqrt{\\frac{M}{M-1}},\\qquad \\beta=\\frac{\\sigma_N}{\\sigma_N^{\\rm white}}\\geq1,\\]"
        "where \\(M\\) is the number of bins. Multiply the point errors by \\(\\beta\\) and refit. Accept the fit only if "
        "depth and duration agree with the literature within about 2σ.")
        + callout("tip", "Expected precision", "For a trapezoid-shaped transit, Carter et al. " + c("carter2008") + " give "
                  "\\(\\sigma_{T_c}\\approx\\dfrac{\\sigma}{\\delta}\\sqrt{\\dfrac{\\tau\\,\\Delta t}{2}}\\) for per-point scatter "
                  "\\(\\sigma\\), cadence \\(\\Delta t\\), depth \\(\\delta\\) and ingress time \\(\\tau\\). For WASP-12b "
                  "(\\(\\delta=0.014\\), \\(\\tau\\approx22\\) min) with 2 mmag at 60 s this gives about 0.4 min in white "
                  "noise, roughly 1 min after a red-noise factor of 2–3."))))

    S.append(("timeset", "The timing set", section("timeset", "Step 2", "Building a homogeneous set of mid-times", prose(
        "<ul><li><b>Collect</b> published mid-times " + c("yee2020", "biswas2026") + ", ExoClock " + c("kokori2023")
        + " and ETD " + c("poddany2010") + " entries, and TESS mid-times fitted with the same pipeline.</li>"
        "<li><b>Convert to BJD<sub>TDB</sub></b> " + c("eastman2010") + ". Many ETD times are HJD in UTC; the TDB−UTC offset "
        "alone is about 69 s, the same size as the signal.</li>"
        "<li><b>Clean:</b> keep good-quality amateur timings (e.g. ETD data quality ≤ 3) and remove duplicates of the same "
        "transit reanalysed in several papers.</li>"
        "<li><b>Assign epochs:</b> an integer \\(E\\) for each transit relative to a reference \\(t_0\\).</li></ul>"))))

    S.append(("models", "The three models", section("models", "Step 3", "Linear, decay and apsidal-precession models", prose(
        "<b>Linear ephemeris</b> (\\(k=2\\): \\(t_0, P\\)):"
        "\\[t(E)=t_0+P\\,E.\\]"
        "<b>Orbital decay</b> (\\(k=3\\): \\(t_0, P, dP/dE\\)), a constant period derivative " + c("patra2017") + ":"
        "\\[t(E)=t_0+P\\,E+\\tfrac12\\,\\frac{dP}{dE}\\,E^2,\\qquad \\frac{dP}{dt}=\\frac1P\\,\\frac{dP}{dE}.\\]"
        "<b>Apsidal precession</b> (\\(k=5\\): \\(t_0, P_s, e, \\omega_0, d\\omega/dE\\)): a slightly eccentric orbit whose "
        "periastron precesses, in the form of Giménez &amp; Bastero " + c("gimenez1995") + " as used for WASP-12b "
        + c("patra2017", "yee2020") + ":"
        "\\[t(E)=t_0+P_s\\,E-\\frac{e\\,P_a}{\\pi}\\cos\\omega(E),\\qquad \\omega(E)=\\omega_0+\\frac{d\\omega}{dE}E,\\qquad "
        "P_s=P_a\\Big(1-\\frac{1}{2\\pi}\\frac{d\\omega}{dE}\\Big),\\]"
        "with \\(P_s\\) the sidereal and \\(P_a\\) the anomalistic period.",
        "<b>Comparing them.</b> Each model is fitted by \\(\\chi^2\\) minimisation and then sampled with emcee. With \\(n\\) "
        "mid-times,"
        "\\[\\mathrm{BIC}=\\chi^2+k\\ln n,\\]"
        "and the lowest BIC wins; \\(\\Delta\\mathrm{BIC}>10\\) counts as very strong preference. The \\(k\\ln n\\) term "
        "penalises the extra parameters of the decay and precession models.",
        "<b>If decay is preferred</b>, the constant-phase-lag tidal model links the decay rate to the modified stellar tidal "
        "quality factor " + c("patra2017") + ":"
        "\\[\\frac{dP}{dt}=-\\frac{27\\pi}{2Q'_\\star}\\left(\\frac{M_p}{M_\\star}\\right)\\left(\\frac{R_\\star}{a}\\right)^{5}"
        "\\quad\\Longrightarrow\\quad Q'_\\star=-\\frac{27\\pi}{2}\\left(\\frac{M_p}{M_\\star}\\right)\\left(\\frac{R_\\star}{a}\\right)^{5}\\left(\\frac{dP}{dt}\\right)^{-1}.\\]"))))

    pub = [
        [cn("patra2017"), "\\(-29 \\pm 3\\)", "—", "Constant period derivative fits; decay and apsidal precession not yet distinguishable"],
        [cn("yee2020"), "\\(-29 \\pm 2\\)", "\\(1.8\\times10^5\\)", "Decay favoured over precession by ΔBIC = 22.3"],
        [cn("wong2022"), "\\(-29.81 \\pm 0.94\\)", "—", "TESS update"],
        [cn("biswas2026"), "\\(-31.97 \\pm 0.80\\)", "\\((1.52 \\pm 0.038)\\times10^5\\)", "391 light curves refitted homogeneously (arXiv v2)"],
        [cn("kutluay2026"), "\\(-29.4 \\pm 4.0\\)", "—", "Homogeneous analysis of 20 hot Jupiters"],
    ]
    S.append(("published", "WASP-12b so far", section("published", "Context", "Published decay rates for WASP-12b",
        table(["Study", "dP/dt (ms yr⁻¹)", "Q′★", "Notes"], pub)
        + callout("why", "Why WASP-12b is the target",
                  "Winn &amp; Stefánsson " + c("winn2025") + " combined transit times with radial velocities and found that, "
                  "for WASP-12, the data firmly exclude a light-travel-time explanation, whereas WASP-4's apparent decay is "
                  "better explained by a distant companion. Among known hot Jupiters, WASP-12b is the one with compelling "
                  "evidence for decay. Photometry alone can't repeat their radial-velocity test, which is why this project "
                  "reports \"consistent with decay\"."))))

    S.append(("predict", "One new point", section("predict", "Step 4", "What one 2027 mid-time adds", prose(
        "A single new \\(T_c\\) barely moves a fit to hundreds of points. Its value is as a <b>prediction test</b>: before "
        "observing, record the \\(T_c\\) that the best-fit linear and decay models predict for that epoch. The two "
        "predictions separate quadratically with time, so the newest points carry the most leverage. Where the new time "
        "lands, relative to each prediction and its uncertainty, is the result to report, null or not.",
        "Try this in the <a href=\"diss-fit.html\">fitting lab</a> for the general idea; the O−C explorer for WASP-12b "
        "comes in stage 3."))))

    S.append(("spin", "Spin-up cross-check", section("spin", "Secondary question", "The spin-up cross-check", prose(
        "No new observations: the timing result is set beside published rotation data for the host and its spectral class. "
        "Hot Jupiter hosts tend to spin faster than comparable stars with wider or smaller planets " + c("tejada2021") + ".",
        "<ul><li><b>Host rotation:</b> a literature period, or a Lomb–Scargle period from TESS if spots are visible. "
        "Otherwise an upper limit from \\(P_{\\rm rot}\\le 2\\pi R_\\star/(v\\sin i)\\).</li>"
        "<li><b>Population:</b> compare with hot-Jupiter-host and field-star distributions for the same spectral type "
        + c("lopes2026") + ".</li></ul>")
        + table(["Timing result", "Host spun up?", "Reading"], [
            ["Decay preferred", "No", "Consistent with weak tidal coupling in a shallow convective envelope " + c("damiani2015") + "; the tide acts on the orbit without measurably changing the star's spin"],
            ["Decay preferred", "Yes", "The two lines of evidence agree"],
            ["No decay", "Yes", "Spin-up may record past interaction that current timing can't detect"],
            ["No decay", "No", "No evidence for ongoing interaction at the achievable precision"],
        ])
        + callout("mine", "WASP-12 is the first case",
                  "A late-F host (\\(T_{\\rm eff}\\approx6300\\) K) with slow, probably misaligned rotation "
                  + c("albrecht2012") + ", yet a decaying orbit. Worth stating explicitly in the report."))))
    reg("dr-timing.html", "Timing analysis", "Dissertation · project", "Timing <em>analysis</em>",
        "Fitting each transit, building the timing set, the three ephemeris models, BIC, \\(Q'_\\star\\) and the spin-up cross-check.",
        S, 2)


# ------------------------------------------------------------------ stage 3: labs
KIT = '<script src="assets/labkit.js" defer></script><script src="assets/tmodels.js" defer></script>'
SIMULATED = '<span class="st open">simulated data</span>'


def oclab():
    lab = """<div class="lab" id="oclab">
<div class="panel wide"><canvas id="oc-plot" aria-label="O minus C diagram with linear, decay and apsidal fits"></canvas></div>
<div class="panel"><h4>What is really happening</h4><div class="presets" id="oc-truth"></div><div class="ctrls one" id="oc-truthctl"></div></div>
<div class="panel"><h4>The data set</h4><div class="ctrls one" id="oc-datactl"></div>
<h4 style="margin-top:12px">Show fits</h4><div class="presets" id="oc-show"></div>
<div class="presets" style="margin-top:10px"><button type="button" id="oc-add">Add my 2027 point</button><button type="button" id="oc-new">New random data</button></div></div>
<div class="panel"><h4>Model comparison</h4><div class="tbl" id="oc-table"></div></div>
<div class="panel"><h4>Numbers</h4><p class="lab-verdict" id="oc-verdict"></p><div class="readouts two" id="oc-read"></div></div>
</div>""" + KIT + '<script src="assets/oclab.js" defer></script>'
    S = [("lab", "Explore", section("lab", "Interactive", "Fit the three timing models yourself",
            prose("<p>" + SIMULATED + " Synthetic WASP-12b-like mid-times, one observing season per year (November to March) from "
                  "2008. Choose what the orbit is really doing, then see whether the linear, decay and apsidal-precession fits "
                  "can tell. The 2027 point is placed on the assumed night of 9 March 2027 " + ASSUMED + ".</p>") + lab)),
         ("how", "How it works", section("how", "Behind the explorer", "Models, BIC and what is real here", prose(
            "<p>Each simulated mid-time is the chosen truth plus Gaussian noise with a per-point error between 0.5 and 2 minutes "
            "(times the noise slider). The three models are fitted by weighted least squares, as on the "
            "<a href=\"dr-timing.html#models\">timing analysis</a> page:</p>"
            "\\[t_{\\rm lin}=t_0+PE,\\qquad t_{\\rm dec}=t_0+PE+\\tfrac12\\frac{dP}{dE}E^2,\\qquad "
            "t_{\\rm aps}=t_0+P_sE-\\frac{eP_a}{\\pi}\\cos\\omega(E),\\]"
            "<p>with \\(\\omega(E)=\\omega_0+\\dot\\omega E\\) " + c("gimenez1995", "patra2017") + ". The apsidal fit scans 160 "
            "precession periods between 4 and 60 years and solves the rest linearly, so it is a quick approximation to a full "
            "five-parameter fit. Models are ranked by \\(\\mathrm{BIC}=\\chi^2+k\\ln n\\); the draft's threshold for a clear "
            "preference is \\(\\Delta\\mathrm{BIC}>10\\).</p>"
            "<p>\\(Q'_\\star\\) is computed from the fitted \\(dP/dt\\) with eq. 14 of " + cn("patra2017") + ", using "
            "\\(M_p/M_\\star=9.9\\times10^{-4}\\) and \\(a/R_\\star=3.097\\) as there:</p>"
            "\\[Q'_\\star=-\\frac{27\\pi}{2}\\,\\frac{M_p}{M_\\star}\\left(\\frac{R_\\star}{a}\\right)^5\\left(\\frac{dP}{dt}\\right)^{-1}.\\]"
            "<p>The only literature numbers in the simulation are the reference ephemeris used to place epochs in time "
            + c("nediyedath2023") + " and the two \\(Q'_\\star\\) inputs. The default true \\(dP/dt=-29\\) ms/yr matches the "
            "published values on the <a href=\"dr-timing.html#published\">timing analysis</a> page. Everything else, including "
            "how many points there are and how noisy they are, is made up for the demonstration.</p>") +
            callout("gotcha", "Things to try",
                    "<ul><li>Shorten the baseline to 2012: decay and precession become indistinguishable.</li>"
                    "<li>Set the truth to apsidal precession with a long period: the decay fit can still win on BIC over a "
                    "short baseline, which is why " + cn("yee2020") + " needed the occultation timings too.</li>"
                    "<li>Set the 2027 error to 1 minute (the draft's target) and add the point: how many σ apart are the "
                    "predictions?</li></ul>"))),
         ]
    reg("dr-oc.html", "O−C explorer", "Dissertation · project · interactive", "O−C <em>explorer</em>",
        "Simulated WASP-12b timings with linear, decay and apsidal-precession fits, live χ² and BIC, and a 2027 point to test the predictions.",
        S, 3)


def planner():
    lab = """<div class="lab" id="planner">
<div class="panel wide"><h4>Target</h4><div class="presets" id="pl-targets"></div><p class="lab-info" id="pl-info"></p></div>
<div class="panel"><h4>Dates and site</h4><div class="ctrls one">
<div class="ctrl"><label for="pl-start">From (UT date)</label><input type="date" id="pl-start"></div>
<div class="ctrl"><label for="pl-end">To (UT date)</label><input type="date" id="pl-end"></div>
<div class="ctrl"><label for="pl-lat">Latitude (°N)</label><input type="number" id="pl-lat" step="0.0001" value="37.2236"></div>
<div class="ctrl"><label for="pl-lon">Longitude (°E)</label><input type="number" id="pl-lon" step="0.0001" value="-2.5461"></div>
<div class="ctrl"><label class="chk"><input type="checkbox" id="pl-all"> Also list transits with nothing observable</label></div></div></div>
<div class="panel"><h4>Limits</h4><div class="ctrls one" id="pl-ctrls"></div></div>
<div class="panel wide"><div class="tbl" id="pl-table"></div></div>
<div class="panel wide"><canvas id="pl-plot" aria-label="Night-by-night strips showing darkness, target altitude and transit windows"></canvas></div>
</div><script src="assets/labkit.js" defer></script><script src="assets/planner.js" defer></script>"""
    src = table(["Target", "Coordinates (J2000)", "Ephemeris \\(T_0\\), \\(P\\)", "\\(T_{14}\\)"], [
        ["WASP-12b", "ETD", cn("nediyedath2023") + " (BJD<sub>TDB</sub>)", "180.1 min"],
        ["XO-3b", "NASA Exoplanet Archive", "TEPCat (2025ApJ...983L..42R)", "177.6 min"],
        ["TrES-3b", "NASA Exoplanet Archive", "Exoplanet Watch", "77.4 min (ETD)"],
        ["WASP-43b", "ETD", "Exoplanet Watch", "69.5 min"],
        ["TrES-5b", "NASA Exoplanet Archive", "Exoplanet Watch", "111.3 min"],
        ["WASP-45b", "NASA Exoplanet Archive", "ETD / " + "Kokori et al. 2021 " + st("open", "to check") + " (HJD)", "107.4 min"],
    ])
    S = [("lab", "Plan", section("lab", "Interactive", "When can each target be observed?",
            callout("gotcha", "Low precision: confirm before applying for time",
                    "Sun and target positions use short almanac formulae, with no refraction, precession or nutation, and the "
                    "ephemerides are propagated without their uncertainties. Times are good to a few minutes, which is fine for "
                    "choosing nights but not for the observing log. Confirm every window in "
                    "<a href=\"https://www.exoclock.space/\">ExoClock</a> and the "
                    "<a href=\"https://astro.swarthmore.edu/transits/\">TESS Transit Finder</a>.")
            + prose("<p>The default site is Calar Alto (latitude 37.2236° N, longitude 2.5461° W) " + ASSUMED + " and the default "
                    "dates are March 2027 " + ASSUMED + ". A transit counts as <b>usable</b> if the target is above the minimum "
                    "altitude and the Sun is below the twilight limit from ingress to egress; <b>full</b> if the baselines either "
                    "side also pass.</p>") + lab)),
         ("check", "Against the draft", section("check", "Cross-check", "How it compares with the draft's March 2027 table", prose(
            "<p>With the default limits (30°, Sun below −12°, 30 min baselines) the planner reproduces the draft's visibility "
            "notes: WASP-12b full on 9 March and partial on 8, 11 and 20 March; nothing between 12 and 19 March; XO-3b on 9 and 25 "
            "March; TrES-3b full on 15 March near 03:40 UT; WASP-43b on 5, 14, 18, 23 and 27 March at low altitude; no usable "
            "transit of TrES-5b or WASP-45b. It also lists partial transits on 7 and 23 March, which start in twilight or end "
            "low in the sky and add little.</p>"
            "<p>One difference: <b>WASP-12b on 21 March</b> comes out as a borderline partial here, because the target is at "
            "about 29° at egress, just under the 30° limit. Lowering the limit to 28° makes it usable. Check this night in "
            "ExoClock before relying on it.</p>"))),
         ("src", "Sources", section("src", "Inputs", "Where the ephemerides come from", src + prose(
            "<p class=\"small muted\">Ephemerides are on BJD<sub>TDB</sub> except where marked; the HJD value for WASP-45b is used "
            "as is, which shifts predicted times by under a minute. For the real observing plan, take ephemerides from "
            "ExoClock, which are kept up to date " + c("kokori2023") + ".</p>"))),
         ]
    reg("dr-planner.html", "Transit-window planner", "Dissertation · project · interactive", "Transit-window <em>planner</em>",
        "Which transits of WASP-12b and the backup targets are observable from the site, night by night. Low precision: confirm in ExoClock.",
        S, 4)


def precision():
    lab = """<div class="lab" id="precision">
<div class="panel wide"><canvas id="pr-plot" aria-label="Mid-transit time uncertainty against cadence"></canvas></div>
<div class="panel"><h4>Inputs</h4><div class="presets" id="pr-presets"></div><div class="ctrls one" id="pr-ctrls"></div></div>
<div class="panel"><h4>Result</h4><p class="lab-verdict" id="pr-verdict"></p><div class="readouts two" id="pr-read"></div></div>
</div><script src="assets/labkit.js" defer></script><script src="assets/precision.js" defer></script>"""
    S = [("calc", "Calculator", section("calc", "Interactive", "How well can one transit be timed?", prose(
            "<p>Depth and duration in the WASP-12b preset are the draft's values (\\(\\delta\\approx1.4\\%\\), "
            "\\(T_{14}\\approx3.0\\) h). The scatter per point, the cadence, the ingress duration and \\(\\beta\\) are "
            "illustrative " + ASSUMED + ": replace them with the numbers from the first night of data.</p>") + lab)),
         ("how", "How it works", section("how", "Behind the calculator", "Carter et al. (2008)", prose(
            "<p>For a trapezoidal transit of depth \\(\\delta\\), ingress duration \\(\\tau\\) and white noise \\(\\sigma\\) per "
            "point at cadence \\(\\Delta t\\), the uncertainty on the mid-time is " + c("carter2008") + "</p>"
            "\\[\\sigma_{T_c}\\approx\\frac{\\sigma}{\\delta}\\sqrt{\\frac{\\tau\\,\\Delta t}{2}}.\\]"
            "<p>Only the ingress and egress carry timing information, so \\(\\sigma_{T_c}\\) depends on \\(\\tau\\), not on the "
            "total duration. Scatter in magnitudes converts to flux as \\(\\sigma_F\\approx0.921\\,\\sigma_{\\rm mag}\\). "
            "Correlated noise is folded in with the time-averaging factor \\(\\beta\\) (see the "
            "<a href=\"dr-timing.html#fit\">timing analysis</a> page): \\(\\sigma_{T_c}\\to\\beta\\,\\sigma_{T_c}\\). "
            "Combining \\(N\\) independent transits divides by \\(\\sqrt N\\).</p>"
            "<p>The draft's 1-minute target is shown as a dashed line on the plot. Example: 2 mmag per 60 s point with "
            "\\(\\tau=22\\) min gives about 0.4 min from white noise alone, and about 1 min once \\(\\beta\\approx2\\)–3.</p>") +
            callout("gotcha", "What this leaves out",
                    "Limb darkening (which rounds the ingress), uncertainty in the transit shape, gaps from clouds or "
                    "meridian flips, and timing-system errors. Treat the result as a lower limit on the real error."))),
         ]
    reg("dr-precision.html", "Timing precision", "Dissertation · project · interactive", "Timing <em>precision</em>",
        "The expected mid-transit time uncertainty from photometric scatter, cadence and red noise, following Carter et al. (2008).",
        S, 5)


def animations():
    a = """<div class="lab" id="anim-transit">
<div class="panel wide"><canvas id="an-transit" aria-label="Animation of a transit light curve forming, then the mid-time fit"></canvas></div>
<div class="panel wide"><div class="readouts two" id="an-transit-read"></div><div class="presets" style="margin-top:10px"><button type="button" id="an-transit-replay">Replay with new noise</button></div></div>
</div>"""
    b = """<div class="lab" id="anim-diverge">
<div class="panel wide"><canvas id="an-diverge" aria-label="Animation of decay and precession O minus C curves diverging over time"></canvas></div>
<div class="panel"><div class="ctrls one" id="an-diverge-ctl"></div><div class="presets" style="margin-top:10px"><button type="button" id="an-diverge-replay">Replay</button></div></div>
<div class="panel"><div class="readouts two" id="an-diverge-read"></div></div>
</div>""" + KIT + '<script src="assets/anims.js" defer></script>'
    S = [("transit", "Transit forming", section("transit", "Animation 1", "From photons to a mid-time", prose(
            "<p>" + SIMULATED + " A WASP-12b-like transit observed at 60 s cadence with about 2 mmag scatter " + ASSUMED + ". "
            "Planet-to-star radius ratio \\(k\\approx0.118\\) (from the 1.4% depth), \\(a/R_\\star=3.097\\) " + c("patra2017")
            + "; the impact parameter (0.2) and the quadratic limb darkening are illustrative. Once the transit is complete, "
            "the shape is held fixed and slid in time; the best mid-time minimises \\(\\chi^2\\), and its uncertainty is where "
            "\\(\\chi^2\\) has risen by 1.</p>") + a)),
         ("diverge", "Decay vs precession", section("diverge", "Animation 2", "Why a longer baseline separates the models", prose(
            "<p>The orange curve is pure orbital decay. The purple curve is an apsidal-precession model with a chosen period, "
            "its amplitude, phase and linear terms fitted to the decay curve over the shaded early window. Inside that "
            "window the two can be made to agree to a fraction of a minute; outside it the precession curve follows its "
            "cosine while decay keeps curving down, so a new point years later tells them apart. This is the "
            "argument used by " + cn("yee2020") + ", who found decay preferred by \\(\\Delta\\mathrm{BIC}=22.3\\).</p>"
            "<p>Move the end of the fit window to see how the 2027 separation depends on how much data the precession model "
            "had to work with, and change the precession period: longer periods match the parabola better inside the window "
            "but need a larger amplitude (a more eccentric orbit) and separate more slowly. Noise-free curves; real data "
            "would add scatter of about a minute per point. The period range is illustrative " + ASSUMED + ".</p>") + b)),
         ]
    reg("dr-animations.html", "Animations", "Dissertation · project · interactive", "Timing <em>animations</em>",
        "A transit light curve forming and being timed, and the decay and precession predictions pulling apart over the years.",
        S, 6)


# ------------------------------------------------------------------ stage 4: Python skeletons
SK = {}
SK["reduce"] = '''"""Stage 1: calibration masters and reduced science frames (ccdproc)."""
from pathlib import Path
import astropy.units as u
import ccdproc
from ccdproc import ImageFileCollection

RAW = Path("raw/2027-03-09")        # one folder per night (assumed layout)
OUT = Path("reduced/2027-03-09")
OUT.mkdir(parents=True, exist_ok=True)

ifc = ImageFileCollection(RAW, keywords=["imagetyp", "exptime", "filter", "date-obs"])

def master_bias(ifc):
    biases = list(ifc.ccds(imagetyp="BIAS", ccd_kwargs={"unit": "adu"}))
    # TODO: sigma-clip outliers when combining (look at sigma_clip=True and its limits)
    return ccdproc.combine(biases, method="median")

def master_dark(ifc, bias):
    # TODO: subtract the bias from each dark, then combine; keep EXPTIME so darks can be scaled
    ...

def master_flat(ifc, bias, dark, band):
    # TODO: bias- and dark-correct each flat, normalise each by its median, then median-combine
    ...

def reduce_frame(ccd, bias, dark, flat):
    ccd = ccdproc.subtract_bias(ccd, bias)
    ccd = ccdproc.subtract_dark(ccd, dark, exposure_time="exptime", exposure_unit=u.s, scale=True)
    return ccdproc.flat_correct(ccd, flat)

# TODO: loop over the science frames, reduce each and write it to OUT with the original header
'''
SK["phot"] = '''"""Stage 2: centroids and aperture photometry (photutils)."""
import numpy as np
from astropy.io import fits
from photutils.centroids import centroid_sources, centroid_com
from photutils.aperture import CircularAperture, CircularAnnulus, ApertureStats, aperture_photometry

def measure(path, xy_guess, r_ap, r_in, r_out, gain):
    """Return a background-subtracted flux and its error for every star in xy_guess."""
    data, hdr = fits.getdata(path, header=True)
    x, y = centroid_sources(data, xy_guess[:, 0], xy_guess[:, 1], box_size=15, centroid_func=centroid_com)
    pos = np.column_stack([x, y])
    ap = CircularAperture(pos, r=r_ap)
    ann = CircularAnnulus(pos, r_in=r_in, r_out=r_out)
    bkg = ApertureStats(data, ann).median          # sky per pixel, robust to stars in the annulus
    raw = aperture_photometry(data, ap)["aperture_sum"]
    flux = raw - bkg * ap.area
    # TODO: the error: Poisson noise of the star and the sky (in electrons, via the gain) plus read noise
    err = ...
    return pos, flux, err, hdr

# TODO: try several aperture radii (e.g. 1.5-3 x FWHM) and keep the one with the smallest out-of-transit scatter
'''
SK["ensemble"] = '''"""Stage 3: ensemble differential photometry."""
import numpy as np

def differential(F_target, F_comps, E_target, E_comps, weights=None):
    """F_target: (n_frames,), F_comps: (n_frames, n_comps). Returns relative flux and error."""
    if weights is None:
        weights = np.ones(F_comps.shape[1])
    ref = (F_comps * weights).sum(axis=1)
    rel = F_target / ref
    # TODO: propagate E_target and E_comps into the error on rel
    err = ...
    return rel / np.median(rel), err / np.median(rel)

def choose_comparisons(F_comps, max_rms):
    # TODO: drop comparisons that are variable or much fainter/brighter than the target,
    #       e.g. by the scatter of each comp divided by the sum of the others
    ...
'''
SK["time"] = '''"""Stage 4: frame mid-times on BJD_TDB (astropy.time)."""
import astropy.units as u
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation

SITE = EarthLocation.from_geodetic(lon=-2.5461 * u.deg, lat=37.2236 * u.deg, height=0 * u.m)   # TODO: real site and height (assumed)
TARGET = SkyCoord("06h30m32.79s", "+29d40m20.4s", frame="icrs")                                # WASP-12

def bjd_tdb(date_obs, exptime_s):
    """DATE-OBS is usually the start of the exposure, in UTC: check the header convention!"""
    t = Time(date_obs, format="isot", scale="utc", location=SITE)
    t_mid = t + 0.5 * exptime_s * u.s
    ltt = t_mid.light_travel_time(TARGET, kind="barycentric")
    return (t_mid.tdb + ltt).jd

# TODO: check the result against an online converter for one frame (Eastman et al. 2010 describe one)
'''
SK["fit"] = '''"""Stage 5: transit model x airmass baseline, MCMC, and red noise (batman + emcee)."""
import numpy as np
import batman
import emcee

def transit(theta, t, fixed):
    tc, rp, a, inc, c0, c1 = theta
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a, p.inc = tc, fixed["P"], rp, a, inc
    p.ecc, p.w, p.limb_dark, p.u = 0.0, 90.0, "quadratic", fixed["u"]
    model = batman.TransitModel(p, t).light_curve(p)
    baseline = c0 + c1 * fixed["airmass"]          # TODO: try other detrending terms and compare with BIC
    return model * baseline

def log_prob(theta, t, f, e, fixed):
    # TODO: priors (uniform bounds on each parameter; Gaussian on a and inc from the literature if fitting one night)
    lp = 0.0
    if not np.isfinite(lp):
        return -np.inf
    return lp - 0.5 * np.sum(((f - transit(theta, t, fixed)) / e) ** 2)

def run(t, f, e, fixed, p_init, nwalkers=32, nsteps=5000):
    ndim = len(p_init)
    p0 = p_init + 1e-5 * np.random.randn(nwalkers, ndim)
    sampler = emcee.EnsembleSampler(nwalkers, ndim, log_prob, args=(t, f, e, fixed))
    sampler.run_mcmc(p0, nsteps, progress=True)
    # TODO: check the autocorrelation time before choosing burn-in and thinning
    return sampler.get_chain(discard=1000, thin=10, flat=True)

def beta_factor(resid, dt_min, bins=range(5, 21)):
    """Time-averaging red-noise factor: compare binned scatter with the white-noise expectation."""
    s1 = np.std(resid)
    betas = []
    for M in bins:                                    # bin sizes in points
        # TODO: bin resid into groups of M, take the std, and compare with s1/sqrt(M)*sqrt(Nbins/(Nbins-1))
        ...
    return np.median(betas)

# then: inflate the errors by beta and rerun, so sigma(T_c) includes correlated noise
'''
SK["table"] = '''"""Stage 6: one timing table for new and archival mid-times (pandas)."""
import pandas as pd
import astropy.units as u
from astropy.time import Time

COLS = ["epoch", "tc_bjd_tdb", "err_min", "source", "reference", "kind"]   # kind: "new" or "archive"

def hjd_utc_to_bjd_tdb(hjd, target, site):
    """Archive times are sometimes HJD_UTC: undo the heliocentric correction, then apply the barycentric one."""
    t = Time(hjd, format="jd", scale="utc", location=site)
    t_geo = t - t.light_travel_time(target, kind="heliocentric")      # TODO: iterate once more for accuracy
    return (t_geo.tdb + t_geo.light_travel_time(target, kind="barycentric")).jd

def epoch(tc, T0, P):
    return round((tc - T0) / P)

# TODO: read ExoClock / ETD / literature tables, convert all to BJD_TDB, drop duplicates of the same transit,
#       flag points with err_min > some cut, and save timing.csv. Record the time system of each source.
'''
SK["models"] = '''"""Stage 7: linear, quadratic (decay) and apsidal-precession ephemerides, compared with BIC."""
import numpy as np
from scipy.optimize import least_squares

def linear(E, t0, P):
    return t0 + P * E

def decay(E, t0, P, dPdE):
    return t0 + P * E + 0.5 * dPdE * E**2

def apsidal(E, t0, Ps, e, w0, dwdE):
    Pa = Ps / (1 - dwdE / (2 * np.pi))
    return t0 + Ps * E - (e * Pa / np.pi) * np.cos(w0 + dwdE * E)

def fit(model, E, t, sig, p0):
    res = least_squares(lambda p: (t - model(E, *p)) / sig, p0)
    chi2 = np.sum(res.fun**2)
    return res.x, chi2

def bic(chi2, k, n):
    return chi2 + k * np.log(n)

# TODO: fit all three, print chi2, BIC and delta-BIC; for apsidal try several starting dwdE (it has local minima)
# TODO: uncertainties from the Jacobian (res.jac) or an MCMC run, not from least_squares alone
'''
SK["q"] = '''"""Stage 8: dP/dt and the modified tidal quality factor Q'_*."""
import numpy as np

def dPdt(dPdE, P_days):
    return dPdE / P_days                               # dimensionless (days per day)

def q_star(dpdt, mp_over_ms, a_over_rs):
    """Patra et al. (2017), eq. 14."""
    return -(27 * np.pi / 2) * mp_over_ms * a_over_rs**-5 / dpdt

ms_per_yr = lambda dpdt: dpdt * 365.25 * 86400 * 1e3
# TODO: propagate the uncertainty on dPdE (and on Mp/M*, a/R*) into Q'_*, e.g. by sampling
'''
SK["spin"] = '''"""Stage 9: the spin-up cross-check, rotation period from a light curve (Lomb-Scargle)."""
import numpy as np
from astropy.timeseries import LombScargle

def rotation_period(t, f, pmin=0.5, pmax=30):
    freq = np.linspace(1 / pmax, 1 / pmin, 20000)
    power = LombScargle(t, f).power(freq)
    best = 1 / freq[np.argmax(power)]
    # TODO: mask transits first; check harmonics (P/2, 2P) and the false-alarm probability
    return best, freq, power

# TODO: compare the measured or literature P_rot with the gyrochronology expectation for the star's age and Teff,
#       as in the population studies cited on the timing page
'''


def python_page():
    blocks = [
        ("reduce", "1 · Calibration", "Bias, dark and flat masters", "reduce.py", "ccdproc, astropy"),
        ("phot", "2 · Photometry", "Centroids and apertures", "photometry.py", "photutils"),
        ("ensemble", "3 · Ensemble", "Differential light curve", "ensemble.py", "numpy"),
        ("time", "4 · Time", "UTC to BJD<sub>TDB</sub>", "times.py", "astropy.time"),
        ("fit", "5 · Transit fit", "Model, MCMC and red noise", "transit_fit.py", "batman, emcee"),
        ("table", "6 · Timing table", "New and archival mid-times", "timing_table.py", "pandas, astropy"),
        ("models", "7 · Ephemerides", "Linear, decay, precession, BIC", "ephemeris.py", "scipy"),
        ("q", "8 · Tides", "dP/dt and Q′★", "tides.py", "numpy"),
        ("spin", "9 · Spin-up", "Rotation period", "rotation.py", "astropy.timeseries"),
    ]
    S = [("about", "About", section("about", "Python", "Skeletons for each stage", prose(
            "<p>One file per pipeline stage, matching the <a href=\"dr-pipeline.html\">flowcharts</a>. These are skeletons, "
            "not solutions: the library calls and structure are there, and each <code>TODO</code> marks a part to write and "
            "test yourself. The site coordinates are the assumed Calar Alto values " + ASSUMED + ".</p>")
            + code("pip install astropy ccdproc photutils batman-package emcee pandas scipy", "bash", "install")))]
    for key, eb, title, fname, libs in blocks:
        S.append((key, eb.split(" · ")[1], section(key, eb, title,
                  prose(f"<p class=\"small muted\">Uses {libs}.</p>") + code(SK[key], "python", fname))))
    reg("dr-python.html", "Python skeletons", "Dissertation · project", "Python <em>skeletons</em>",
        "Starting code for every stage, from calibration frames to \\(Q'_\\star\\): structure and library calls, with the analysis left for you.",
        S, 7)
