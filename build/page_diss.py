"""Dissertation: a literature reference for tidally locked exoplanets studied with photometry."""
from common import *
import course_diss as D

G = "dissertation"
PAGES_ = [("diss-overview.html", "Background overview"), ("diss-theory.html", "Theory & equations"),
          ("diss-models.html", "Models & methods"), ("diss-findings.html", "Key findings"),
          ("diss-planets.html", "Results by planet"), ("diss-data.html", "Data: TESS & Kepler"),
          ("diss-reading.html", "Reading list"), ("diss-explorer.html", "Phase-curve explorer"),
          ("diss-atlas.html", "Planet atlas"), ("diss-detect.html", "Can I detect it?"), ("diss-fit.html", "Fit it yourself")]

# ---------------------------------------------------------------- references
ADS = "https://ui.adsabs.harvard.edu/abs/"
AX = "https://arxiv.org/abs/"
REFS = {
    # reviews
    "shporer2017": ("Shporer 2017", "The astrophysics of visible-light orbital phase curves in the space age", "PASP 129, 072001", "https://doi.org/10.1088/1538-3873/aa7112", "Review"),
    "parmentier2018": ("Parmentier & Crossfield 2018", "Exoplanet phase curves: observations and theory", "Handbook of Exoplanets", AX + "1711.07696", "Review"),
    "winn2010": ("Winn 2010", "Transits and occultations", "in Exoplanets, ed. Seager (Univ. Arizona Press)", AX + "1001.2010", "Review"),
    # theory
    "showman2002": ("Showman & Guillot 2002", "Atmospheric circulation and tides of \"51 Pegasus b-like\" planets", "A&A 385, 166", ADS + "2002A%26A...385..166S", "Theory"),
    "showman2011": ("Showman & Polvani 2011", "Equatorial superrotation on tidally locked exoplanets", "ApJ 738, 71", AX + "1103.3101", "Theory"),
    "cowan2011a": ("Cowan & Agol 2011a", "A model for thermal phase variations of circular and eccentric exoplanets", "ApJ 726, 82", ADS + "2011ApJ...726...82C", "Theory"),
    "cowan2011b": ("Cowan & Agol 2011b", "The statistics of albedo and heat recirculation on hot exoplanets", "ApJ 729, 54", ADS + "2011ApJ...729...54C", "Theory"),
    "komacek2016": ("Komacek & Showman 2016", "Atmospheric circulation of hot Jupiters: dayside–nightside temperature differences", "ApJ 821, 16", AX + "1601.00069", "Theory"),
    "komacek2017": ("Komacek, Showman & Tan 2017", "Dayside–nightside temperature differences. II. Comparison with observations", "ApJ (2017)", AX + "1610.03893", "Theory"),
    "parmentier2016": ("Parmentier et al. 2016", "Transitions in the cloud composition of hot Jupiters", "ApJ 828, 22", AX + "1602.03088", "Theory"),
    "mandel2002": ("Mandel & Agol 2002", "Analytic light curves for planetary transit searches", "ApJL 580, L171", ADS + "2002ApJ...580L.171M", "Methods"),
    # methods & tools
    "faigler2011": ("Faigler & Mazeh 2011", "Photometric detection of non-transiting short-period low-mass companions (BEER)", "MNRAS 415, 3921", AX + "1106.2713", "Methods"),
    "kunimoto2022": ("Kunimoto et al. 2022", "Predicting the exoplanet yield of the TESS prime and extended missions through years 1-7", "AJ (2022)", AX + "2202.03656", "Methods"),
    "kreidberg2015": ("Kreidberg 2015", "batman: BAsic Transit Model cAlculatioN in Python", "PASP 127, 1161", ADS + "2015PASP..127.1161K", "Methods"),
    "foreman2013": ("Foreman-Mackey et al. 2013", "emcee: the MCMC hammer", "PASP 125, 306", AX + "1202.3665", "Methods"),
    "kovacs2002": ("Kovács, Zucker & Mazeh 2002", "A box-fitting algorithm in the search for periodic transits", "A&A 391, 369", ADS + "2002A%26A...391..369K", "Methods"),
    # population studies
    "schwartz2015": ("Schwartz & Cowan 2015", "Balancing the energy budget of short-period giant planets", "MNRAS 449, 4192", AX + "1502.06970", "Population"),
    "schwartz2017": ("Schwartz et al. 2017", "Phase offsets and the energy budgets of hot Jupiters", "AJ (2017)", AX + "1707.05790", "Population"),
    "esteves2015": ("Esteves, de Mooij & Jayawardhana 2015", "Changing phases of alien worlds: Kepler phase curves", "ApJ 804, 150", AX + "1407.2245", "Population"),
    "zhang2018": ("Zhang et al. 2018", "Phase curves of WASP-33b and HD 149026b and a correlation between offset and irradiation", "AJ 155, 83", ADS + "2018AJ....155...83Z", "Population"),
    "keating2019": ("Keating, Cowan & Dang 2019", "Uniformly hot nightside temperatures on short-period gas giants", "Nature Astronomy 3, 1092", ADS + "2019NatAs...3.1092K", "Population"),
    "wong2020y1": ("Wong et al. 2020a", "Systematic phase curve study of known transiting systems from year one of TESS", "AJ 160, 155", AX + "2003.06407", "Population"),
    "wong2021y2": ("Wong et al. 2021", "Visible-light phase curves from the second year of the TESS primary mission", "AJ 162, 127", ADS + "2021AJ....162..127W", "Population"),
    # individual planets
    "knutson2007": ("Knutson et al. 2007", "A map of the day–night contrast of the extrasolar planet HD 189733b", "Nature 447, 183", ADS + "2007Natur.447..183K", "Planet"),
    "demory2013": ("Demory et al. 2013", "Inference of inhomogeneous clouds in an exoplanet atmosphere (Kepler-7b)", "ApJL 776, L25", AX + "1309.7894", "Planet"),
    "demory2016": ("Demory et al. 2016", "A map of the large day–night temperature gradient of a super-Earth (55 Cnc e)", "Nature 532, 207", AX + "1604.05725", "Planet"),
    "armstrong2016": ("Armstrong et al. 2016", "Variability in the atmosphere of the hot giant planet HAT-P-7b", "Nature Astronomy 1, 0004", AX + "1612.04225", "Planet"),
    "lally2022": ("Lally & Vanderburg 2022", "Reassessing the evidence for time variability in the atmosphere of HAT-P-7b", "AJ 163 (2022)", AX + "2202.08279", "Planet"),
    "shporer2019": ("Shporer et al. 2019", "TESS full orbital phase curve of the WASP-18b system", "AJ 157, 178", ADS + "2019AJ....157..178S", "Planet"),
    "wong2020w19": ("Wong et al. 2020b", "TESS phase curve of the hot Jupiter WASP-19b", "AJ 159, 104", ADS + "2020AJ....159..104W", "Planet"),
    "wong2020k9": ("Wong et al. 2020c", "Exploring the atmospheric dynamics of the extreme ultrahot Jupiter KELT-9b using TESS", "AJ 160, 88", AX + "1910.01607", "Planet"),
    "daylan2021": ("Daylan et al. 2021", "TESS observations of the WASP-121b phase curve", "AJ 161, 131", ADS + "2021AJ....161..131D", "Planet"),
    "bourrier2020": ("Bourrier et al. 2020", "Optical phase curve of the ultra-hot Jupiter WASP-121b", "A&A (2020)", AX + "1909.03010", "Planet"),
    "vonessen2020": ("von Essen et al. 2020", "TESS unveils the phase curve of WASP-33b", "A&A 639, A34", AX + "2004.10767", "Planet"),
    "owens2021": ("Owens et al. 2021", "Phase curve and variability analysis of WASP-12b using TESS photometry", "MNRAS Letters (2021)", AX + "2102.00052", "Planet"),
    "wong2022": ("Wong et al. 2022", "TESS revisits WASP-12: updated orbital decay rate and atmospheric variability", "AJ 163, 175", ADS + "2022AJ....163..175W", "Planet"),
    "kreidberg2019": ("Kreidberg et al. 2019", "Absence of a thick atmosphere on the terrestrial exoplanet LHS 3844b", "Nature 573, 87", AX + "1908.06834", "Planet"),
    "lhs3844locked": ("arXiv:2310.01725 (2023)", "Super-Earth LHS 3844b is tidally locked", "preprint", AX + "2310.01725", "Planet"),
    "greene2023": ("Greene et al. 2023", "Thermal emission from the Earth-sized exoplanet TRAPPIST-1 b using JWST", "Nature 618, 39", AX + "2303.14849", "Planet"),
}


