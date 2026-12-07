from common import *

TEMPLATE = r"""
\documentclass[a4paper,11pt]{article}

% ---------- layout ----------
\usepackage[margin=2cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage{titlesec}
\titlelabel{\thetitle.\quad}            % section numbers as "1.1."
\setlength{\columnsep}{0.8cm}

% ---------- maths, units, figures, tables ----------
\usepackage{amsmath, amssymb}
\usepackage[separate-uncertainty=true, per-mode=symbol]{siunitx}
\usepackage{graphicx}
\usepackage{subcaption}
\usepackage{booktabs}
\usepackage{float}
\usepackage[font=small, labelfont=bf]{caption}

% ---------- references ----------
\usepackage[style=numeric-comp, sorting=none, backend=biber]{biblatex}
\addbibresource{refs.bib}
\usepackage{xcolor}
\usepackage[colorlinks=true, linkcolor=blue!50!black, citecolor=blue!50!black,
            urlcolor=blue!50!black]{hyperref}
\usepackage[capitalise, noabbrev]{cleveref}   % "Figure 1", "Equation 2"
\creflabelformat{equation}{#2#1#3}            % no brackets: "Equation 2"

% ---------- appendix code ----------
\usepackage{pdfpages}                         % include the exported notebook

\begin{document}

% ---------- title page ----------
\begin{titlepage}
  \centering
  \vspace*{3cm}
  {\large UCD School of Physics\par}
  \vspace{0.4cm}
  {\large PHYC40600 Physics Astronomy and Space Lab II\par}
  \vspace{2cm}
  {\Huge\bfseries Surface Tension\par}
  \vspace{2cm}
  {\Large Joana C.C. Adão\par}
  \vfill
  {\large \today\par}
\end{titlepage}

% ---------- abstract + contents (roman numbering) ----------
\pagenumbering{roman}
\begin{abstract}
  What was measured, how, the key numbers with uncertainties,
  and how they compare with accepted values.
\end{abstract}
\tableofcontents
\clearpage

% ---------- body (two columns) ----------
\pagenumbering{arabic}
\twocolumn

\section{Introduction}
\subsection{Surface Tension}
\section{Methodology}
\section{Results}
\section{Analysis and Discussion}
\section{Conclusion}

\printbibliography

\onecolumn
\appendix
\section*{Appendix}
\addcontentsline{toc}{section}{Appendix}
\subsection*{Code}
\addcontentsline{toc}{subsection}{Code}
\includepdf[pages=-, scale=0.9, pagecommand={}]{code/LAB03_analysis.pdf}

\end{document}
"""


