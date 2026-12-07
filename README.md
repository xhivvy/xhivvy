# Joana's Physics Notebook

A multi-page reference website: a literature guide to tidally locked exoplanets, Python (topic guides plus a page
per library), LaTeX (reports, references, a dissertation template), an animation course, and a medical physics primer.

```
physics-notebook/
├── site/      ← THE WEBSITE. Everything INSIDE this folder goes online.
├── build/     ← the Python scripts that generate site/ (only needed for big edits)
└── README.md
```

---

## 1. Look at it on your Mac

Open the `site` folder and double-click **`index.html`**. It opens in your browser and every link works.
Be online: the fonts, the maths and the code colouring load from the internet.

---

## 2. Put it online with GitHub Pages (free)

You only do steps 1–4 once.

**Step 1 · Make a GitHub account** at https://github.com (free). Pick your username carefully:
it becomes part of the address, e.g. `joana-adao` → `https://joana-adao.github.io`.

**Step 2 · Make a repository** (a repository is just a folder that lives on GitHub).
1. Click the **+** at the top right → **New repository**.
2. Repository name: **`your-username.github.io`**, exactly your username followed by `.github.io`.
3. Choose **Public**. Leave everything else as it is. Click **Create repository**.

**Step 3 · Upload the website.** GitHub's upload page takes up to 100 files at a time and the site has
about 95, so do it in two goes to be safe:
1. Unzip `physics-notebook.zip` and open the **`site`** folder.
2. On the new repository's page, click the link **uploading an existing file** (or **Add file → Upload files**).
3. **First go:** drag the **`assets`** folder into the browser. Wait until every file has finished, then click
   **Commit changes** at the bottom.
4. **Second go:** **Add file → Upload files** again, select all the **`.html` files and `thumb.png`** in the `site` folder
   (click one, then ⌘A, then ⌘-click `assets` to deselect it) and drag them in. **Commit changes**.
5. Check: the repository's main page should list `index.html` and an `assets` folder at the top level,
   **not** a folder called `site`.

**Step 4 · Switch on Pages.**
1. In the repository, click **Settings** (top bar) → **Pages** (left sidebar).
2. Under **Build and deployment** → Source: **Deploy from a branch**.
3. Branch: **main**, folder: **/ (root)** → **Save**.
4. Wait a minute or two, refresh, and the page shows *"Your site is live at https://your-username.github.io"*.

### If something looks wrong

| Problem | Fix |
|---|---|
| 404 "There isn't a GitHub Pages site here" | Wait 2–3 minutes. Check `index.html` is at the top of the repository, not inside a `site` folder |
| Page shows but no colours, images or styling | The `assets` folder didn't upload. Upload it again (drag the whole `assets` folder) |
| Upload refuses a file | The browser upload limit is 25 MB per file; every file here is well under that |
| Maths shows as `\(...\)` | You're offline, or the page hasn't finished loading |

### Updating the site later

Upload the changed files the same way (**Add file → Upload files**). Files with the same name replace the old ones.
The site updates within a minute or two.

**If you uploaded an earlier version:** pages that were renamed or removed stay online until you delete them.
The quickest clean start: repository **Settings** → scroll to the bottom → **Delete this repository**, then create it
again and do the two uploads. (Or delete old files one by one: click the file → **⋯** → **Delete file** → **Commit changes**.)