def c(*keys):
    """Inline citation: (Author Year; Author Year) with links."""
    return "(" + "; ".join(f'<a href="{REFS[k][3]}" target="_blank" rel="noopener">{REFS[k][0]}</a>' for k in keys) + ")"


def cn(key):
    """Narrative citation: Author Year as a link."""
    return f'<a href="{REFS[key][3]}" target="_blank" rel="noopener">{REFS[key][0]}</a>'


def reflist(keys):
    items = "".join(f'<li><a href="{REFS[k][3]}" target="_blank" rel="noopener">{REFS[k][0]}</a>: {REFS[k][1]}. <span class="muted">{REFS[k][2]}</span></li>'
                    for k in keys)
    return f'<ol class="refs">{items}</ol>'


def nav(i):
    prev = PAGES_[i - 1] if i > 0 else None
    nxt = PAGES_[i + 1] if i + 1 < len(PAGES_) else None
    h = '<div class="pager">'
    if prev:
        h += f'<a href="{prev[0]}"><span class="k">← Previous</span>{prev[1]}</a>'
    if nxt:
        h += f'<a class="next" href="{nxt[0]}"><span class="k">Next →</span>{nxt[1]}</a>'
    return h + "</div>"


def refs_section(keys):
    return ("refs", "References", section("refs", "Sources", "References on this page", reflist(keys)))


def img(name, cap):
    return fig(f"assets/diss/{name}", cap, cap)


# ---------------------------------------------------------------- overview
def overview():
    S = []
    S.append(("what", "What & why", section("what", "Topic", "Tidally locked planets and photometry", prose(
        "Planets on very short orbits are expected to be <b>tidally locked</b>: tides synchronise their rotation with "
        "their orbit, so one hemisphere permanently faces the star. These planets are natural laboratories for "
        "atmospheric heat transport, because the energy arrives on one side only.",
        "<b>Photometry</b> measures the total brightness of the star–planet system over time. Without spectra or radial "
        "velocities, a light curve still contains the planet's size, orbit, dayside brightness, day–night contrast, the "
        "position of the hottest region, and, for massive planets, tidal and Doppler signals from the star.")
        + img("lightcurve_components.png", "One orbit of a hot Jupiter in photometry, built from its physical components (illustrative values).")
        + callout("mine", "This is background, not the project",
                  "The project itself is ground-based <b>transit timing</b> of WASP-12b to test for tidal <b>orbital decay</b>, "
                  "cross-checked against stellar spin-up: see the <a href=\"dr-overview.html\">project overview</a>. "
                  "The pages in this group cover the wider topic of tidally locked planets and their phase curves.")
        + callout("tip", "How this section is organised", "Theory and equations first, then the models and analysis methods "
                  "used in the literature, the main findings, a table of published results by planet, the TESS and Kepler "
                  "data products, and a full reading list with links."))))

    S.append(("observables", "Observables", section("observables", "Measurements", "What each part of the light curve measures",
        table(["Feature", "Measured quantity", "Physical meaning"], [
            ["Transit depth", "\\(\\delta \\approx (R_p/R_\\star)^2\\)", "Planet radius relative to the star"],
            ["Transit shape and duration", "\\(T_{14}\\), ingress time, impact parameter \\(b\\)", "\\(a/R_\\star\\), inclination, stellar density"],
            ["Secondary eclipse depth", "\\(F_{\\rm day}/F_\\star\\)", "Dayside brightness: thermal emission plus reflected light"],
            ["Phase-curve amplitude", "Day minus night flux", "Day–night contrast, hence heat redistribution"],
            ["Phase-curve offset", "Shift of the maximum from phase 0.5", "Hotspot displaced by winds (east) or bright clouds (west)"],
            ["Nightside flux", "Phase-curve minimum", "Nightside temperature"],
            ["Ellipsoidal variation", "Signal at twice the orbital frequency", "Tidal distortion of the star: planet mass"],
            ["Doppler beaming", "Signal at the orbital frequency, peak at phase 0.25", "Star's orbital velocity: planet mass"],
        ]))))

    S.append(("glossary", "Glossary", section("glossary", "Terms", "Glossary",
        table(["Term", "Meaning"], [
            ["Orbital phase \\(\\phi\\)", "Fraction of an orbit since mid-transit: 0 = transit, 0.5 = secondary eclipse"],
            ["Secondary eclipse (occultation)", "The planet passes behind the star and its light disappears"],
            ["Substellar point", "Point on the planet directly below the star; fixed for a tidally locked planet"],
            ["Hotspot offset", "Longitude of the brightest region relative to the substellar point; eastward = peak before eclipse"],
            ["Heat redistribution \\(\\varepsilon\\)", "0 = no heat reaches the nightside, 1 = uniform temperature"],
            ["Bond albedo \\(A_B\\)", "Fraction of all incident starlight reflected (all wavelengths, all directions)"],
            ["Geometric albedo \\(A_g\\)", "Reflectivity at full phase relative to a flat Lambertian disc, in a given band"],
            ["Brightness temperature", "Blackbody temperature that reproduces the observed flux in a band"],
            ["Hot / ultra-hot Jupiter", "Gas giant with \\(P \\lesssim 10\\) d; ultra-hot usually means dayside \\(\\gtrsim 2200\\) K"],
            ["SAP / PDCSAP flux", "TESS/Kepler simple aperture flux / flux corrected for systematics and crowding"],
        ]))))

    register("diss-overview.html", G, "Background overview · Physics Notebook", "Background · overview",
             "Tidally locked planets, from <em>light alone</em>",
             "What photometry can measure for tidally locked exoplanets, the observables in a light curve, and the key terms.",
             S, nav="Background overview", after=nav(0))


