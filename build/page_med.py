"""Medical physics primer: radiation, dose, imaging and Python tools."""
from common import *
import course_med as M

G = "medical"
PAGES_ = [("med-interactions.html", "Radiation & matter"), ("med-dose.html", "Dose & radiobiology"),
          ("med-imaging.html", "Imaging: CT, MRI & more"), ("med-python.html", "Medical physics in Python")]


def img(name, cap):
    return fig(f"assets/med/{name}", cap, cap)


def nav(i):
    prev = PAGES_[i - 1] if i > 0 else None
    nxt = PAGES_[i + 1] if i + 1 < len(PAGES_) else None
    h = '<div class="pager">'
    if prev:
        h += f'<a href="{prev[0]}"><span class="k">← Previous</span>{prev[1]}</a>'
    if nxt:
        h += f'<a class="next" href="{nxt[0]}"><span class="k">Next →</span>{nxt[1]}</a>'
    return h + "</div>"


# ---------------------------------------------------------------- interactions
def interactions():
    S = []
    S.append(("why", "Why start here", section("why", "Foundations", "Everything starts with interactions", prose(
        "Every part of medical physics, from an X-ray image to a radiotherapy plan, comes down to how radiation "
        "loses energy in tissue. Photons (X-rays, gamma rays) interact rarely but individually; charged particles "
        "(electrons, protons) lose energy continuously along their path. That difference explains why photon beams "
        "fade exponentially while proton beams stop at a sharp depth.")
        + callout("mine", "How these pages fit together", "A primer for medical physics: the core physics, connected to familiar lab topics (Compton "
                  "scattering, NMR, Fourier transforms, Monte Carlo)."))))

    S.append(("photons", "Photon interactions", section("photons", "Photons", "The three main photon interactions",
        table(["Interaction", "What happens", "Depends on", "Dominates in tissue"], [
            ["<b>Photoelectric effect</b>", "Photon absorbed, an inner-shell electron ejected", "Roughly \\(\\propto Z^{3}/E^{3}\\)", "Below ~30 keV; why bone (higher Z) shows up on X-rays"],
            ["<b>Compton scattering</b>", "Photon scatters off a loosely bound electron, losing some energy", "Electron density; almost independent of Z", "~30 keV to ~20 MeV: diagnostic CT and radiotherapy beams"],
            ["<b>Pair production</b>", "Photon becomes an electron–positron pair near a nucleus", "Threshold 1.022 MeV; \\(\\propto Z^2\\)", "High-energy beams (tens of MeV)"],
        ])
        + prose("The Compton scattered energy follows from energy and momentum conservation (the same formula as in the "
                "Compton lab):")
        + '<div class="math">\\[E\' = \\frac{E}{1 + \\dfrac{E}{m_e c^2}(1 - \\cos\\theta)}\\]</div>'
        + prose("and the probability of scattering is given by the <b>Klein–Nishina</b> cross-section, which reduces to the "
                "classical Thomson value \\(\\sigma_T = \\tfrac{8\\pi}{3} r_e^2\\) at low energy and falls at high energy:")
        + '<div class="math">\\[\\sigma_{KN} = 2\\pi r_e^2\\left\\{\\frac{1+k}{k^2}\\left[\\frac{2(1+k)}{1+2k} - \\frac{\\ln(1+2k)}{k}\\right] + \\frac{\\ln(1+2k)}{2k} - \\frac{1+3k}{(1+2k)^2}\\right\\}, \\quad k = \\frac{E}{m_e c^2}\\]</div>')))

    S.append(("attenuation", "Attenuation", section("attenuation", "Beer–Lambert", "Attenuation and half-value layers", prose(
        "A narrow photon beam through a thickness \\(x\\) of material is attenuated exponentially. The linear attenuation "
        "coefficient \\(\\mu\\) adds up all the interaction cross-sections; dividing by density gives the mass attenuation "
        "coefficient \\(\\mu/\\rho\\), which is tabulated (NIST XCOM).")
        + '<div class="math">\\[I(x) = I_0\\, e^{-\\mu x}, \\qquad \\mathrm{HVL} = \\frac{\\ln 2}{\\mu}, \\qquad \\mu = n_e\\,\\sigma_{KN} + \\ldots\\]</div>'
        + code(M.ATTENUATION, "python", "attenuation.py")
        + output("attenuation")
        + img("attenuation.png", "Left: Compton mass attenuation in water from the Klein–Nishina formula. Right: exponential attenuation at three energies (Compton only, so the 0.1 MeV curve slightly underestimates the real attenuation).")
        + callout("tip", "Check against real data", "NIST's XCOM tables give \\(\\mu/\\rho\\) for water of about "
                  "0.0707 cm²/g at 1 MeV, essentially the Compton value computed here. At 100 keV the photoelectric and "
                  "coherent contributions add a few percent more.")
        + callout("gotcha", "Narrow beam vs broad beam", "\\(e^{-\\mu x}\\) counts photons that haven't interacted at all. "
                  "In a broad beam, scattered photons still reach the detector, so the measured intensity is higher. This is "
                  "the build-up factor, and the Monte Carlo on the <a href=\"med-python.html#monte-carlo\">Python page</a> "
                  "shows it directly."))))

    S.append(("charged", "Charged particles", section("charged", "Electrons and protons", "Charged particles and the Bragg peak", prose(
        "A charged particle interacts with many electrons at once, losing a little energy each time. The mean energy loss "
        "per unit length (<b>stopping power</b>) is given by the Bethe formula:")
        + '<div class="math">\\[-\\frac{dE}{dx} = \\frac{4\\pi n_e z^2}{m_e c^2 \\beta^2}\\left(\\frac{e^2}{4\\pi\\varepsilon_0}\\right)^2\\left[\\ln\\frac{2 m_e c^2 \\beta^2}{I(1-\\beta^2)} - \\beta^2\\right]\\]</div>'
        + prose("The \\(1/\\beta^2\\) factor is the key: as the particle slows down it loses energy faster and faster, so a "
                "proton deposits most of its energy in the last few millimetres of its range, the <b>Bragg peak</b>. "
                "\\(I\\) is the mean excitation energy of the material (about 75 eV for water).")
        + table(["Particle", "Path", "Depth–dose"], [
            ["Photons", "Exponential attenuation; no fixed range", "Build-up then slow fall-off"],
            ["Electrons", "Tortuous (light, scatter a lot)", "Fairly flat, then falls over a few cm"],
            ["Protons, carbon ions", "Almost straight", "Low entrance dose, sharp Bragg peak, then almost nothing"],
        ])
        + prose("The depth–dose curves are on the <a href=\"med-dose.html#depth-dose\">next page</a>."))))

    register("med-interactions.html", G, "Radiation & matter · Medical physics · Joana's Physics Notebook", "Medical physics · interactions",
             "Radiation meets <em>matter</em>",
             "Photoelectric effect, Compton scattering and pair production, attenuation and half-value layers, and why protons stop at a Bragg peak.",
             S, nav="Radiation & matter", after=nav(0))