**Easier long-term:** install **GitHub Desktop** (https://desktop.github.com), clone the repository to your Mac,
replace its contents with the new `site` contents, then **Commit** and **Push**. The site's own
"Git & GitHub" page (Coding to learn → Git & GitHub) walks through this.

---

## 3. Changing things

**Easiest:** ask Claude for the change and upload the new files.

**Small text fixes yourself:** open the page's `.html` file in TextEdit or VS Code and change the words,
or edit it directly on GitHub (click the file → pencil icon).

**Bigger edits yourself:** change the Python files in `build/`, then in Terminal:

```bash
cd path/to/physics-notebook/build
python3 build_all.py            # rewrites every page in ../site
```

| File in `build/` | What it controls |
|---|---|
| `page_home.py` | The home page: the 3D hero, its chips, and the list of notes shown there |
| `page_project.py` | **The dissertation project** (Data review): overview, pipeline, timing analysis, O−C explorer, planner, precision, animations, Python skeletons, references. All project references and their check status are in `REFS`; anything assumed is marked with `ASSUMED` |
| `flowcharts.py` | The three project flowcharts. One spec draws both the SVG and the TikZ; run `python3 flowcharts.py` to test-compile the TikZ |
| `page_diss.py` | Background (tidal locking & phase curves): overview, theory, models, findings, results by planet, data, reading list, phase-curve explorer (all references are in `REFS` at the top) |
| `page_py.py` | How the Python and LaTeX pages are put together from sections |
| `page_python.py`, `page_coding.py` | Text and code of the Python topic pages |
| `page_libs.py` | The eight library pages (NumPy, SciPy, Matplotlib, pandas, astropy, lightkurve, batman, emcee) |
| `page_latex.py`, `page_research.py`, `thesis_template.py` | LaTeX pages, references/Zotero, the dissertation template |
| `page_course.py` | The nine animation course pages |
| `page_med.py` | Medical physics (four pages) |
| `page_interactive.py` | The text around the Fourier, MCMC, MRI and CT labs |
| `course_diss.py`, `course_coding.py`, `course_med.py` | The runnable example code behind the figures |
| `common.py` | The sidebar, banner and code-window templates, and the order of the sections |
| `site_style.py` | The dark matplotlib style used for every figure |

Re-making images (needs `numpy matplotlib scipy pillow scikit-image`, and LaTeX for the template):

```bash
python3 make_painterly.py                 # the painted cat artwork banners (needs playwright + Chrome)
python3 make_extra.py course_diss diss    # dissertation figures and printed outputs
python3 make_extra.py course_coding code  # coding figures
python3 make_extra.py course_med med      # medical physics figures
python3 thesis_template.py                # compile the dissertation template
python3 make_course.py                    # animation course GIFs
python3 make_gifs.py                      # "my labs in motion" GIFs
python3 make_figs.py                      # figures on the Python page
```

The interactive parts are plain JavaScript in `site/assets/` (no libraries, nothing to build):

| File | What it does |
|---|---|
| `cosmos.js` | The rotating 3D scene on the home page. Each object is one section; the `OBJ` list near the top sets its name, link, colour and position |
| `planets.js` | **The planet data** used by the explorer, atlas and S/N calculator. Add a planet or a new measurement here and all three pick it up |
| `phaselab.js` | Phase-curve explorer (`diss-explorer.html`); link to a planet with `diss-explorer.html#wasp-18b` |
| `atlas.js` | Planet atlas (`diss-atlas.html`) |
| `detect.js` | "Can I detect it?" (`diss-detect.html`), with the Kunimoto et al. (2022) TESS noise model |
| `fitlab.js` | Fit it yourself (`diss-fit.html`) |
| `fourier.js`, `mcmc.js` | Fourier & aliasing lab and MCMC lab (Python section) |
| `phantom.js`, `mri.js`, `ct.js` | Shepp–Logan phantom, MRI k-space lab and CT reconstruction lab (Medical physics) |
| `tmodels.js` | Timing models (weighted least squares, linear, decay, apsidal, BIC) shared by the O−C explorer and the animations |
| `oclab.js` | O−C explorer (`dr-oc.html`) |
| `planner.js` | Transit-window planner (`dr-planner.html`). Targets, coordinates and ephemerides are in `TARGETS` at the top |
| `precision.js` | Timing-precision calculator (`dr-precision.html`) |
| `anims.js` | The two project animations (`dr-animations.html`) |
| `labkit.js` | Shared helpers for all the labs: plots, sliders, colour maps |

Colours and fonts live at the top of `site/assets/style.css`. Each section has its own colour
(`--c-dissertation`, `--c-python`, `--c-libraries`, `--c-medical`, …).

Don't hand-edit an `.html` file and then run `build_all.py`: the rebuild overwrites hand edits.

---

## Before sharing widely

- The animation course is adapted from Francisco Moura's lectures and credits him. Check he's happy with it being public.
- A repository called `your-username.github.io` must be public on a free account, so anyone with the link can see the site.