# ---------------------------------------------------------------- theory
def theory():
    S = []
    S.append(("locking", "Tidal locking", section("locking", "Rotation", "Tidal locking", prose(
        "Tides raised on the planet are dragged slightly out of line with the star when the spin and orbit differ; the "
        "resulting torque drives the spin towards synchronous rotation. A standard order-of-magnitude estimate is")
        + '<div class="math">\\[t_{\\rm lock} \\approx \\frac{\\omega\\, a^6\\, I\\, Q}{3\\, G\\, M_\\star^2\\, k_2\\, R_p^5}\\]</div>'
        + prose("with \\(\\omega\\) the initial spin rate, \\(I\\) the moment of inertia, \\(Q\\) the tidal dissipation factor "
                "and \\(k_2\\) the Love number. The \\(a^6\\) dependence dominates: halving the orbit shortens the timescale "
                "64-fold, so planets at a few hundredths of an AU are expected to be locked.")
        + callout("gotcha", "Uncertain inputs", "\\(Q\\) and \\(k_2\\) are poorly known (orders of magnitude for giant "
                  "planets), so the formula gives a scale rather than a precise time."))))

    S.append(("energy", "Energy balance", section("energy", "Temperatures", "Energy balance: dayside and nightside temperatures", prose(
        "With irradiation temperature \\(T_0 = T_\\star\\sqrt{R_\\star/a}\\), Bond albedo \\(A_B\\) and heat redistribution "
        "efficiency \\(\\varepsilon\\), the hemisphere-averaged temperatures are " + c("cowan2011b") + ":")
        + '<div class="math">\\[T_{\\rm day} = T_0\\,(1-A_B)^{1/4}\\left(\\tfrac{2}{3} - \\tfrac{5}{12}\\varepsilon\\right)^{1/4}, \\qquad T_{\\rm night} = T_0\\,(1-A_B)^{1/4}\\left(\\tfrac{\\varepsilon}{4}\\right)^{1/4}\\]</div>'
        + prose("Limits: \\(\\varepsilon = 0\\) gives the hottest possible dayside, \\(T_0(1-A_B)^{1/4}(2/3)^{1/4}\\), and a "
                "0 K nightside; \\(\\varepsilon = 1\\) gives a uniform \\(T_{\\rm eq} = T_0(1-A_B)^{1/4}/\\sqrt 2\\). "
                "Measuring both \\(T_{\\rm day}\\) and \\(T_{\\rm night}\\) constrains \\(A_B\\) and \\(\\varepsilon\\) "
                "jointly " + c("schwartz2015") + ".")
        + code(D.PLANNING, "python", "signal_sizes.py · expected temperatures and eclipse depths")
        + output("planning"))))

    S.append(("radiative", "Timescales", section("radiative", "Circulation", "Radiative vs advective timescales", prose(
        "The day–night temperature difference can be understood as a competition between how fast a gas parcel "
        "radiates away its heat, \\(\\tau_{\\rm rad}\\), and how fast winds carry it around the planet, "
        "\\(\\tau_{\\rm adv}\\) " + c("showman2002", "zhang2018") + ":")
        + '<div class="math">\\[\\tau_{\\rm rad} \\sim \\frac{P}{g}\\frac{c_p}{4\\sigma T^3}, \\qquad \\tau_{\\rm adv} \\sim \\frac{R_p}{U}\\]</div>'
        + table(["Regime", "Consequence"], [
            ["\\(\\tau_{\\rm rad} \\ll \\tau_{\\rm adv}\\)", "Heat is re-radiated where it is absorbed: large day–night contrast, small hotspot offset"],
            ["\\(\\tau_{\\rm rad} \\sim \\tau_{\\rm adv}\\)", "Winds displace the hotspot: large eastward offset"],
            ["\\(\\tau_{\\rm rad} \\gg \\tau_{\\rm adv}\\)", "Efficient redistribution: small contrast"],
        ])
        + prose("Because \\(\\tau_{\\rm rad}\\) falls steeply with temperature, hotter planets are expected to have larger "
                "day–night contrasts; analytic theory attributes this to waves becoming less able to propagate from day "
                "to night as irradiation increases " + c("komacek2016", "komacek2017") + ". Three-dimensional circulation "
                "models of tidally locked planets typically develop a fast eastward equatorial jet (superrotation) that "
                "shifts the hottest region east of the substellar point " + c("showman2002", "showman2011") + "."))))

    S.append(("transits", "Transits", section("transits", "Geometry", "Transits", prose(
        "The transit depth, duration and shape fix the geometry " + c("winn2010") + ":")
        + '<div class="math">\\[\\delta \\approx k^2 = \\left(\\frac{R_p}{R_\\star}\\right)^2, \\qquad b = \\frac{a\\cos i}{R_\\star}, \\qquad T_{14} = \\frac{P}{\\pi}\\arcsin\\!\\left[\\frac{R_\\star}{a}\\frac{\\sqrt{(1+k)^2 - b^2}}{\\sin i}\\right]\\]</div>'
        + prose("Limb darkening is commonly described with the quadratic law, with \\(\\mu = \\cos\\theta\\), where \\(\\theta\\) is the angle from the disc "
                "centre; the full transit shape is computed analytically " + c("mandel2002") + ":")
        + '<div class="math">\\[\\frac{I(\\mu)}{I(1)} = 1 - u_1(1-\\mu) - u_2(1-\\mu)^2\\]</div>'
        + callout("gotcha", "Depth is not exactly k²", "Limb darkening makes a central transit deeper than \\(k^2\\) and a "
                  "grazing one shallower, so fit the shape with a model rather than converting the depth directly."))))

    S.append(("phase", "Phase curves", section("phase", "Planet light", "Reflected light, thermal emission and eclipses", prose(
        "Two components contribute to the planet's light. With phase angle \\(\\alpha\\) and bandpass \\(S(\\lambda)\\):")
        + '<div class="math">\\[\\frac{F_{\\rm refl}}{F_\\star} = A_g\\left(\\frac{R_p}{a}\\right)^2 \\Phi(\\alpha), \\qquad \\frac{F_{\\rm th}}{F_\\star} = k^2\\,\\frac{\\int B_\\lambda(T_p)\\,S(\\lambda)\\,\\lambda\\,d\\lambda}{\\int B_\\lambda(T_\\star)\\,S(\\lambda)\\,\\lambda\\,d\\lambda}\\]</div>'
        + prose("A Lambertian sphere has \\(\\Phi_L(\\alpha) = [\\sin\\alpha + (\\pi - \\alpha)\\cos\\alpha]/\\pi\\), and for it "
                "\\(A_B = \\tfrac32 A_g\\) (phase integral \\(q = 3/2\\)). At secondary eclipse the planet's light disappears, "
                "so the eclipse depth equals the dayside flux:")
        + '<div class="math">\\[D_{\\rm ecl} = A_g\\left(\\frac{R_p}{a}\\right)^2 + \\frac{F_{\\rm th,day}}{F_\\star}\\]</div>'
        + callout("gotcha", "Reflection and emission are degenerate", "A single optical eclipse depth cannot separate "
                  "reflected light from thermal emission. Combining it with infrared eclipses (e.g. Spitzer 3.6 and 4.5 µm) "
                  "constrains the dayside temperature and hence the reflected part " + c("wong2020y1") + ".")
        + code(D.LIGHTCURVE_MODEL, "python", "lightcurve_model.py · one orbit from its components")
        + img("lightcurve_components.png", "Top: full light curve. Bottom: everything except the transit, in ppm. The peak precedes phase 0.5 because the model's hotspot is shifted east."))))

    S.append(("stellar", "Stellar signals", section("stellar", "From the star", "Ellipsoidal variation and Doppler beaming", prose(
        "Massive close-in planets also produce signals from the star itself " + c("faigler2011", "shporer2017") + ":")
        + table(["Effect", "Shape (phase \\(\\phi\\))", "Approximate amplitude"], [
            ["Ellipsoidal variation", "\\(-A_{\\rm ellip}\\cos(4\\pi\\phi)\\): minima at 0 and 0.5", "\\(A_{\\rm ellip} \\approx \\alpha_{\\rm ellip}\\,\\frac{M_p}{M_\\star}\\left(\\frac{R_\\star}{a}\\right)^3\\sin^2 i\\)"],
            ["Doppler beaming", "\\(A_{\\rm beam}\\sin(2\\pi\\phi)\\): peak at 0.25", "\\(A_{\\rm beam} \\approx \\alpha_{\\rm beam}\\,4K_\\star/c\\)"],
        ])
        + prose("\\(\\alpha_{\\rm ellip}\\) and \\(\\alpha_{\\rm beam}\\) are order-unity coefficients set by limb and gravity "
                "darkening and the bandpass. Both were detected in the TESS phase curve of WASP-18b, with amplitudes "
                "matching theory " + c("shporer2019") + ".")
        + callout("gotcha", "Offset vs beaming", "A phase offset and a beaming term both shift the curve sideways; fit them "
                  "together, with a prior on the beaming amplitude from the known planet mass."))))

    S.append(refs_section(["cowan2011b", "schwartz2015", "showman2002", "showman2011", "zhang2018", "komacek2016",
                           "komacek2017", "winn2010", "mandel2002", "wong2020y1", "faigler2011", "shporer2017", "shporer2019"]))
    register("diss-theory.html", G, "Theory & equations · Dissertation · Physics Notebook", "Dissertation · theory",
             "Theory &amp; <em>equations</em>",
             "Tidal locking, energy balance, circulation timescales, transits, reflected and thermal light, and the stellar signals in a phase curve.",
             S, nav="Theory & equations", after=nav(1))