def build(collect=False):
    S = []

    S.append(("workflow", "Report structure", section("workflow", "Workflow", "Structure of a lab report",
        prose("A lab report in Overleaf usually has the same shape: a title page, an abstract and contents page, "
              "a two-column body, references, and the analysis notebook in an appendix. The section rules below "
              "reflect typical demonstrator feedback.")
        + '<div class="steps">'
          '<div class="step"><h4>Statement of intent</h4><p>Short, before the lab, built only from the supplied papers and manuals (at most one A4 page).</p></div>'
          '<div class="step"><h4>Introduction &amp; theory</h4><p>About 1–1.5 two-column pages: background and the formulas the analysis actually uses. No equipment.</p></div>'
          '<div class="step"><h4>Methodology</h4><p>Only what was physically done, in prose. No step-by-step lists, nothing repeated from Theory, no analysis.</p></div>'
          '<div class="step"><h4>Results</h4><p>Data, fits, tables, and every uncertainty calculation.</p></div>'
          '<div class="step"><h4>Analysis &amp; discussion</h4><p>Compare with literature, discuss systematics, suggest extensions.</p></div>'
          '<div class="step"><h4>Conclusion &amp; abstract</h4><p>Written last, once the numbers are final.</p></div>'
          '</div>'
        + callout("tip", "Writing order", "Results → Analysis → Methodology → Introduction → Conclusion → Abstract. "
                  "You only know which theory to include once you know which formulas the analysis used."))))

    S.append(("template", "Report template", section("template", "Template", "Report template",
        prose("A complete two-column report layout: centred title page, roman-numbered abstract and contents, "
              "two-column body with sections numbered <i>1.1.</i>, compressed numeric citations like [2–4], "
              "and \"Figure 1\" / \"Equation 2\" written out in full by <code>\\cref</code>.")
        + code(TEMPLATE, "latex", "main.tex")
        + table(["Package", "Why it's there"], [
            ["<code>geometry</code>", "Sensible 2 cm margins instead of LaTeX's wide defaults"],
            ["<code>titlesec</code>", "Section numbers formatted as \"1.1.\""],
            ["<code>amsmath, amssymb</code>", "<code>align</code>, <code>\\text</code>, <code>\\dfrac</code>, extra symbols"],
            ["<code>siunitx</code>", "Units and uncertainties typeset consistently: <code>\\qty{70.9(54)}{\\milli\\newton\\per\\metre}</code>"],
            ["<code>graphicx, subcaption, float</code>", "Figures, side-by-side subfigures, and <code>[H]</code> placement when needed"],
            ["<code>booktabs</code>", "Clean horizontal rules in tables"],
            ["<code>caption</code>", "Smaller caption text with a bold \"Figure 1:\" label"],
            ["<code>biblatex</code> (numeric-comp)", "Numbered references, ranges compressed: [2, 3, 4] → [2–4]"],
            ["<code>hyperref</code>", "Clickable references, citations and links (load near the end)"],
            ["<code>cleveref</code>", "<code>\\cref{fig:setup}</code> → \"Figure 3\". Load <b>after</b> hyperref"],
            ["<code>pdfpages</code>", "Drops the exported Jupyter notebook PDF into the appendix"],
        ])
        + callout("gotcha", "biber on Overleaf", "If citations show as bold keys like <b>[carr1954]</b>, check the backend "
                  "matches: <code>backend=biber</code> in the preamble. Overleaf normally runs biber automatically. "
                  "If not, Menu → Settings and recompile; references always need a second compile."))))

    S.append(("maths", "Maths", section("maths", "03 · Maths", "Typesetting maths",
        "<h3>Inline, display and numbered</h3>"
        + pair(r"""
            Surface tension $\sigma$ has units of N\,m$^{-1}$.

            \[ \omega^2 = gk + \frac{\sigma k^3}{\rho} \]   % unnumbered

            \begin{equation}
              \omega^2 = \frac{\sigma k^3}{\rho}
              \label{eq:kelvin}
            \end{equation}
            """, "<p>Surface tension \\(\\sigma\\) has units of N m\\(^{-1}\\).</p>"
                 "\\[\\omega^2 = gk + \\frac{\\sigma k^3}{\\rho}\\]"
                 "\\[\\omega^2 = \\frac{\\sigma k^3}{\\rho} \\qquad (2)\\]")
        + "<h3>Multi-line derivations</h3>"
        + pair(r"""
            \begin{align}
              \ln \omega &= \ln\!\left(\frac{\sigma k^3}{\rho}\right)^{1/2} \nonumber\\
                         &= \frac{3}{2}\ln k + \frac{1}{2}\ln\frac{\sigma}{\rho}
              \label{eq:loglog}
            \end{align}
            """, "\\[\\begin{aligned}\\ln \\omega &= \\ln\\!\\left(\\frac{\\sigma k^3}{\\rho}\\right)^{1/2} \\\\ "
                 "&= \\frac{3}{2}\\ln k + \\frac{1}{2}\\ln\\frac{\\sigma}{\\rho} \\qquad (3)\\end{aligned}\\]")
        + callout("tip", None, "<code>&amp;</code> marks the alignment point (usually just before =), <code>\\\\</code> "
                  "ends a line, <code>\\nonumber</code> hides a number on lines you never reference.")
        + "<h3>Cases, matrices, vectors</h3>"
        + pair(r"""
            \tanh(kD) \to
            \begin{cases}
              1   & kD \gg 1 \\
              kD  & kD \ll 1
            \end{cases}

            \hat{H} = \begin{pmatrix} E_0 & -A \\ -A & E_0 \end{pmatrix},
            \qquad \vec{\mu} = \gamma \vec{S}
            """, "\\[\\tanh(kD) \\to \\begin{cases} 1 & kD \\gg 1 \\\\ kD & kD \\ll 1 \\end{cases}\\]"
                 "\\[\\hat{H} = \\begin{pmatrix} E_0 & -A \\\\ -A & E_0 \\end{pmatrix}, \\qquad \\vec{\\mu} = \\gamma \\vec{S}\\]")
        + "<h3>Physics notation</h3>"
        + pair(r"""
            % preamble
            \newcommand{\dd}{\mathrm{d}}
            \newcommand{\bra}[1]{\langle #1 \rvert}
            \newcommand{\ket}[1]{\lvert #1 \rangle}

            % body
            \frac{\dd_i S}{\dd t} \propto \int_0^L \frac{1}{T^2}
              \left(\frac{\partial T}{\partial z}\right)^2 \dd z
            \quad
            \bra{\psi}\hat{H}\ket{\psi}
            \quad
            R^\rho{}_{\sigma\mu\nu}
            """, "\\[\\frac{\\mathrm{d}_i S}{\\mathrm{d} t} \\propto \\int_0^L \\frac{1}{T^2}\\left(\\frac{\\partial T}{\\partial z}\\right)^2 \\mathrm{d} z\\]"
                 "\\[\\langle\\psi\\rvert\\hat{H}\\lvert\\psi\\rangle \\qquad R^\\rho{}_{\\sigma\\mu\\nu}\\]")
        + "<h3>Quick reference</h3>"
        + table(["You want", "Write", "Notes"], [
            ["\\(\\frac{a}{b}\\), \\(\\dfrac{a}{b}\\), \\(\\tfrac12\\)", "<code>\\frac</code>, <code>\\dfrac</code>, <code>\\tfrac</code>", "<code>\\dfrac</code> forces full size inline or in matrices"],
            ["\\(\\left( \\frac{a}{b} \\right)\\)", "<code>\\left( ... \\right)</code>", "Brackets that grow to fit"],
            ["\\(x_{i+1}^{2}\\)", "<code>x_{i+1}^{2}</code>", "Braces for anything longer than one character"],
            ["\\(\\mathrm{d}x\\), \\(\\partial_z\\)", "<code>\\mathrm{d}x</code>, <code>\\partial_z</code>", "Upright d for derivatives"],
            ["\\(\\sum_{i=1}^{n}\\), \\(\\int_0^\\infty\\)", "<code>\\sum_{i=1}^{n}</code>, <code>\\int_0^\\infty</code>", ""],
            ["\\(\\approx\\ \\propto\\ \\sim\\ \\gg\\ \\ll\\ \\pm\\ \\times\\)", "<code>\\approx \\propto \\sim \\gg \\ll \\pm \\times</code>", ""],
            ["\\(\\vec{B}\\), \\(\\hat{n}\\), \\(\\mathbf{E}\\), \\(\\bar{V}\\)", "<code>\\vec{B} \\hat{n} \\mathbf{E} \\bar{V}</code>", ""],
            ["\\(T_{\\text{room}}\\)", "<code>T_{\\text{room}}</code>", "Words in subscripts upright, not italic"],
            ["\\(a\\,b\\;c\\quad d\\)", "<code>a\\,b\\;c\\quad d</code>", "Thin, medium and wide spaces"],
            ["\\(\\theta\\ \\phi\\ \\omega\\ \\Omega\\ \\lambda\\ \\mu\\ \\sigma\\ \\tau\\)", "<code>\\theta \\phi \\omega \\Omega \\lambda \\mu \\sigma \\tau</code>", "Capitalise for upper case"],
        ]))))

    S.append(("units", "Units & numbers", section("units", "04 · siunitx", "Units, numbers and uncertainties",
        pair(r"""
            $\sigma = \qty{70.9(54)}{\milli\newton\per\metre}$

            $T_1 = \qty{29.60 \pm 0.11}{\milli\second}$

            $\lambda = \qty{632.8}{\nano\metre}$, \qty{20}{\degreeCelsius}

            $\qtyrange{100}{280}{\hertz}$,  \num{5.96e7}

            \ang{90} pulse
            """, "<p>\\(\\sigma = 70.9 \\pm 5.4\\ \\mathrm{mN/m}\\)</p><p>\\(T_1 = 29.60 \\pm 0.11\\ \\mathrm{ms}\\)</p>"
                 "<p>\\(\\lambda = 632.8\\ \\mathrm{nm}\\), 20 °C</p><p>100 to 280 Hz, \\(5.96 \\times 10^{7}\\)</p><p>90° pulse</p>",
             title="with separate-uncertainty and per-mode=symbol")
        + table(["Command", "Use"], [
            ["<code>\\qty{value}{unit}</code>", "A number with a unit (siunitx v3; older versions use <code>\\SI</code>)"],
            ["<code>\\num{1.2e-3}</code>", "A number on its own, formatted as \\(1.2\\times10^{-3}\\)"],
            ["<code>\\unit{\\kilo\\gram\\per\\metre\\cubed}</code>", "A unit on its own, e.g. in a table header"],
            ["<code>\\qty{2.8216(264)}{\\per\\metre}</code>", "Uncertainty in brackets applies to the last digits"],
            ["<code>\\qtyrange</code>, <code>\\qtylist</code>", "Ranges and lists with the unit written once"],
        ])
        + callout("why", None, "siunitx puts a proper non-breaking thin space between number and unit, keeps units "
                  "upright, and stops \"mN/m\" being split across a line, all of which are easy to get wrong by hand."))))

    S.append(("figures", "Figures", section("figures", "05 · Figures", "Figures",
        code(r"""
            \begin{figure}[htbp]
              \centering
              \includegraphics[width=\columnwidth]{figures/omega_k3.pdf}
              \caption{$\omega^2\rho$ against $k^3$ for each liquid. The gradient gives $\sigma$.}
              \label{fig:omega_k3}
            \end{figure}
            """, "latex", "one column")
        + code(r"""
            \begin{figure*}[t]                     % * = spans both columns
              \centering
              \begin{subfigure}{0.48\textwidth}
                \includegraphics[width=\linewidth]{figures/setup.jpg}
                \caption{Apparatus.}
                \label{fig:setup}
              \end{subfigure}\hfill
              \begin{subfigure}{0.48\textwidth}
                \includegraphics[width=\linewidth]{figures/spots.jpg}
                \caption{Diffraction spots on the screen.}
                \label{fig:spots}
              \end{subfigure}
              \caption{Laser diffraction from capillary waves. Adapted from [3].}
              \label{fig:apparatus}
            \end{figure*}
            """, "latex", "full width with subfigures")
        + table(["Width", "Means"], [
            ["<code>\\columnwidth</code>", "Width of one column (use inside normal <code>figure</code> in a two-column document)"],
            ["<code>\\textwidth</code>", "Full page text width (use in <code>figure*</code>)"],
            ["<code>\\linewidth</code>", "Width of whatever box you're in (use inside subfigures)"],
        ])
        + callout("gotcha", "Label after caption", "<code>\\label</code> must come <b>after</b> <code>\\caption</code>, or "
                  "references point to the section number instead of the figure.")
        + callout("tip", "Placement", "<code>[htbp]</code> lets LaTeX choose: here, top, bottom, page. "
                  "<code>figure*</code> in two-column mode can only go at the top of a page (<code>[t]</code>), usually "
                  "the page after it's defined. If a figure keeps drifting to the end, it's probably too tall for a column."))))

    S.append(("tables", "Tables", section("tables", "06 · Tables", "Tables",
        code(r"""
            \begin{table}[htbp]
              \centering
              \caption{Relaxation times from each method.}   % table captions go ABOVE
              \label{tab:relaxation}
              \begin{tabular}{l S[table-format=2.2(2)] S[table-format=2.2(2)]}
                \toprule
                Sample & {$T_1$ (\unit{\milli\second})} & {$T_2$ (\unit{\milli\second})} \\
                \midrule
                Light mineral oil & 29.60(11) & 19.73(13) \\
                Heavy mineral oil & 29.93(8)  & 19.09(8)  \\
                Glycerin          & 38.75(13) & 42.01(19) \\
                \bottomrule
              \end{tabular}
            \end{table}
            """, "latex", "booktabs + siunitx S columns")
        + code(r"""
            % wide table across both columns, shrunk to fit if needed
            \begin{table*}[t]
              \centering
              \caption{Surface tension results.}
              \resizebox{\textwidth}{!}{%
              \begin{tabular}{lcccc}
                \toprule
                \multicolumn{1}{c}{Liquid} & $\rho$ (\unit{\kilo\gram\per\metre\cubed}) &
                  $\sigma$ (\unit{\milli\newton\per\metre}) & Gradient & Expected \\
                \midrule
                Deionised water & 997 & \num{70.9(54)} & \num{1.65(2)} & 1.5 \\
                \bottomrule
              \end{tabular}}
            \end{table*}
            """, "latex", "wide tables")
        + callout("tip", None, "Headers in an <code>S</code> column must be wrapped in braces <code>{...}</code> or "
                  "siunitx tries to read them as numbers.")
        + callout("tip", "From pandas", "<code>df.to_latex(index=False, float_format='%.2f')</code> writes the "
                  "tabular for you; see the Python page."))))

    S.append(("refs", "Cross-references", section("refs", "07 · References", "Cross-references and citations",
        "<h3>Referring to your own figures and equations</h3>"
        + pair(r"""
            Substituting into \cref{eq:grating} and using
            $k = 2\pi/\lambda_s$ gives \cref{eq:k}.
            The setup is shown in \cref{fig:setup,fig:spots}.
            """, "<p>Substituting into Equation 4 and using \\(k = 2\\pi/\\lambda_s\\) gives Equation 5. "
                 "The setup is shown in Figures 1 and 2.</p>")
        + "<h3>Citations</h3>"
        + pair(r"""
            Optical methods drive capillary waves of known
            frequency on the liquid \cite{weisbuch1979, miller1976, behroozi2010}.
            """, "<p>Optical methods drive capillary waves of known frequency on the liquid [2–4].</p>",
             title="numeric-comp compresses consecutive numbers")
        + code(r"""
            @article{carr1954,
              author  = {Carr, H. Y. and Purcell, E. M.},
              title   = {Effects of Diffusion on Free Precession in Nuclear Magnetic Resonance Experiments},
              journal = {Physical Review},
              volume  = {94}, number = {3}, pages = {630--638},
              year    = {1954},
              doi     = {10.1103/PhysRev.94.630}
            }

            @book{hecht,
              author    = {Hecht, Eugene},
              title     = {Optics},
              edition   = {5},
              publisher = {Pearson},
              year      = {2017}
            }

            @manual{teachspin,
              title        = {Pulsed/{CW} {NMR} Spectrometer {PS2-A} Instruction Manual},
              organization = {TeachSpin, Inc.},
              address      = {Buffalo, NY}
            }

            @online{crc_density,
              title   = {Density of aqueous solutions},
              url     = {https://...},
              urldate = {2026-11-01}
            }
            """, "latex", "refs.bib: the four most common entry types")
        + callout("tip", "Getting BibTeX quickly", "Google Scholar → the quote icon (\") → BibTeX. For a DOI, "
                  "doi.org can return BibTeX too. Always check capital letters in titles: wrap names in braces "
                  "<code>{NMR}</code> so they aren't lower-cased."))))

    S.append(("code", "Code in reports", section("code", "08 · Appendix", "Putting code in a report",
        "<h3>Option 1: the whole notebook as a PDF</h3>"
        + prose("The simplest route: export the notebook from Jupyter or VS Code (File → Save and Export As → PDF, "
                "or <code>jupyter nbconvert --to pdf NMR.ipynb</code>), upload it to Overleaf, and include it.")
        + code(r"""
            \usepackage{pdfpages}
            ...
            \includepdf[pages=-, scale=0.9, pagecommand={}]{code/NMR.pdf}
            """, "latex", "pdfpages")
        + "<h3>Option 2: a script with syntax colouring</h3>"
        + prose("For a .py script, typeset it with syntax colouring:")
        + code(r"""
            \usepackage{listings}
            \lstset{
              language=Python,
              basicstyle=\ttfamily\scriptsize,
              numbers=left, numberstyle=\tiny\color{gray},
              keywordstyle=\color{blue!60!black}\bfseries,
              commentstyle=\color{gray}\itshape,
              stringstyle=\color{teal},
              breaklines=true, frame=single, columns=fullflexible
            }
            ...
            \lstinputlisting{code/diffraction.py}
            """, "latex", "listings")
        + callout("gotcha", "Spaced-out code", "Copying code from a <code>listings</code> PDF gives text like "
                  "<code>np . sqrt ( x )</code> because of the default fixed-width columns. Add "
                  "<code>columns=fullflexible</code> so it copies cleanly, or use <code>minted</code> (needs "
                  "<code>-shell-escape</code>, which Overleaf supports)."))))

    S.append(("twocol", "Two-column tips", section("twocol", "09 · Layout", "Surviving two columns",
        table(["Problem", "Fix"], [
            ["Equation too long for a column", "Break it with <code>align</code> or <code>multline</code>, or put it in a <code>figure*</code>-style <code>\\begin{strip}</code> (package <code>cuted</code>)"],
            ["Figure too small to read", "Use <code>figure*</code> with <code>\\textwidth</code>, or remake it with larger fonts"],
            ["Table too wide", "<code>table*</code>, abbreviate headers, or <code>\\resizebox{\\columnwidth}{!}{...}</code>"],
            ["Last page has one long column and one short", "<code>\\usepackage{balance}</code> and <code>\\balance</code> before the bibliography"],
            ["Abstract should span the page", "Put it on its own page before <code>\\twocolumn</code> (as in the template)"],
            ["Bad line breaks around units", "Use <code>\\qty</code>, or a non-breaking space <code>~</code>: <code>Figure~1</code>"],
        ]))))

    S.append(("errors", "Common errors", section("errors", "10 · Debugging", "Common errors and what they mean",
        table(["Message", "Usual cause", "Fix"], [
            ["Missing $ inserted", "Maths symbol (<code>_</code>, <code>^</code>, <code>\\alpha</code>) outside maths mode", "Wrap in <code>$...$</code>; write file names as <code>\\_</code>"],
            ["Undefined control sequence", "Typo in a command, or package not loaded", "Check spelling; add the package (e.g. <code>\\qty</code> needs siunitx v3)"],
            ["Misplaced alignment tab character &amp;", "A literal &amp; in text", "Write <code>\\&amp;</code> (e.g. \"Space \\&amp; Lab\")"],
            ["Overfull \\hbox", "A line or figure is wider than the column", "Usually harmless; fix with a narrower figure or a manual break"],
            ["Citation 'x' undefined / [?]", "Bibliography not built yet, or key typo", "Recompile; check the key; check backend=biber"],
            ["File not found", "Wrong path or case (Overleaf is case-sensitive)", "<code>figures/T1.pdf</code> ≠ <code>Figures/t1.pdf</code>"],
            ["Too many unprocessed floats", "Many figures queued without enough text between them", "<code>\\clearpage</code> to flush them, or fewer figures per page"],
            ["Text after % disappears", "<code>%</code> starts a comment", "Write <code>\\%</code> for a percent sign: <code>2.5\\%</code>"],
        ]))))

    lsn = [
        snippet("Statement of intent skeleton", ["report"], "One page, single column.",
                code(r"""
                    \documentclass[a4paper,11pt]{article}
                    \usepackage[margin=2cm]{geometry}
                    \usepackage{amsmath}
                    \usepackage[style=numeric-comp]{biblatex}
                    \addbibresource{refs.bib}
                    \begin{document}
                    \section*{Statement of Intent: Muon Lifetime}
                    \textbf{Aim.} ...\par
                    \textbf{Method.} ...\par
                    \textbf{Analysis.} ...\par
                    \printbibliography
                    \end{document}
                    """, "latex")),
        snippet("Equation with a 'where' line", ["maths"], "Define every symbol right after the equation.",
                code(r"""
                    \begin{equation}
                      k = \frac{\pi h d}{\lambda (h^2 + l^2)}
                      \label{eq:k}
                    \end{equation}
                    where $h$ is the height of the zeroth-order spot above the liquid, $l$ the horizontal
                    distance to the screen, $d$ the separation of the $\pm1$ spots and $\lambda$ the laser wavelength.
                    """, "latex")),
        snippet("Side-by-side figure and table", ["figures", "tables"], "Two minipages in one float.",
                code(r"""
                    \begin{figure}[htbp]
                      \begin{minipage}{0.48\columnwidth}
                        \includegraphics[width=\linewidth]{figures/a.pdf}
                      \end{minipage}\hfill
                      \begin{minipage}{0.48\columnwidth}
                        \small
                        \begin{tabular}{lc} \toprule A & 1 \\ B & 2 \\ \bottomrule \end{tabular}
                      \end{minipage}
                      \caption{...}
                    \end{figure}
                    """, "latex")),
        snippet("Colour-coded notes for drafts", ["report"], "Margin to-dos while writing.",
                code(r"""
                    \usepackage[colorinlistoftodos]{todonotes}
                    \todo{check units}             % margin note
                    \todo[inline]{add uncertainty} % inline box
                    \listoftodos                   % list of all of them
                    """, "latex")),
        snippet("Number equations by section", ["maths"], "Gives (2.1), (2.2) … in long documents.",
                code(r"""
                    \numberwithin{equation}{section}   % needs amsmath
                    """, "latex")),
        snippet("Hyperlinked DOI and URL", ["references"], "Inline links in the text.",
                code(r"""
                    \href{https://doi.org/10.1103/PhysRev.94.630}{Carr and Purcell (1954)}
                    \url{https://pubchem.ncbi.nlm.nih.gov}
                    """, "latex")),
        snippet("Chemical and nuclear notation", ["maths"], "Isotopes and reactions.",
                code(r"""
                    \usepackage[version=4]{mhchem}
                    \ce{^{137}Cs}, \ce{NaI(Tl)}, \ce{H2O}
                    $^{137}_{\phantom{1}55}\mathrm{Cs}$
                    """, "latex")),
        snippet("Landscape page for a big table", ["tables"], "Rotate one page only.",
                code(r"""
                    \usepackage{pdflscape}
                    \begin{landscape}
                      \begin{table} ... \end{table}
                    \end{landscape}
                    """, "latex")),
    ]
    S.append(("library", "Snippet library", section("library", "11 · Library", "Snippet library",
        prose("Smaller bits worth keeping. Search or filter by tag.") + library(lsn))))

    S.append(("workshop", "Workshop", section("workshop", "12 · Teaching", "Scientific Writing with LaTeX workshop",
        prose("A UCD Physics Society workshop: an Overleaf-based introduction with a live walkthrough of a "
              "lab report, a quiz, and anonymous questions at the end. A master reference document with "
              "more detail than the slides lives in the society's shared drive, alongside report templates in colour "
              "and black-and-white, in one- and two-column layouts.")
        + callout("tip", "If you came from the workshop", "Start with the template above, change the title and module, "
                  "and delete the sections you don't need. Everything else on this page is there for when you get stuck."))))

    if collect:
        return S
    return doc_page("latex.html", "LaTeX · Joana's Physics Notebook", "latex.html",
                    "LaTeX · Overleaf", "Writing physics in <em>LaTeX</em>",
                    "How I write lab reports in LaTeX: my full report template, the maths I typeset most, units with "
                    "uncertainties, figures and tables in two columns, references, putting code in the appendix, and "
                    "fixes for the errors that come up every time.", S)


if __name__ == "__main__":
    build()
