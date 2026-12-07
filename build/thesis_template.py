"""The dissertation LaTeX template: source strings, plus make() which compiles it,
renders preview images and packs a zip for Overleaf into site/assets/research/."""
import shutil, subprocess, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site"
OUTDIR = SITE / "assets" / "research"

MAIN_TEX = r'''
% ============================================================
%  Dissertation template  ·  Physics with Astronomy & Space Science, UCD
%  Compile order: pdflatex -> bibtex -> pdflatex -> pdflatex
%  (Overleaf does this for you. Locally: latexmk -pdf main.tex)
% ============================================================
\documentclass[11pt,a4paper,oneside]{report}

% ---------- fonts and layout
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{microtype}
\usepackage[a4paper,margin=2.5cm]{geometry}
\usepackage{setspace}
\onehalfspacing

% ---------- maths, units, figures, tables
\usepackage{amsmath,amssymb}
\usepackage{siunitx}
\usepackage{graphicx}
\graphicspath{{figures/}}
\usepackage{booktabs}
\usepackage[font=small,labelfont=bf]{caption}
\usepackage{subcaption}

% ---------- flowcharts (styles used by figures/flowchart.tex)
\usepackage{tikz}
\usetikzlibrary{shapes.geometric, arrows.meta, positioning}
\tikzset{
  base/.style   = {draw, thick, align=center, minimum height=9mm, text width=44mm, font=\small},
  data/.style   = {base, trapezium, trapezium left angle=72, trapezium right angle=108,
                   trapezium stretches body, fill=blue!8},
  proc/.style   = {base, rectangle, rounded corners=2mm, fill=orange!12},
  check/.style  = {base, diamond, aspect=2.2, text width=26mm, inner sep=1pt, fill=green!10},
  result/.style = {base, rectangle, fill=violet!10},
  arrow/.style  = {-{Stealth[length=2.5mm]}, thick}
}

% ---------- references: numbered, sorted and compressed, e.g. [2-4]
\usepackage[numbers,sort&compress]{natbib}
% journal macros used in BibTeX exported from NASA ADS
\newcommand{\apj}{ApJ}      \newcommand{\apjl}{ApJL}   \newcommand{\apjs}{ApJS}
\newcommand{\aj}{AJ}        \newcommand{\aap}{A\&A}    \newcommand{\mnras}{MNRAS}
\newcommand{\pasp}{PASP}    \newcommand{\nat}{Nature}  \newcommand{\araa}{ARA\&A}

% ---------- running headers
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\nouppercase{\leftmark}}
\fancyhead[R]{\small\thepage}
\fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\small\thepage}\renewcommand{\headrulewidth}{0pt}}

% ---------- links: load hyperref near the end, cleveref after it
\usepackage[colorlinks=true, linkcolor=blue!50!black, citecolor=teal!60!black, urlcolor=blue!60!black]{hyperref}
\usepackage[capitalise,noabbrev]{cleveref}

% ---------- my shortcuts
\newcommand{\Rp}{R_{\mathrm{p}}}
\newcommand{\Rs}{R_\star}
\newcommand{\Tday}{T_{\mathrm{day}}}
\newcommand{\Tnight}{T_{\mathrm{night}}}

\begin{document}

% ============================================================ title page
\begin{titlepage}
  \centering
  \vspace*{1.5cm}
  {\Large University College Dublin\par}
  \vspace{2mm}
  {\large School of Physics\par}
  \vspace{3cm}
  {\huge\bfseries Tidally Locked Exoplanets\\[3mm] from Photometry\par}
  \vspace{1.2cm}
  {\Large Joana Adão\par}
  \vfill
  {\large A dissertation submitted in partial fulfilment of the requirements for the degree of\\[1mm]
   BSc (Hons) Physics with Astronomy and Space Science\par}
  \vspace{1cm}
  {\large Supervisor: \textit{Name Surname}\par}
  \vspace{4mm}
  {\large \textit{Month Year}\par}
\end{titlepage}

% ============================================================ front matter
\pagenumbering{roman}

\begin{abstract}
\noindent\textit{About 200--300 words, written last.}
One or two sentences of context: why tidally locked planets matter.
What I did: the targets, the data (TESS/Kepler) and the method.
The key results, with numbers and uncertainties.
What they mean, and one sentence on what comes next.
\end{abstract}

\chapter*{Acknowledgements}
Thank your supervisor, anyone who helped, and data sources. This work includes data collected by the TESS mission,
which are publicly available from the Mikulski Archive for Space Telescopes (MAST).

\tableofcontents
\listoffigures
\listoftables

% ============================================================ main text
\cleardoublepage
\pagenumbering{arabic}

\chapter{Introduction}
\label{ch:intro}
Close-in planets are expected to become tidally locked, so that one hemisphere permanently faces the star.
Their light curves contain transits, secondary eclipses and phase variations
\citep{winn2010, shporer2017}. The Transiting Exoplanet Survey Satellite \citep[TESS;][]{ricker2015}
now provides precise photometry for most nearby hot Jupiters.

State the question, why photometry alone, and outline the chapters: \cref{ch:theory} covers the theory,
\cref{ch:data} the data, \cref{ch:method} the method, and \cref{ch:results} the results.

\chapter{Theory}
\label{ch:theory}
Following \citet{cowan2011}, the day-side and night-side temperatures of a planet with Bond albedo $A_B$ and
heat redistribution efficiency $\varepsilon$ are
\begin{equation}
  \Tday = T_0 (1-A_B)^{1/4}\left(\frac{2}{3} - \frac{5}{12}\varepsilon\right)^{1/4},
  \qquad
  \Tnight = T_0 (1-A_B)^{1/4}\left(\frac{\varepsilon}{4}\right)^{1/4},
  \label{eq:temps}
\end{equation}
where $T_0 = T_\star\sqrt{\Rs/a}$. The transit depth is approximately $(\Rp/\Rs)^2$; limb darkening is modelled
with the quadratic law \citep{mandel2002}. \Cref{eq:temps} links the measured eclipse depth and night-side flux to
$A_B$ and $\varepsilon$.

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.85\textwidth]{lightcurve}
  \caption{Components of a hot-Jupiter light curve over one orbit (illustrative values).}
  \label{fig:lightcurve}
\end{figure}

\chapter{Data}
\label{ch:data}
\Cref{tab:data} lists the observations used. Describe the data products, cadence and quality cuts here.

\begin{table}[htbp]
  \centering
  \caption{Example data inventory. Replace with your own targets and values.}
  \label{tab:data}
  \begin{tabular}{l l l S[table-format=4.0] S[table-format=3.0]}
    \toprule
    Target & Mission & Sectors & {Cadence (\si{\second})} & {Noise (ppm\,h$^{1/2}$)} \\
    \midrule
    Planet A & TESS   & 2, 3      & 120  & 210 \\
    Planet B & TESS   & 14--26    & 120  & 340 \\
    Planet C & Kepler & Q1--Q17   & 1765 & 95  \\
    \bottomrule
  \end{tabular}
\end{table}

\chapter{Method}
\label{ch:method}
\Cref{fig:flowchart} summarises the processing. Periods were found with box least squares \citep{kovacs2002};
transit and eclipse models were computed with \texttt{batman} \citep{kreidberg2015} and parameters were
sampled with \texttt{emcee} \citep{foreman-mackey2013}.

\begin{figure}[htbp]
  \centering
  \input{figures/flowchart}
  \caption{Data processing and fitting pipeline.}
  \label{fig:flowchart}
\end{figure}

\begin{figure}[htbp]
  \centering
  \begin{subfigure}{0.49\textwidth}
    \includegraphics[width=\linewidth]{bls}
    \caption{Period search.}
    \label{fig:bls}
  \end{subfigure}\hfill
  \begin{subfigure}{0.49\textwidth}
    \includegraphics[width=\linewidth]{mcmc}
    \caption{Phase-curve fit.}
    \label{fig:mcmc}
  \end{subfigure}
  \caption{Two panels side by side with \texttt{subcaption}: \cref{fig:bls,fig:mcmc}.}
  \label{fig:pair}
\end{figure}

\chapter{Results}
\label{ch:results}
Quote medians with 16th/84th percentiles, e.g.\ a phase amplitude of $158^{+5}_{-6}$\,ppm and an offset of
$11.0^{+1.7}_{-1.6}$\,degrees, or symmetric errors with \texttt{siunitx}: \num{203.6 +- 3.4}\,ppm.

\chapter{Discussion}
\label{ch:discussion}
Compare with published values, discuss systematics and limitations.

\chapter{Conclusions}
\label{ch:conclusions}
Answer the question from \cref{ch:intro} in a few paragraphs.

% ============================================================ references and appendices
\bibliographystyle{unsrtnat}
\bibliography{references}

\appendix
\chapter{Code}
\label{app:code}
Link to the analysis code, e.g.\ \url{https://github.com/your-username/dissertation}.

\end{document}
'''