# ---------------------------------------------------------------- models & methods
def models():
    S = []
    S.append(("harmonic", "Harmonic model", section("harmonic", "Phase-curve model", "The standard harmonic phase-curve model", prose(
        "Most TESS and Kepler analyses describe the out-of-transit light curve as a sum of sinusoids in orbital phase, "
        "each tied to one physical effect " + c("shporer2017", "wong2020y1") + ":")
        + '<div class="math">\\[\\frac{F(\\phi)}{F_\\star} = 1 + f_p - A_{\\rm atm}\\cos(2\\pi\\phi + \\delta) - A_{\\rm ellip}\\cos(4\\pi\\phi) + A_{\\rm beam}\\sin(2\\pi\\phi)\\]</div>'
        + table(["Term", "Physical origin", "Typical size for a hot Jupiter"], [
            ["\\(A_{\\rm atm}\\), \\(\\delta\\)", "Planet's longitudinal brightness distribution; \\(\\delta\\) is the offset", "tens to hundreds of ppm in TESS"],
            ["\\(A_{\\rm ellip}\\)", "Tidal distortion of the star", "only for massive, very close planets"],
            ["\\(A_{\\rm beam}\\)", "Doppler beaming of the star", "a few to tens of ppm"],
            ["Eclipse", "Planet hidden: \\(F_p \\to 0\\) during occultation", "eclipse depth \\(D = f_p + A_{\\rm atm}\\) at phase 0.5"],
        ])
        + prose("Higher harmonics are added when the data demand them; for example, a third harmonic was reported for "
                "HAT-P-7b and KOI-13b in Kepler data " + c("esteves2015") + ".")
        + callout("tip", "BEER", "The same three effects (BEaming, Ellipsoidal, Reflection) are the basis of the BEER algorithm, "
                  "which searches light curves for non-transiting companions " + c("faigler2011") + "."))))

    S.append(("energy-models", "Energy-balance models", section("energy-models", "Global properties", "Energy-balance models", prose(
        "Energy-balance models turn measured dayside and nightside temperatures into a Bond albedo and a heat-redistribution "
        "efficiency. " + cn("cowan2011b") + " introduced the \\((A_B, \\varepsilon)\\) parameterisation used above; "
        + cn("schwartz2015") + " applied it to fifty planets with multi-band infrared eclipses, and "
        + cn("schwartz2017") + " showed that ignoring phase offsets biases planets towards higher albedo and less heat transport.")
        + table(["Model", "Inputs", "Outputs", "Used by"], [
            ["Two-hemisphere energy balance", "\\(T_{\\rm day}\\), \\(T_{\\rm night}\\), \\(T_0\\)", "\\(A_B\\), \\(\\varepsilon\\)", cn("cowan2011b") + ", " + cn("vonessen2020")],
            ["Semi-analytic thermal maps", "Radiative timescale, wind speed", "Longitudinal temperature map and phase curve", cn("cowan2011a")],
            ["Energy budget with offsets", "Eclipse depths, amplitudes, offsets", "\\(A_B\\), \\(\\varepsilon\\)", cn("schwartz2017")],
        ]))))

    S.append(("maps", "Brightness maps", section("maps", "Spatial structure", "Brightness and temperature maps", prose(
        "Instead of fitting sinusoids, the planet's surface brightness can be parameterised directly and integrated over the "
        "visible hemisphere at each phase. Common choices are longitudinal slices, Fourier series in longitude "
        + c("cowan2011a") + " and low-order spherical harmonics, as used for the Spitzer phase curve of LHS 3844b "
        + c("kreidberg2019") + ". The map is then compared with the expectation for a bare rock or an atmosphere."))))

    S.append(("clouds", "Cloud & GCM models", section("clouds", "Physical models", "Clouds and global circulation models", prose(
        "General circulation models (GCMs) solve the 3D atmospheric dynamics with radiative heating; they predict the "
        "eastward jet and hotspot offsets " + c("showman2002", "showman2011") + ". Combining GCM temperature structures "
        "with cloud condensation explains why some optical phase curves peak after eclipse: reflective clouds on the cooler "
        "western dayside " + c("parmentier2016") + ". For Kepler-7b, a westward-shifted optical phase curve with no detectable "
        "thermal emission in Spitzer was interpreted as high, reflective clouds west of the substellar point "
        + c("demory2013") + "."))))

    S.append(("transit-models", "Transit & eclipse models", section("transit-models", "Light-curve shapes", "Transit and eclipse models", prose(
        "Transits are modelled with the analytic overlap of two discs plus limb darkening " + c("mandel2002") + ", usually "
        "through <code>batman</code> " + c("kreidberg2015") + ". The secondary eclipse uses the same geometry with a uniform "
        "planet disc. Long cadences (10 or 30 min) need the model to be averaged over each exposure (supersampling).")
        + prose("Python usage is on the <a href=\"lib-batman.html\">batman page</a>."))))

    S.append(("systematics", "Systematics", section("systematics", "Data treatment", "Handling systematics", prose(
        "Phase curves are smooth signals on the orbital timescale, so detrending must not remove them. Approaches in the "
        "literature:")
        + table(["Approach", "Idea", "Notes"], [
            ["Polynomial per segment, fitted jointly", "Low-order polynomial in time for each spacecraft orbit or sector, fitted at the same time as the astrophysical model", "Standard in the TESS systematic studies " + c("wong2020y1")],
            ["Trim ramps", "Remove the ramp-like flux changes at the start of each TESS orbit", "Seen in WASP-18 and WASP-121 data " + c("shporer2019", "bourrier2020")],
            ["Remove stellar pulsations", "Fit and subtract pulsation frequencies before the phase curve", "WASP-33 (29 frequencies, δ Scuti) " + c("vonessen2020") + "; KELT-9 " + c("wong2020k9")],
            ["Pixel-level decorrelation (Spitzer)", "Model intrapixel sensitivity from the pixel values", "New long-observation variant " + c("zhang2018")],
            ["Injection–recovery tests", "Inject a constant phase curve into other stars' light curves", "Showed apparent variability can come from stellar supergranulation " + c("lally2022")],
        ]))))

    S.append(("fitting", "Fitting", section("fitting", "Inference", "Fitting and uncertainties", prose(
        "Parameters are almost always sampled with MCMC so that correlated parameters (e.g. offset and beaming, eclipse "
        "depth and nightside flux) get honest uncertainties. <code>emcee</code> " + c("foreman2013") + " is the most common "
        "sampler; integrated packages such as <code>allesfitter</code> (used for WASP-121b " + c("daylan2021") + ") and "
        "<code>exoplanet</code> wrap transit models, systematics and sampling together. Periods for new candidates come "
        "from box least squares " + c("kovacs2002") + ".")
        + prose("Code: <a href=\"py-fitting.html\">fitting &amp; uncertainties</a>, <a href=\"lib-emcee.html\">emcee</a>, "
                "<a href=\"lib-lightkurve.html\">lightkurve</a>."))))

    S.append(refs_section(["shporer2017", "wong2020y1", "esteves2015", "faigler2011", "cowan2011a", "cowan2011b", "schwartz2015",
                           "schwartz2017", "vonessen2020", "kreidberg2019", "showman2002", "showman2011", "parmentier2016",
                           "demory2013", "mandel2002", "kreidberg2015", "shporer2019", "bourrier2020", "wong2020k9", "zhang2018",
                           "lally2022", "foreman2013", "daylan2021", "kovacs2002"]))
    register("diss-models.html", G, "Models & methods · Dissertation · Physics Notebook", "Dissertation · literature",
             "Models &amp; <em>methods</em> in the literature",
             "The phase-curve models, energy-balance and mapping approaches, circulation and cloud models, and data-analysis methods used in published work.",
             S, nav="Models & methods", after=nav(2))