# ---------------------------------------------------------------- dose
def dose():
    S = []
    S.append(("quantities", "Dose quantities", section("quantities", "Units", "Dose quantities",
        table(["Quantity", "Definition", "Unit", "Used for"], [
            ["Absorbed dose \\(D\\)", "Energy deposited per unit mass, \\(dE/dm\\)", "gray (Gy = J/kg)", "Radiotherapy prescriptions, physics"],
            ["Kerma \\(K\\)", "Kinetic energy released to charged particles per unit mass", "Gy", "Beam output; equals dose once electrons are in equilibrium"],
            ["Equivalent dose \\(H_T\\)", "\\(\\sum_R w_R D_{T,R}\\), weighted by radiation type", "sievert (Sv)", "Radiation protection, one organ"],
            ["Effective dose \\(E\\)", "\\(\\sum_T w_T H_T\\), weighted by organ sensitivity", "Sv", "Comparing whole-body risk (e.g. X-ray vs CT)"],
        ])
        + table(["Radiation", "Weighting \\(w_R\\) (ICRP 103)"], [
            ["Photons, electrons, muons", "1"], ["Protons", "2"], ["Alpha particles, heavy ions", "20"],
            ["Neutrons", "Continuous function of energy, roughly 2.5–20"],
        ])
        + callout("gotcha", "Gy vs Sv", "A radiotherapy course of 60 Gy to a tumour and a 2 mSv CT scan are not on the same "
                  "scale. Effective dose (Sv) is a protection quantity for low, whole-body-averaged doses; therapy doses are "
                  "absorbed doses (Gy) to a small target volume."))))

    S.append(("let", "LET & RBE", section("let", "Quality", "LET and biological effectiveness", prose(
        "<b>Linear energy transfer</b> (LET) is the energy deposited per unit track length. Sparsely ionising radiation "
        "(photons, fast electrons: low LET) mostly causes repairable single-strand DNA breaks; densely ionising radiation "
        "(alpha particles, slow protons at the end of their range: high LET) causes clustered, harder-to-repair damage.")
        + '<div class="math">\\[\\mathrm{RBE} = \\frac{D_{\\text{reference (photons)}}}{D_{\\text{test radiation}}}\\quad\\text{for the same biological effect}\\]</div>'
        + prose("Clinical proton therapy uses a generic RBE of 1.1, although RBE rises towards the end of the range."))))

    S.append(("depth-dose", "Depth–dose", section("depth-dose", "Beams", "Depth–dose curves", prose(
        "A model for protons follows from the empirical Bragg–Kleeman rule \\(R = \\alpha E^p\\) (range vs energy in water), "
        "smeared by range straggling (Bortfeld 1997). The photon curve is a simple build-up times exponential:")
        + code(M.DEPTH_DOSE, "python", "depth_dose.py")
        + img("depth_dose.png", "Relative dose vs depth in water. Simplified models: real proton curves also include nuclear interactions, and real photon curves come from measurement or Monte Carlo.")
        + table(["Feature", "Physics", "Clinical use"], [
            ["Photon build-up (first ~1.5 cm at 6 MV)", "Secondary electrons need distance to build up", "Skin sparing"],
            ["Proton Bragg peak", "Stopping power \\(\\propto 1/\\beta^2\\)", "Very little dose beyond the tumour"],
            ["Spread-out Bragg peak", "Sum of peaks at several energies", "Covers the whole tumour depth"],
        ]))))

    S.append(("lq", "Linear–quadratic model", section("lq", "Radiobiology", "Cell survival and fractionation", prose(
        "The <b>linear–quadratic model</b> describes the fraction of cells surviving a single dose \\(D\\): the linear term "
        "counts lethal damage from one track, the quadratic term damage from two tracks. For \\(n\\) fractions of dose "
        "\\(d\\), the <b>biologically effective dose</b> lets you compare different schedules:")
        + '<div class="math">\\[S = e^{-\\alpha D - \\beta D^2}, \\qquad \\mathrm{BED} = n d\\left(1 + \\frac{d}{\\alpha/\\beta}\\right)\\]</div>'
        + code(M.LQ, "python", "lq_model.py")
        + output("lq_model")
        + img("lq_model.png", "Left: survival curves for tissues with different α/β. Right: BED of a 60 Gy course split into more and more fractions.")
        + callout("why", "Why radiotherapy is fractionated", "Late-responding healthy tissue has a low α/β (~3 Gy), tumours "
                  "typically a higher one (~10 Gy). Splitting the dose into many small fractions lowers the BED for both, "
                  "but much more for the healthy tissue: going from 1 to 30 fractions cuts BED(3) from 1260 to 100 Gy but "
                  "BED(10) only from 420 to 72 Gy. Healthy tissue also repairs between fractions."))))

    register("med-dose.html", G, "Dose & radiobiology · Medical physics · Joana's Physics Notebook", "Medical physics · dosimetry",
             "Dose &amp; <em>radiobiology</em>",
             "Gray vs sievert, LET and RBE, depth–dose curves for photons and protons, and the linear–quadratic model behind fractionated radiotherapy.",
             S, nav="Dose & radiobiology", after=nav(1))