FLOWCHART_BODY = r'''
% Only the picture: the styles are defined in the preamble of main.tex.
\begin{tikzpicture}[node distance=7mm and 12mm]
  \node[data]   (get)    {TESS / Kepler\\light curves\\(lightkurve, SPOC)};
  \node[proc]   (clean)  [below=of get]    {Remove bad quality flags,\\NaNs and outliers};
  \node[proc]   (detr)   [below=of clean]  {Detrend systematics\\(transits \& eclipses masked)};
  \node[check]  (ok)     [below=of detr]   {Residuals\\flat?};
  \node[proc]   (bls)    [below=of ok]     {Period search (BLS)\\fold and bin};
  \node[proc]   (fit)    [below=of bls]    {Fit transit + eclipse\\+ phase curve (MCMC)};
  \node[result] (out)    [below=of fit]    {$R_p/R_\star$, $a/R_\star$, $i$, eclipse depth,\\amplitude, offset, $T_{\mathrm{day}}$};
  \node[proc]   (redo)   [right=of ok]     {Change detrending\\window / method};
  \draw[arrow] (get) -- (clean);
  \draw[arrow] (clean) -- (detr);
  \draw[arrow] (detr) -- (ok);
  \draw[arrow] (ok) -- node[right, font=\footnotesize] {yes} (bls);
  \draw[arrow] (ok) -- node[above, font=\footnotesize] {no} (redo);
  \draw[arrow] (redo) |- (detr);
  \draw[arrow] (bls) -- (fit);
  \draw[arrow] (fit) -- (out);
\end{tikzpicture}
'''