# ---------------------------------------------------------------- findings
def findings():
    S = []
    items = [
        ("east", "Eastward hotspots", "Hotspots are usually shifted east",
         "Infrared phase curves of hot Jupiters typically peak before secondary eclipse, as expected from an eastward "
         "equatorial jet " + c("showman2002", "showman2011") + ". The first map, of HD 189733b at 8 µm, placed the peak "
         "16 ± 6° east of the substellar point " + c("knutson2007") + ". On the super-Earth 55 Cnc e the hotspot was found "
         "41 ± 12° east " + c("demory2016") + ". Across Spitzer phase curves, the offset decreases with irradiation "
         "temperature up to about 3400 K and rises again above it " + c("zhang2018") + "."),
        ("west", "Westward offsets & clouds", "Optical phase curves can peak after eclipse",
         "In the Kepler band, the hottest planets peak before eclipse while planets cooler than about 1900 K tend to peak "
         "after it. Models explain this as a switch from thermal emission to reflection by clouds on the cooler western "
         "dayside, with cloud composition varying with temperature " + c("parmentier2016") + ". Kepler-7b is the classic "
         "case: geometric albedo 0.35 ± 0.02 and a westward offset " + c("demory2013") + ". The ultra-hot WASP-33b also "
         "shows a westward TESS offset of 28.7 ± 7.1° " + c("vonessen2020") + "."),
        ("contrast", "Day–night contrast", "Hotter planets have larger day–night contrasts",
         "Planets with higher irradiation temperatures show less day–night heat transport " + c("schwartz2015") + ", and "
         "the fractional dayside–nightside temperature difference rises with equilibrium temperature "
         + c("komacek2016", "komacek2017") + ". TESS phase curves of WASP-18b and WASP-121b show no measurable phase shift "
         "and inefficient redistribution " + c("shporer2019", "daylan2021") + "."),
        ("night", "Nightsides", "Nightsides are surprisingly uniform",
         "The nightside effective temperatures of 12 hot Jupiters cluster around 1100 K, with only a slight upward trend "
         "with irradiation, suggesting similar nightside clouds " + c("keating2019") + ". At the extreme, KELT-9b's "
         "relatively warm nightside and low contrast agree with models that include hydrogen dissociation and recombination "
         + c("wong2020k9") + "."),
        ("albedo", "Albedos", "Optical albedos are mostly low",
         "Most Kepler planets have geometric albedos below 0.25, with exceptions such as Kepler-10b, Kepler-91b and KOI-13b "
         + c("esteves2015") + ". The TESS year-2 study reported a trend between dayside temperature and geometric albedo for "
         "1500 K < \\(T_{\\rm day}\\) < 3000 K " + c("wong2021y2") + "."),
        ("rocky", "Rocky planets", "Small tidally locked planets: bare rock so far",
         "LHS 3844b (1.3 R⊕, 11-hour orbit) has a symmetric, large-amplitude 4.5 µm phase curve with a dayside of "
         "1040 ± 40 K and a nightside consistent with 0 K, ruling out atmospheres thicker than 10 bar "
         + c("kreidberg2019") + "; a later reanalysis argues the planet is tidally locked " + c("lhs3844locked") + ". "
         "JWST/MIRI 15 µm eclipses of TRAPPIST-1 b give a dayside brightness consistent with a bare rock "
         + c("greene2023") + "."),
        ("variability", "Variability & caveats", "Variability claims need care",
         "Kepler phase-curve offsets of HAT-P-7b appeared to swing between "
         "−0.086 and +0.143 in phase " + c("armstrong2016") + ", but injection tests showed that stellar supergranulation "
         "can produce similar apparent variability " + c("lally2022") + ". For WASP-12b, four TESS sectors show no eclipse "
         "variability (2σ upper limit 450 ppm orbit-to-orbit) " + c("wong2022") + "."),
    ]
    for sid, nav_, title, body in items:
        S.append((sid, nav_, section(sid, "Finding", title, prose(body))))
    S.append(("studies", "Population studies", section("studies", "Overview", "Population studies at a glance",
        table(["Study", "Sample", "Main result"], [
            [cn("schwartz2015"), "50 planets, multi-band IR eclipses", "\\(T_{\\rm day} \\propto T_0\\); high irradiation → low heat transport"],
            [cn("esteves2015"), "14 Kepler systems", "Low \\(A_g\\) for most; offsets correlate with temperature"],
            [cn("zhang2018"), "All published thermal phase curves", "Offset falls with \\(T_0\\) to ~3400 K, then rises"],
            [cn("keating2019"), "12 hot Jupiters", "Nightsides cluster near 1100 K"],
            [cn("wong2020y1"), "22 systems, TESS year 1", "Uniform fits; amplitudes agree with theory; \\(T_{\\rm day}\\) and \\(A_g\\)"],
            [cn("wong2021y2"), "15 systems, TESS year 2 (7 significant)", "Albedo–temperature trend for 1500–3000 K"],
        ]))))
    S.append(refs_section(["showman2002", "showman2011", "knutson2007", "demory2016", "zhang2018", "parmentier2016", "demory2013",
                           "vonessen2020", "schwartz2015", "komacek2016", "komacek2017", "shporer2019", "daylan2021", "keating2019",
                           "wong2020k9", "esteves2015", "wong2021y2", "kreidberg2019", "lhs3844locked", "greene2023",
                           "armstrong2016", "lally2022", "wong2022", "wong2020y1"]))
    register("diss-findings.html", G, "Key findings · Dissertation · Physics Notebook", "Dissertation · literature",
             "Key <em>findings</em>",
             "What phase curves have revealed so far: hotspot offsets, clouds, day–night contrasts, nightside temperatures, albedos and rocky planets.",
             S, nav="Key findings", after=nav(3))


# ---------------------------------------------------------------- planets
def pcell(name, data, cite):
    name = name.replace("-", "\u2011")
    return f'<b class="pl">{name}</b><span class="muted small" style="display:block">{data}</span><span class="small">{cite}</span>'