# ---------------------------------------------------------------- imaging
def imaging():
    S = []
    S.append(("ct", "CT", section("ct", "X-ray CT", "Computed tomography", prose(
        "A CT scanner measures X-ray attenuation along many lines through the body at many angles. Each projection is a "
        "line integral of \\(\\mu\\) (the <b>Radon transform</b>), and stacking them gives a <b>sinogram</b>. "
        "Reconstruction inverts this: plain back-projection smears each projection back across the image and is blurry; "
        "filtering each projection with a ramp filter first (<b>filtered back-projection</b>) gives a sharp image.")
        + '<div class="math">\\[p(\\theta, s) = \\int \\mu(x, y)\\, d\\ell = -\\ln\\frac{I}{I_0}, \\qquad \\mathrm{HU} = 1000\\,\\frac{\\mu - \\mu_{\\rm water}}{\\mu_{\\rm water} - \\mu_{\\rm air}}\\]</div>'
        + code(M.CT, "python", "ct_reconstruction.py")
        + img("ct_reconstruction.png", "The Shepp–Logan phantom, its sinogram, and three reconstructions. With only 15 angles, streak artefacts appear.")
        + callout("why", "Hounsfield units", "HU rescale attenuation so water is 0 and air is −1000. Fat is around −100, soft "
                  "tissue +20 to +80, dense bone above +1000. The <a href=\"med-python.html#windowing\">windowing example</a> "
                  "shows how they're displayed."))))

    S.append(("mri", "MRI", section("mri", "MRI", "MRI: NMR with a map", prose(
        "MRI is the NMR experiment, applied to the hydrogen nuclei in water and fat. In a field \\(B_0\\), "
        "proton spins precess at the Larmor frequency; an RF pulse tips them, and they relax back with times \\(T_1\\) "
        "(longitudinal) and \\(T_2\\) (transverse), exactly the quantities measured in the lab.")
        + '<div class="math">\\[\\omega_0 = \\gamma B_0, \\qquad \\frac{\\gamma}{2\\pi} \\approx 42.58\\ \\text{MHz/T for } {}^1\\mathrm{H}\\]</div>'
        + prose("To make an image, <b>gradient coils</b> make the field (and so the frequency) depend on position. The signal "
                "is then the Fourier transform of the image: the scanner fills <b>k-space</b> line by line, and an inverse "
                "FFT gives the picture.")
        + code(M.KSPACE, "python", "mri_kspace.py")
        + img("mri_kspace.png", "k-space and what each part contributes: the centre holds contrast, the edges hold fine detail.")
        + table(["Weighting", "TR", "TE", "Bright"], [
            ["T1-weighted", "Short", "Short", "Fat; good anatomy"],
            ["T2-weighted", "Long", "Long", "Fluid; good for pathology (oedema)"],
            ["Proton density", "Long", "Short", "Tissue with more hydrogen"],
        ])
        + callout("mine", "Link to NMR in the lab", "Glycerin and mineral oil have different \\(T_1\\) and \\(T_2\\); in MRI, "
                  "different tissues do too. Choosing the repetition time TR and echo time TE decides which relaxation "
                  "time controls the contrast."))))

    S.append(("ultrasound", "Ultrasound", section("ultrasound", "Ultrasound", "Ultrasound", prose(
        "A transducer sends short pulses (typically 2–15 MHz) and listens for echoes. The echo time gives depth, assuming "
        "a speed of sound of 1540 m/s in soft tissue; the strength of each echo depends on the change in acoustic "
        "impedance \\(Z = \\rho c\\) at the boundary.")
        + '<div class="math">\\[d = \\frac{c\\,t}{2}, \\qquad R = \\left(\\frac{Z_2 - Z_1}{Z_2 + Z_1}\\right)^2\\]</div>'
        + callout("why", "Why the gel", "Air has a tiny acoustic impedance compared with skin, so almost all the sound would "
                  "reflect at an air gap. Gel removes the air."))))

    S.append(("nuclear", "Nuclear medicine", section("nuclear", "Nuclear medicine", "Nuclear medicine: PET and SPECT", prose(
        "Here the radiation source is inside the patient: a radioactive tracer goes where the biology takes it, and "
        "detectors outside record where it ends up.")
        + table(["", "PET", "SPECT"], [
            ["Typical isotope", "¹⁸F (as FDG, a glucose analogue); half-life ~110 min", "⁹⁹ᵐTc; half-life ~6 h"],
            ["What's detected", "Two 511 keV photons from positron annihilation, back to back", "Single 140 keV gamma rays"],
            ["How position is found", "Coincidence: the source lies on the line joining the two detectors", "A collimator lets through only photons from one direction"],
            ["Typical use", "Cancer staging, brain metabolism", "Heart perfusion, bone scans"],
        ]))))

    register("med-imaging.html", G, "Imaging · Medical physics · Joana's Physics Notebook", "Medical physics · imaging",
             "Imaging: CT, <em>MRI</em> &amp; more",
             "How CT reconstructs a slice from projections, how MRI turns NMR into an image through k-space, plus ultrasound, PET and SPECT.",
             S, nav="Imaging: CT, MRI & more", after=nav(2))