BIB = r'''
% Exported from NASA ADS (Export -> BibTeX). Check every entry against ADS before submitting.
@ARTICLE{cowan2011,
       author = {{Cowan}, Nicolas B. and {Agol}, Eric},
        title = "{The Statistics of Albedo and Heat Recirculation on Hot Exoplanets}",
      journal = {\apj},
         year = 2011,
       volume = {729},
        pages = {54},
          doi = {10.1088/0004-637X/729/1/54}
}

@INCOLLECTION{winn2010,
       author = {{Winn}, Joshua N.},
        title = "{Transits and Occultations}",
    booktitle = {Exoplanets},
       editor = {{Seager}, S.},
    publisher = {University of Arizona Press},
         year = 2010,
        pages = {55-77}
}

@ARTICLE{shporer2017,
       author = {{Shporer}, Avi},
        title = "{The Astrophysics of Visible-light Orbital Phase Curves in the Space Age}",
      journal = {\pasp},
         year = 2017,
       volume = {129},
       number = {977},
        pages = {072001},
          doi = {10.1088/1538-3873/aa7112}
}

@ARTICLE{ricker2015,
       author = {{Ricker}, George R. and others},
        title = "{Transiting Exoplanet Survey Satellite (TESS)}",
      journal = {Journal of Astronomical Telescopes, Instruments, and Systems},
         year = 2015,
       volume = {1},
        pages = {014003},
          doi = {10.1117/1.JATIS.1.1.014003}
}

@ARTICLE{mandel2002,
       author = {{Mandel}, Kaisey and {Agol}, Eric},
        title = "{Analytic Light Curves for Planetary Transit Searches}",
      journal = {\apjl},
         year = 2002,
       volume = {580},
        pages = {L171-L175},
          doi = {10.1086/345520}
}

@ARTICLE{kovacs2002,
       author = {{Kov{\'a}cs}, G. and {Zucker}, S. and {Mazeh}, T.},
        title = "{A box-fitting algorithm in the search for periodic transits}",
      journal = {\aap},
         year = 2002,
       volume = {391},
        pages = {369-377},
          doi = {10.1051/0004-6361:20020802}
}

@ARTICLE{kreidberg2015,
       author = {{Kreidberg}, Laura},
        title = "{batman: BAsic Transit Model cAlculatioN in Python}",
      journal = {\pasp},
         year = 2015,
       volume = {127},
        pages = {1161},
          doi = {10.1086/683602}
}

@ARTICLE{foreman-mackey2013,
       author = {{Foreman-Mackey}, Daniel and {Hogg}, David W. and {Lang}, Dustin and {Goodman}, Jonathan},
        title = "{emcee: The MCMC Hammer}",
      journal = {\pasp},
         year = 2013,
       volume = {125},
        pages = {306},
          doi = {10.1086/670067}
}
'''