def planets():
    S = []
    S.append(("how", "How to read", section("how", "Notes", "How to read these tables", prose(
        "Values are as quoted in each paper's abstract or summary, with its uncertainties. Definitions differ between "
        "papers: an <i>amplitude</i> can be a semi-amplitude or peak-to-peak, and offsets may be given in degrees or in "
        "phase (1 phase unit = 360°). Always check the paper before comparing numbers. \"—\" means not stated in the "
        "summary.")
        + callout("tip", "Using this page", "Sort the comparison you need into the dissertation's own table, citing the "
                  "original paper for each value."))))

    tess = [
        ["WASP-18b", "TESS S2–3", "\\(341^{+17}_{-18}\\)", "—", "< 43 ppm (2σ)", "within 2.9° of substellar (2σ)", "Thermal-dominated dayside; beaming and ellipsoidal detected, amplitudes match theory", c("shporer2019")],
        ["WASP-19b", "TESS S9", "\\(470^{+130}_{-110}\\)", "319 ± 51 (semi-amp.)", "not detected", "—", "Retrieval: isothermal dayside 2240 ± 40 K, \\(A_g = 0.16 \\pm 0.04\\)", c("wong2020w19")],
        ["WASP-121b", "TESS", "—", "—", "—", "no significant shift", "\\(T_{\\rm day} = 3012^{+40}_{-42}\\) K, \\(T_{\\rm night} = 2022^{+254}_{-602}\\) K (TESS band)", c("daylan2021")],
        ["WASP-121b", "TESS", "—", "—", "—", "hotspot at substellar point", "Dayside 2870 K, nightside < 2200 K", c("bourrier2020")],
        ["KELT-9b", "TESS", "\\(650^{+14}_{-15}\\)", "566 ± 16 (peak-to-peak)", "—", "5.2 ± 0.9° east", "\\(T_{\\rm day} = 4600 \\pm 100\\) K; stellar pulsations modelled", c("wong2020k9")],
        ["WASP-33b", "TESS S18", "305.8 ± 35.5", "100.4 ± 13.1", "—", "28.7 ± 7.1° west", "\\(T_{\\rm day} = 3014 \\pm 60\\) K, \\(T_{\\rm night} = 1605 \\pm 45\\) K, \\(A_B = 0.369 \\pm 0.050\\), \\(\\varepsilon = 0.189 \\pm 0.014\\)", c("vonessen2020")],
        ["WASP-12b", "TESS, 4 sectors", "466 ± 35", "524 ± 30 (peak-to-peak)", "< 70 ppm (2σ)", "6.2 ± 2.8° east (marginal)", "No eclipse-depth variability between sectors", c("wong2022")],
        ["WASP-12b", "TESS S20", "\\(609^{+74}_{-73}\\)", "549 ± 62", "—", "0.049 ± 0.015 in phase", "\\(T_{\\rm day} = 3128^{+64}_{-68}\\) K assuming zero albedo", c("owens2021")],
        ["KELT-1b, Kepler-13Ab, HAT-P-7b, KELT-16b, KELT-20b", "TESS year 2", "significant", "significant", "—", "—", "Ellipsoidal signals from KELT-1, Kepler-13A; high \\(A_g\\) confirmed for Kepler-13Ab", c("wong2021y2")],
    ]
    S.append(("tess", "TESS hot Jupiters", section("tess", "TESS · visible light (600–1000 nm)", "Hot and ultra-hot Jupiters observed by TESS",
        table(["Planet", "Eclipse depth (ppm)", "Phase variation (ppm)", "Nightside", "Offset", "Other results"],
              [[pcell(r[0], r[1], r[7])] + r[2:7] for r in tess]))))

    kepler = [
        ["Kepler-7b", "Kepler + Spitzer", "\\(A_g = 0.35 \\pm 0.02\\); no thermal emission detected in Spitzer", "West", "Reflective clouds west of the substellar point", c("demory2013")],
        ["HAT-P-7b", "Kepler, 4 yr", "Third harmonic detected " + c("esteves2015"), "−0.086 to +0.143 in phase (claimed variable)", "Variability may be stellar supergranulation " + c("lally2022"), c("armstrong2016")],
        ["14 Kepler systems", "Kepler, 18 quarters", "Most \\(A_g < 0.25\\); exceptions Kepler-10b, Kepler-91b, KOI-13b", "Offsets for six planets", "Offsets correlate with temperature", c("esteves2015")],
    ]
    S.append(("kepler", "Kepler", section("kepler", "Kepler · visible light (420–900 nm)", "Kepler phase curves",
        table(["Planet", "Main measurement", "Offset", "Interpretation"], [[pcell(r[0], r[1], r[5])] + r[2:5] for r in kepler]))))

    ir = [
        ["HD 189733b", "Spitzer 8 µm", "\\(T_{\\rm max} = 1212 \\pm 11\\) K, \\(T_{\\rm min} = 973 \\pm 33\\) K", "16 ± 6° east", "Efficient day–night redistribution", c("knutson2007")],
        ["55 Cnc e", "Spitzer 4.5 µm", "Occultation 154 ± 23 ppm; hottest hemisphere \\(2697^{+268}_{-275}\\) K; coldest \\(1376^{+344}_{-451}\\) K", "41 ± 12° east", "Strong day–night contrast on a super-Earth", c("demory2016")],
        ["LHS 3844b", "Spitzer 4.5 µm", "\\(T_{\\rm day} = 1040 \\pm 40\\) K; nightside consistent with 0 K", "symmetric", "No thick atmosphere (> 10 bar ruled out at 3σ)", c("kreidberg2019")],
        ["TRAPPIST-1 b", "JWST MIRI 15 µm (eclipses)", "Dayside brightness ~ bare-rock value", "—", "Consistent with no significant atmosphere", c("greene2023")],
    ]
    S.append(("ir", "Infrared", section("ir", "Spitzer & JWST · infrared", "Infrared phase curves and eclipses",
        table(["Planet", "Main measurement", "Offset", "Interpretation"], [[pcell(r[0], r[1], r[5])] + r[2:5] for r in ir])
        + callout("why", "Why infrared results belong here", "Optical eclipse depths are usually combined with infrared "
                  "ones to separate reflection from emission, and the infrared results anchor the trends (offsets, nightside "
                  "temperatures) that optical phase curves are compared against."))))

    S.append(refs_section(["shporer2019", "wong2020w19", "daylan2021", "bourrier2020", "wong2020k9", "vonessen2020", "wong2022",
                           "owens2021", "wong2021y2", "demory2013", "armstrong2016", "lally2022", "esteves2015", "knutson2007",
                           "demory2016", "kreidberg2019", "greene2023"]))
    register("diss-planets.html", G, "Results by planet · Dissertation · Physics Notebook", "Dissertation · literature",
             "Results by <em>planet</em>",
             "Published eclipse depths, phase amplitudes, offsets and temperatures for well-studied tidally locked planets, with sources.",
             S, nav="Results by planet", after=nav(4))


# ---------------------------------------------------------------- data
def data():
    S = []
    S.append(("products", "Data products", section("products", "Missions", "TESS and Kepler at a glance",
        table(["", "TESS", "Kepler"], [
            ["Observing block", "Sectors of ~27 days (two ~13.7-day spacecraft orbits)", "Quarters of ~93 days"],
            ["Target cadences", "120 s (and 20 s for some targets)", "Long cadence ~29.4 min, short cadence ~1 min"],
            ["Full-frame images", "30 min (years 1–2), 10 min (3–4), 200 s (from year 5)", "Not routinely"],
            ["Bandpass", "~600–1000 nm", "~420–900 nm"],
            ["Light-curve columns", "<code>SAP_FLUX</code>, <code>PDCSAP_FLUX</code>, <code>QUALITY</code>", "Same"],
            ["Archive", "MAST; <code>lightkurve</code>", "MAST; <code>lightkurve</code>"],
        ])
        + callout("tip", "Header keywords", "<code>CROWDSAP</code> (fraction of aperture flux from the target) and "
                  "<code>FLFRCSAP</code> (fraction of the target's flux captured). Crowding dilutes every depth and amplitude."))))

    S.append(("systematics", "Systematics", section("systematics", "Checklist", "Common systematics",
        table(["Effect", "Looks like", "Typical handling"], [
            ["Momentum dumps (TESS)", "Short jumps every few days", "Quality flags; drop or model nearby cadences"],
            ["Ramps at orbit starts", "Flux ramp after each data downlink", "Trim or fit an exponential " + c("shporer2019", "bourrier2020")],
            ["Scattered light", "Ramps near orbit edges", "Trim affected stretches"],
            ["Pointing jitter", "Extra scatter", "PDCSAP; decorrelate against centroids"],
            ["Stellar variability and pulsations", "Signals not at the orbital period", "Periodogram away from orbital frequency; model pulsations " + c("vonessen2020")],
            ["Crowding", "Diluted depths", "Record CROWDSAP; correct SAP flux"],
        ]))))

    S.append(("feasibility", "Feasibility", section("feasibility", "Planning", "Is a signal detectable?", prose(
        "A quick check: expected eclipse depth divided by the noise on the eclipse duration,")
        + '<div class="math">\\[\\mathrm{S/N} \\approx \\frac{D_{\\rm ecl}}{\\sigma_{\\rm 1\\,h}/\\sqrt{N_{\\rm h}}}\\]</div>'
        + prose("where \\(\\sigma_{\\rm 1\\,h}\\) is the scatter of 1-hour bins and \\(N_{\\rm h}\\) the total hours in "
                "eclipse over all observed eclipses. Expected depths come from the energy-balance code on the "
                "<a href=\"diss-theory.html#energy\">theory page</a>."))))

    S.append(("searching", "Searching ADS", section("searching", "Literature", "Searching NASA ADS", prose(
        "NASA ADS (ui.adsabs.harvard.edu) covers astronomy with citation counts, reference lists and BibTeX export. "
        "Fielded searches combine with spaces (AND) or <code>OR</code>:")
        + table(["Search", "Finds"], [
            ['<code>abs:"phase curve" abs:"TESS"</code>', "Both phrases in title, abstract or keywords"],
            ['<code>author:"^Wong, I"</code>', "Papers with this <i>first</i> author"],
            ["<code>year:2018-2026</code>", "Year range"],
            ["<code>property:refereed</code>", "Peer-reviewed only"],
            ["<code>citations(abs:\"WASP-18b\")</code>", "Papers citing the matching papers"],
            ["<code>references(bibcode:…)</code>", "A paper's reference list"],
        ])
        + code('abs:"phase curve" abs:("TESS" OR "Kepler") abs:"hot Jupiter" year:2015-2026 property:refereed', "text", "A useful starting query")
        + callout("tip", "New papers", "The arXiv astro-ph.EP listing and ADS email alerts (myADS) catch new phase-curve papers."))))

    S.append(refs_section(["shporer2019", "bourrier2020", "vonessen2020"]))
    register("diss-data.html", G, "Data · Dissertation · Physics Notebook", "Dissertation · data",
             "Data: <em>TESS &amp; Kepler</em>",
             "Data products, common systematics, a quick detectability check, and how to search the literature.",
             S, nav="Data: TESS & Kepler", after=nav(5))