# ---------------------------------------------------------------- python
DICOM = r'''
import numpy as np
import matplotlib.pyplot as plt
import pydicom
from glob import glob

files = sorted(glob('ct_series/*.dcm'))
slices = [pydicom.dcmread(f) for f in files]
slices.sort(key=lambda ds: float(ds.ImagePositionPatient[2]))     # order along the body

ds = slices[0]
print(ds.Modality, ds.Rows, ds.Columns, ds.PixelSpacing, ds.SliceThickness)

# stored pixel values -> Hounsfield units
volume = np.stack([s.pixel_array * float(s.RescaleSlope) + float(s.RescaleIntercept) for s in slices])
print(volume.shape, volume.min(), volume.max())

plt.imshow(volume[len(slices) // 2], cmap='gray', vmin=-160, vmax=240)    # soft-tissue window
plt.axis('off')
plt.show()
'''


def python_page():
    S = []
    S.append(("dicom", "DICOM files", section("dicom", "Data", "Reading medical images (DICOM)", prose(
        "Clinical images are stored as <b>DICOM</b> files: one file per slice, each with a header (patient position, "
        "pixel spacing, scanner settings) and the pixel data. <code>pydicom</code> reads them:")
        + code(DICOM, "python", "read_ct.py · needs pydicom")
        + needs("pydicom")
        + callout("gotcha", "Stored values aren't HU", "CT pixels are stored as integers. Always apply "
                  "<code>RescaleSlope</code> and <code>RescaleIntercept</code> to get Hounsfield units, and sort slices by "
                  "position, not by file name.")
        + callout("tip", "Practice data", "The Cancer Imaging Archive (TCIA) hosts anonymised public CT and MRI data sets "
                  "for research and teaching. Never put real patient data on a personal laptop or GitHub."))))

    S.append(("windowing", "Windowing", section("windowing", "Display", "Window and level", prose(
        "CT values span about −1000 to +3000 HU, but a screen shows ~256 grey levels and the eye distinguishes far fewer. "
        "A <b>window</b> maps only the range of interest onto black-to-white: level \\(L\\) is the centre, width \\(W\\) "
        "the range.")
        + code(M.HU, "python", "hu_windowing.py")
        + img("hu_windowing.png", "The same image in three windows. The narrow brain window brings out small differences in soft tissue; the bone window shows the skull.")
        + callout("tip", "In matplotlib", "<code>plt.imshow(img, cmap='gray', vmin=L - W/2, vmax=L + W/2)</code> does the "
                  "same thing in one line."))))

    S.append(("monte-carlo", "Monte Carlo", section("monte-carlo", "Simulation", "Monte Carlo photon transport", prose(
        "Monte Carlo is how dose is calculated most accurately: follow millions of individual particles, drawing every "
        "random step from the right physics. Here is a toy version for 1 MeV photons in water: the distance to the next "
        "interaction comes from the exponential law, and each Compton scattering angle from the Klein–Nishina "
        "distribution (by rejection sampling).")
        + '<div class="math">\\[s = -\\frac{\\ln \\xi}{\\mu}, \\quad \\xi \\sim U(0, 1)\\]</div>'
        + code(M.MONTE_CARLO, "python", "monte_carlo_photons.py")
        + output("monte_carlo_photons")
        + img("monte_carlo_photons.png", "Left: 60 photon histories through a 20 cm water slab. Right: the energies of photons leaving the far side: the unscattered peak at 1 MeV plus a continuum of scattered photons.")
        + callout("why", "What the numbers show", "The unscattered fraction matches Beer–Lambert (0.249 vs 0.243), but almost "
                  "twice as many again get through after scattering (0.443). That's the broad-beam build-up from the "
                  "<a href=\"med-interactions.html#attenuation\">attenuation page</a>. The energy each photon loses at a "
                  "Compton scatter goes to an electron, which deposits it nearby: tallying those losses gives a dose map.")
        + callout("gotcha", "A deliberately simple model", "This is a 2D toy: scattering stays in one plane, there's no "
                  "electron transport, and photons are only absorbed below 30 keV (which hardly ever happens in 20 cm, hence "
                  "\"absorbed: 0\"). Real codes (EGSnrc, Geant4, TOPAS) are 3D, include every interaction, and follow the "
                  "electrons too."))))

    S.append(("next", "Going further", section("next", "Next steps", "Tools to know about",
        table(["Tool", "What it is"], [
            ["<code>pydicom</code>", "Read and write DICOM files"],
            ["<code>SimpleITK</code>", "Image registration, filtering and segmentation in 3D"],
            ["<code>scikit-image</code>", "Image processing (used for the CT example above)"],
            ["3D Slicer", "Free desktop app for viewing and segmenting medical images"],
            ["Geant4 / TOPAS, EGSnrc", "Full Monte Carlo radiation transport codes used in research and clinics"],
        ])
        + prose("The maths behind several of these is on other pages here: Fourier transforms on the "
                "<a href=\"code-signals.html\">signals page</a> and Monte Carlo sampling in the "
                "<a href=\"anim-fields.html\">animation course</a>."))))

    register("med-python.html", G, "Python for medical physics · Joana's Physics Notebook", "Medical physics · code",
             "Medical physics in <em>Python</em>",
             "Reading DICOM files, windowing CT images, and a Monte Carlo simulation of photons travelling through water.",
             S, nav="Medical physics in Python", after=nav(3))


def build():
    interactions(); dose(); imaging(); python_page()