def light_figures(dest):
    """Re-run the dissertation examples with matplotlib's default (print-friendly) style."""
    import os, io, contextlib, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import course_diss as D
    plt.rcdefaults()
    here = os.getcwd()
    os.chdir(dest)
    try:
        for src, made, name in [(D.LIGHTCURVE_MODEL, "lightcurve_components.png", "lightcurve.png"),
                                (D.BLS, "bls_from_scratch.png", "bls.png"), (D.MCMC, "mcmc_phase_curve.png", "mcmc.png")]:
            src = src.replace("color='white'", "color='black'")
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(src, name, "exec"), {"__name__": "__main__"})
            os.replace(made, name)
            plt.close("all")
    finally:
        os.chdir(here)


def previews(work, pages=(1, 8, 10, 15)):
    """Selected pages side by side on the site's dark background."""
    from PIL import Image, ImageFilter
    ims = []
    for n in pages:
        subprocess.run(["pdftoppm", "-png", "-r", "64", "-f", str(n), "-l", str(n), "-singlefile",
                        "main.pdf", f"page{n}"], cwd=work, check=True)
        ims.append(Image.open(work / f"page{n}.png").convert("RGB"))
    w, h = ims[0].size
    gap, pad = 28, 30
    W, H = len(ims) * w + (len(ims) - 1) * gap + 2 * pad, h + 2 * pad
    canvas = Image.new("RGB", (W, H), (11, 16, 36))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, im in enumerate(ims):
        x = pad + i * (w + gap)
        shadow.paste((0, 0, 0, 170), (x + 6, pad + 8, x + w + 6, pad + h + 8))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    canvas.paste(shadow, (0, 0), shadow)
    for i, im in enumerate(ims):
        canvas.paste(im, (pad + i * (w + gap), pad))
    canvas.save(OUTDIR / "thesis_pages.png", optimize=True)


def make():
    work = Path("/tmp/thesis")
    if work.exists():
        shutil.rmtree(work)
    (work / "figures").mkdir(parents=True)
    (work / "main.tex").write_text(MAIN_TEX.lstrip())
    (work / "references.bib").write_text(BIB.lstrip())
    (work / "figures" / "flowchart.tex").write_text(FLOWCHART_BODY.lstrip())
    light_figures(work / "figures")
    for cmd in (["pdflatex"], ["bibtex"], ["pdflatex"], ["pdflatex"]):
        arg = "main" if cmd[0] == "bibtex" else "main.tex"
        r = subprocess.run(cmd + (["-interaction=nonstopmode", "-halt-on-error"] if cmd[0] == "pdflatex" else []) + [arg],
                           cwd=work, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout[-3000:]); raise SystemExit(f"{cmd[0]} failed")
    log = (work / "main.log").read_text(errors="ignore")
    for bad in ("undefined", "Overfull"):
        hits = [l for l in log.splitlines() if bad in l]
        print(bad, len(hits), hits[:4])
    OUTDIR.mkdir(parents=True, exist_ok=True)
    shutil.copy(work / "main.pdf", OUTDIR / "thesis-template.pdf")
    previews(work)
    with zipfile.ZipFile(OUTDIR / "thesis-template.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in ["main.tex", "references.bib", "figures/flowchart.tex", "figures/lightcurve.png",
                  "figures/bls.png", "figures/mcmc.png"]:
            z.write(work / f, f"thesis-template/{f}")
    return work


if __name__ == "__main__":
    w = make()
    r = subprocess.run(["pdfinfo", "main.pdf"], cwd=w, capture_output=True, text=True)
    print(r.stdout)