# ---------------------------------------------------------------- reading list
def reading():
    S = []
    groups = [("Review", "reviews", "Reviews: start here"), ("Theory", "theory", "Theory"),
              ("Population", "population", "Population studies"), ("Planet", "planets", "Individual planets"),
              ("Methods", "methods", "Methods and software")]
    for kind, sid, title in groups:
        keys = [k for k, v in REFS.items() if v[4] == kind]
        S.append((sid, title.split(":")[0], section(sid, "Reading list", title, reflist(keys))))
    S.insert(0, ("about", "About", section("about", "Reading list", "Every source in this section", prose(
        "All papers cited on these pages, grouped by type, with links to NASA ADS or arXiv. For BibTeX, open the ADS "
        "record and use <b>Export → BibTeX</b>; see <a href=\"latex-refs.html\">references &amp; BibTeX</a>."))))
    register("diss-reading.html", G, "Reading list · Dissertation · Physics Notebook", "Dissertation · references",
             "Reading <em>list</em>",
             "Every paper cited in this section, grouped into reviews, theory, population studies, individual planets and methods.",
             S, nav="Reading list", after=nav(6), maths=False)


def explorer():
    lab = """<div class="lab" id="phaselab">
<div class="panel"><h4>Orbit, seen from above</h4><canvas id="pl-orbit" aria-label="Top-down view of the orbit"></canvas>
<div class="phase-row"><button type="button" id="pl-play">Pause</button>
<input type="range" id="pl-phase" min="0" max="1" step="0.001" aria-label="Orbital phase"><output id="pl-phase-o"></output></div></div>
<div class="panel"><h4>The planet, seen from Earth</h4><canvas id="pl-disk" aria-label="Planet disk temperature map"></canvas>
<div class="readouts" id="pl-read"></div></div>
<div class="panel wide"><h4>Light curve</h4><canvas id="pl-lc" aria-label="Light curve"></canvas></div>
<div class="panel wide"><h4>Real planets</h4><select id="pl-planet" class="lab-select" aria-label="Load a real planet"></select>
<p class="lab-info" id="pl-info" hidden></p>
<h4 style="margin-top:12px">Example planets</h4><div class="presets" id="pl-presets"></div>
<h4 style="margin-top:12px">Bandpass</h4><div class="presets" id="pl-bands"></div>
<h4 style="margin-top:12px">Parameters</h4><div class="ctrls" id="pl-ctrls"></div></div>
</div>
<script src="assets/planets.js" defer></script><script src="assets/phaselab.js" defer></script>"""
    S = [("lab", "Explorer", section("lab", "Interactive", "Phase-curve explorer", prose(
        "A tidally locked planet on a circular orbit. Drag the sliders and watch the transit, the phase curve and the "
        "secondary eclipse respond. Phase \\(\\varphi=0\\) is mid-transit and \\(\\varphi=0.5\\) is mid-eclipse.") + lab)),
         ("model", "The model", section("model", "Behind the explorer", "Equations used", prose(
        "Temperatures follow the energy-balance model of Cowan &amp; Agol " + c("cowan2011b") + ":"
        "\\[T_0=\\frac{T_\\star}{\\sqrt{a/R_\\star}},\\qquad "
        "T_{\\rm day}=T_0(1-A_B)^{1/4}\\left(\\tfrac23-\\tfrac{5}{12}\\varepsilon\\right)^{1/4},\\qquad "
        "T_{\\rm night}=T_0(1-A_B)^{1/4}\\left(\\tfrac{\\varepsilon}{4}\\right)^{1/4}.\\]"
        "Each hemisphere radiates as a blackbody; its flux relative to the star is the band-integrated photon ratio"
        "\\[\\frac{F_{\\rm p}}{F_\\star}=\\left(\\frac{R_{\\rm p}}{R_\\star}\\right)^2\\frac{\\int \\lambda B_\\lambda(T_{\\rm p})\\,d\\lambda}{\\int \\lambda B_\\lambda(T_\\star)\\,d\\lambda}.\\]"
        "The thermal phase curve is a single sinusoid between the nightside and dayside fluxes, shifted by the hotspot "
        "offset \\(\\delta\\) (positive = eastward, which moves the peak to before the eclipse):"
        "\\[F_{\\rm th}(\\varphi)=F_{\\rm night}+\\left(F_{\\rm day}-F_{\\rm night}\\right)\\frac{1-\\cos(2\\pi\\varphi+\\delta)}{2}.\\]"
        "Reflected light uses a Lambert sphere with phase angle \\(\\cos\\alpha=-\\sin i\\cos 2\\pi\\varphi\\):"
        "\\[F_{\\rm refl}(\\varphi)=A_g\\left(\\frac{R_{\\rm p}}{a}\\right)^2\\frac{\\sin\\alpha+(\\pi-\\alpha)\\cos\\alpha}{\\pi}.\\]"
        "The transit uses quadratic limb darkening (\\(u_1=0.4,\\ u_2=0.25\\)) integrated over the area the planet covers, "
        "with projected separation \\(z=(a/R_\\star)\\sqrt{\\sin^2 2\\pi\\varphi+\\cos^2 i\\cos^2 2\\pi\\varphi}\\) " + c("mandel2002") + ". "
        "During the eclipse the planet's flux is multiplied by the fraction of its disk still visible.") +
        callout("gotcha", "Limits of the model",
        "Circular orbit, blackbody hemispheres, a single-sinusoid phase curve and no ellipsoidal variation, Doppler beaming "
        "or stellar variability. Good for intuition and order-of-magnitude checks; use a full model "
        "(see <a href=\"diss-models.html\">models &amp; methods</a>) for fitting real data."))),
         ("try", "Things to try", section("try", "Explore", "Things to try", prose(
        "<ul><li>Set \\(\\varepsilon=0\\) and then \\(\\varepsilon=1\\): the amplitude collapses as heat reaches the nightside.</li>"
        "<li>Move the hotspot offset and read off the peak phase: \\(\\varphi_{\\rm peak}\\approx 0.5-\\delta/360^\\circ\\).</li>"
        "<li>Switch the bandpass from TESS to Spitzer 4.5 µm: thermal emission grows by an order of magnitude, while reflected light does not.</li>"
        "<li>Lower the inclination until the transit disappears (impact parameter \\(b>1+R_{\\rm p}/R_\\star\\)).</li>"
        "<li>The rocky-planet preset gives an eclipse of a few ppm in the TESS band: the reason most rocky-planet phase curves need JWST.</li></ul>")))]
    S.append(refs_section(["cowan2011b", "mandel2002", "parmentier2018"]))
    register("diss-explorer.html", G, "Phase-curve explorer · Dissertation · Physics Notebook", "Dissertation · interactive",
             "Phase-curve <em>explorer</em>",
             "Change the star, the orbit and the atmosphere, and see the transit, phase curve and eclipse that result.",
             S, nav="Phase-curve explorer", after=nav(7), maths=True)


LABJS = '<script src="assets/labkit.js" defer></script>'


def atlas():
    lab = """<div class="lab" id="atlas"><div class="panel wide"><div class="presets" id="at-views"></div>
<div class="lab-plot"><canvas id="at-plot" aria-label="Scatter plot of published measurements"></canvas><div class="lab-tip" id="at-tip" hidden></div></div>
<p class="lab-info" id="at-read"></p></div></div>""" + LABJS + '<script src="assets/planets.js" defer></script><script src="assets/atlas.js" defer></script>'
    S = [("atlas", "Atlas", section("atlas", "Interactive", "Published results at a glance", prose(
            "Each point is a published measurement from the <a href=\"diss-planets.html\">results by planet</a> page, plotted "
            "against the irradiation temperature \\(T_0=T_\\star\\sqrt{R_\\star/a}\\). Hover a point for its value and source; "
            "click it to load that planet into the <a href=\"diss-explorer.html\">phase-curve explorer</a>.") + lab)),
         ("all", "All planets", section("all", "Data", "Every planet in the data file",
            '<div class="tbl" id="at-table"></div>' + prose(
            "<p class=\"small muted\">System parameters (star temperature, \\(a/R_\\star\\), \\(R_p/R_\\star\\), inclination, period, "
            "TESS magnitude) are from the NASA Exoplanet Archive's Planetary Systems Composite Parameters table, retrieved "
            "6 December 2026. The composite table mixes values from different papers, so check the original references "
            "before quoting them.</p>"))),
         ("notes", "Reading the plots", section("notes", "Caveats", "Comparing like with like", prose(
            "<ul><li>Temperatures from TESS (optical) and Spitzer (infrared) are brightness temperatures in different bands, "
            "and some are hemisphere averages while others are the hottest or coldest hemisphere.</li>"
            "<li>The model lines use the Cowan &amp; Agol (2011) energy balance with zero Bond albedo " + c("cowan2011b") + ".</li>"
            "<li>The predicted eclipse depths assume blackbody emission in the TESS band from the hottest possible dayside "
            "(no albedo, no redistribution), with no reflected light.</li>"
            "<li>To add a planet or a new measurement, edit <code>site/assets/planets.js</code>; every interactive page "
            "picks it up.</li></ul>"))),
         refs_section(["cowan2011b", "keating2019", "zhang2018"])]
    register("diss-atlas.html", G, "Planet atlas · Dissertation · Physics Notebook", "Dissertation · interactive",
             "Planet <em>atlas</em>",
             "Published temperatures, offsets and eclipse depths against irradiation, with simple model lines. Click a planet to explore it.",
             S, nav="Planet atlas", after=nav(8), maths=True)


def detect():
    lab = """<div class="lab" id="detect">
<div class="panel wide"><h4>Planet</h4><select id="dt-planet" class="lab-select" aria-label="Load a real planet"></select>
<p class="lab-info" id="dt-src"></p><h4 style="margin-top:12px">Noise level</h4><div class="presets" id="dt-noise"></div></div>
<div class="panel"><h4>Inputs</h4><div class="ctrls one" id="dt-ctrls"></div></div>
<div class="panel"><h4>Result</h4><p class="lab-verdict" id="dt-verdict"></p><div class="readouts two" id="dt-read"></div></div>
<div class="panel wide"><canvas id="dt-plot" aria-label="Signal-to-noise against number of sectors"></canvas></div>
</div>""" + LABJS + '<script src="assets/planets.js" defer></script><script src="assets/detect.js" defer></script>'
    S = [("calc", "Calculator", section("calc", "Interactive", "Can TESS detect it?", prose(
            "Pick a planet or type in your own numbers to estimate how significant its secondary eclipse and phase variation "
            "would be after a given number of TESS sectors. Useful for choosing targets before downloading anything.") + lab)),
         ("how", "How it works", section("how", "Behind the calculator", "Equations used", prose(
            "The expected 1-hour noise for a TESS 2-minute target comes from an empirical fit to the measured precision of "
            "every primary-mission target " + c("kunimoto2022") + ":"
            "\\[\\sigma_{\\rm 1\\,h}=a+b\\,10^{0.2(T-10)}+c\\,10^{0.4(T-10)},\\]"
            "with \\((a,b,c)=(50.2,\\,97.4,\\,92.9)\\) ppm for a typical star (50th percentile) and \\((23.1,\\,140.2,\\,50.0)\\) ppm "
            "for a quiet one (10th percentile). With \\(N_{\\rm h}\\) hours spent in eclipse in total,"
            "\\[\\mathrm{S/N}_{\\rm ecl}\\approx\\frac{D}{\\sigma_{\\rm 1\\,h}/\\sqrt{N_{\\rm h}}},\\qquad "
            "N_{\\rm h}=\\frac{27.4\\,{\\rm d}\\times 0.9\\times N_{\\rm sectors}}{P}\\,T_{14},\\]"
            "where 0.9 allows for the gap in each sector. For the phase variation, fitting a sinusoid of semi-amplitude \\(A\\) "
            "to \\(N\\) hourly points gives \\(\\sigma_A=\\sigma_{\\rm 1\\,h}\\sqrt{2/N}\\).") +
            callout("gotcha", "What this leaves out",
            "Stellar variability, red noise and systematics, contamination from nearby stars, and the extra uncertainty from "
            "fitting the baseline. Real S/N is usually lower, so treat a result near 3σ as \"probably not\"."))),
         refs_section(["kunimoto2022"])]
    register("diss-detect.html", G, "Can I detect it? · Dissertation · Physics Notebook", "Dissertation · interactive",
             "Can I <em>detect</em> it?",
             "Expected signal-to-noise of a TESS eclipse and phase curve from the star's magnitude, the signal size and the amount of data.",
             S, nav="Can I detect it?", after=nav(9), maths=True)


def fitlab():
    lab = """<div class="lab" id="fitlab">
<div class="panel wide"><canvas id="ft-plot" aria-label="Data, model, residuals and chi-squared map"></canvas></div>
<div class="panel"><h4>Your model</h4><div class="ctrls one" id="ft-guess"></div><p class="lab-verdict" id="ft-verdict"></p>
<div class="presets"><button type="button" id="ft-best">Show the best fit</button><button type="button" id="ft-truth">Reveal the true values</button><button type="button" id="ft-new">New data</button></div></div>
<div class="panel"><h4>Data</h4><div class="ctrls one" id="ft-data"></div><h4 style="margin-top:12px">Numbers</h4><div class="readouts two" id="ft-read"></div></div>
</div>""" + LABJS + '<script src="assets/fitlab.js" defer></script>'
    S = [("lab", "Fit it", section("lab", "Interactive", "Fit a phase curve by hand", prose(
            "Simulated planet flux with the transit removed, hidden true parameters and white noise. Move the three sliders "
            "until the residuals look like pure noise, then compare your answer with the least-squares fit.") + lab)),
         ("model", "The model", section("model", "Behind the lab", "Model and fitting", prose(
            "The planet's flux is the harmonic model with the eclipse removing it entirely around phase 0.5 "
            "(see <a href=\"diss-models.html\">models &amp; methods</a>):"
            "\\[F_p(\\varphi)=V(\\varphi)\\,\\big[f_p-A\\cos(2\\pi\\varphi+\\delta)\\big],\\]"
            "where \\(V\\) is the visible fraction of the planet. Goodness of fit is"
            "\\[\\chi^2=\\sum_i\\left(\\frac{y_i-F_p(\\varphi_i)}{\\sigma}\\right)^2,\\qquad \\chi^2_\\nu=\\frac{\\chi^2}{N-3}.\\]"
            "Writing \\(-A\\cos(2\\pi\\varphi+\\delta)=c_1\\cos2\\pi\\varphi+c_2\\sin2\\pi\\varphi\\) makes the model linear in "
            "\\((f_p,c_1,c_2)\\), so the best fit is found exactly with one matrix inversion; uncertainties on \\(A\\) and \\(\\delta\\) "
            "then follow from the covariance matrix and the Jacobian, as on the <a href=\"py-fitting.html\">fitting page</a>.") +
            callout("tip", "Reading the χ² map",
            "Dark is low χ². The valley's shape shows how well the data pin down each parameter: a long, thin valley means "
            "the two parameters are correlated. Lower the noise or add points and watch it shrink."))),
         ]
    register("diss-fit.html", G, "Fit it yourself · Dissertation · Physics Notebook", "Dissertation · interactive",
             "Fit it <em>yourself</em>",
             "Fit a noisy phase curve with sliders while χ² and the residuals update, then compare with the exact least-squares answer.",
             S, nav="Fit it yourself", after=nav(10), maths=True)


def build():
    overview(); theory(); models(); findings(); planets(); data(); reading(); explorer(); atlas(); detect(); fitlab()
