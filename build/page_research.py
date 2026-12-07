"""Research & writing: finding papers, literature reviews, Zotero/BibTeX/Overleaf, dissertation template."""
from common import *
import thesis_template as T

G = "research"
PAGES_ = [("research-papers.html", "Finding & reading papers"), ("research-litreview.html", "Literature review"),
          ("research-zotero.html", "Zotero → BibTeX → Overleaf"), ("research-thesis.html", "Dissertation template")]


def nav(i):
    prev = PAGES_[i - 1] if i > 0 else None
    nxt = PAGES_[i + 1] if i + 1 < len(PAGES_) else None
    h = '<div class="pager">'
    if prev:
        h += f'<a href="{prev[0]}"><span class="k">← Previous</span>{prev[1]}</a>'
    if nxt:
        h += f'<a class="next" href="{nxt[0]}"><span class="k">Next →</span>{nxt[1]}</a>'
    return h + "</div>"


# ---------------------------------------------------------------- papers
def papers():
    S = []
    S.append(("where", "Where to search", section("where", "Sources", "Where to search",
        table(["Tool", "Best for", "Notes"], [
            ["<b>NASA ADS</b> (ui.adsabs.harvard.edu)", "Everything in astronomy and astrophysics", "Citation counts, reference lists, BibTeX export, full text links. The main tool."],
            ["<b>arXiv</b> astro-ph.EP", "New preprints (exoplanets: Earth &amp; Planetary)", "New papers every weekday; often months before journal publication"],
            ["<b>Google Scholar</b>", "Physics outside astronomy (e.g. medical physics)", "Broad but noisy; check the published version"],
            ["<b>UCD Library</b>", "Paywalled journals and books", "Sign in through the library for full text"],
        ])
        + callout("tip", "Preprint vs published", "An arXiv preprint may differ from the refereed version. On ADS, a paper's "
                  "record links both; cite the published version once it exists."))))

    S.append(("ads", "ADS search syntax", section("ads", "NASA ADS", "Searching ADS like a pro", prose(
        "ADS understands fielded searches. Combine them with spaces (AND) or <code>OR</code>:")
        + table(["Search", "Finds"], [
            ['<code>abs:"phase curve" abs:"TESS"</code>', "Both phrases in the title, abstract or keywords"],
            ['<code>author:"^Shporer, A"</code>', "Papers where Shporer is <i>first</i> author (the <code>^</code>)"],
            ["<code>year:2018-2026</code>", "A year range (TESS launched in 2018)"],
            ["<code>property:refereed</code>", "Only peer-reviewed papers"],
            ["<code>collection:astronomy</code>", "Restrict to the astronomy collection"],
            ["<code>bibstem:AJ</code>", "Only one journal (AJ, ApJ, MNRAS, A&amp;A …)"],
            ['<code>citations(abs:"WASP-18b")</code>', "Papers that cite the papers matching the inner search"],
            ["<code>references(bibcode:…)</code>", "The reference list of a paper"],
        ])
        + code('abs:"phase curve" abs:("TESS" OR "Kepler") abs:"hot Jupiter" year:2015-2026 property:refereed',
               "text", "ADS search · a good first query")
        + callout("mine", "My routine", "Sort the first query by citation count to find the key papers, then by date to find "
                  "the newest. Open the most-cited review, and use its reference list (and <code>citations()</code> on it) to "
                  "map out the field."))))

    S.append(("reading", "Reading a paper", section("reading", "Method", "Reading a paper in three passes", prose(
        "You don't need to read every paper fully. A three-pass approach (after S. Keshav's <i>How to Read a Paper</i>) "
        "saves a lot of time:")
        + '<div class="steps">'
          '<div class="step"><h4>Skim (10 min)</h4><p>Title, abstract, introduction\'s last paragraph, headings, figures, conclusions. Decide: relevant or not?</p></div>'
          '<div class="step"><h4>Read (1 hour)</h4><p>Read properly but skip derivations. Study every figure and table: axes, units, error bars. Note references to follow up.</p></div>'
          '<div class="step"><h4>Rebuild (only key papers)</h4><p>Work through the method as if you were doing it. Could you reproduce their main figure? This is where you learn the technique.</p></div>'
          '</div>'
        + callout("tip", "Read the figures first", "In observational papers the figures carry the result. If you can explain the "
                  "main figure to someone, you've understood the paper."))))

    S.append(("notes", "Notes template", section("notes", "Keep track", "A reading-notes template", prose(
        "One short note per paper, written straight after reading, makes the literature review far easier. Keep them in "
        "Zotero (as a note on the item) or in one text file:")
        + code("""
            Citation key: shporer2019            (matches the .bib)
            Question:     What did they want to find out?
            Data:         Which mission, targets, sectors, cadence?
            Method:       Detrending? Model? Fitting (MCMC, least squares)?
            Results:      Key numbers WITH uncertainties
            Limitations:  What they say could be wrong, and what I think
            Use for me:   Method to copy? Value to compare with? Figure to cite?
            Quote/fig:    Page + figure number of anything I want to cite precisely
            """, "text", "paper-notes.txt")
        + callout("gotcha", "Write it in your own words", "Notes copied from the abstract end up copied into the review. "
                  "Summarising in your own words now avoids accidental plagiarism later."))))

    S.append(("alerts", "Staying up to date", section("alerts", "Alerts", "Staying up to date", prose(
        "Check the arXiv <b>astro-ph.EP</b> new listing once or twice a week, and set up email alerts in ADS (<i>myADS</i>) "
        "for queries like <code>abs:\"phase curve\"</code> or for papers citing the key review. Five minutes a week is "
        "enough to catch anything that changes the story before you submit."))))

    register("research-papers.html", G, "Finding & reading papers · Joana's Physics Notebook", "Research & writing · papers",
             "Finding &amp; <em>reading</em> papers",
             "Searching NASA ADS and arXiv efficiently, reading papers in three passes, and keeping notes that make the literature review easy.",
             S, nav="Finding & reading papers", after=nav(0))


# ---------------------------------------------------------------- lit review
LIT_TABLE = r'''
\begin{table}[htbp]
  \centering
  \small
  \caption{Published TESS phase-curve measurements. Values are placeholders.}
  \label{tab:literature}
  \begin{tabular}{l l l l}
    \toprule
    Planet   & Data          & Eclipse depth (ppm) & Reference \\
    \midrule
    Planet A & TESS S2--3    & $340 \pm 20$        & \citet{key2019} \\
    Planet B & Kepler Q1--17 & $120 \pm 10$        & \citet{key2015} \\
    \bottomrule
  \end{tabular}
\end{table}
'''


def litreview():
    S = []
    S.append(("purpose", "What it's for", section("purpose", "Purpose", "What a literature review is (and isn't)", prose(
        "A literature review is <b>not</b> a list of paper summaries. It's an argument: here's what we know, here's how we "
        "know it, here's where the methods or results disagree, and here's the gap my project addresses.")
        + table(["Summary (avoid)", "Synthesis (aim for)"], [
            ["Organised paper by paper", "Organised by idea or question"],
            ["\"Smith (2019) found X. Jones (2020) found Y.\"", "\"Several studies find X [1–3], but Y when Z is included [4].\""],
            ["Describes", "Compares, evaluates and connects"],
            ["Ends with the last paper", "Ends with the open question your project tackles"],
        ]))))

    S.append(("structure", "Structure", section("structure", "Shape", "A funnel structure", prose(
        "Start broad and narrow down to your project. For tidally locked planets and photometry, one possible outline:")
        + '<div class="timeline">'
          '<div class="tl"><span class="when">Broad</span><h4>Close-in exoplanets</h4><p>Hot Jupiters and short-period rocky planets; how they were found; why they are the best laboratories for atmospheres.</p></div>'
          '<div class="tl"><span class="when">Theory</span><h4>Tidal locking and atmospheric circulation</h4><p>Synchronisation timescales; day–night contrasts; equatorial super-rotation and hot-spot offsets.</p></div>'
          '<div class="tl"><span class="when">Observations</span><h4>Photometric phase curves</h4><p>From CoRoT and Kepler to TESS: what has been measured (eclipse depths, albedos, offsets, night-side fluxes).</p></div>'
          '<div class="tl"><span class="when">Methods</span><h4>How it\'s done</h4><p>Detrending choices, transit/eclipse models, MCMC; where methods differ and why it matters.</p></div>'
          '<div class="tl"><span class="when">Narrow</span><h4>The gap</h4><p>What\'s still uncertain or unmeasured, and how my project contributes.</p></div>'
          '</div>')))

    S.append(("paragraph", "Writing a paragraph", section("paragraph", "Craft", "Building a synthesis paragraph", prose(
        "Each paragraph makes one point: a <b>claim</b>, the <b>evidence</b> from several sources, any <b>tension</b> between "
        "them, and <b>why it matters</b> for your project. For example:")
        + '<div class="callout why"><span class="ic">' + ICONS["why"] + '</span><span class="t">Example</span><div>'
          '<i>Infrared phase curves of hot Jupiters usually peak before secondary eclipse, consistent with heat carried eastward '
          'by an equatorial jet [refs]. A few optical phase curves instead peak after eclipse, which has been attributed to '
          'reflective clouds on the cooler western side, as for Kepler-7b [ref]. Because TESS observes in the red-optical, '
          'its phase curves may mix both effects, so the offset alone cannot distinguish them; this motivates fitting the '
          'reflected and thermal components together in this work.</i></div></div>'
        + prose("Claim → evidence (several sources) → tension → what it means for the project.")
        + callout("tip", "Topic sentences test", "Read only the first sentence of each paragraph in order. If that reads as a "
                  "coherent argument, the review is well structured."))))

    S.append(("matrix", "Comparison table", section("matrix", "Tool", "A synthesis matrix", prose(
        "While reading, fill in one row per paper. Patterns (and disagreements) jump out, and a cut-down version often "
        "becomes a table in the review itself:")
        + table(["Paper", "Target(s)", "Data", "Method", "Key result", "Relevance"], [
            ["key2019", "…", "TESS S2–3", "Polynomial detrending + MCMC", "Eclipse depth, offset", "Compare my value"],
            ["key2015", "…", "Kepler", "…", "…", "Method to follow"],
        ])
        + code(LIT_TABLE, "latex", "literature_table.tex")
        + callout("mine", "Where I keep it", "A spreadsheet is easiest while reading (sortable, filterable). Convert only the "
                  "columns that matter into LaTeX at the end."))))

    S.append(("checklist", "Checklist", section("checklist", "Before handing in", "Checklist",
        table(["Check", "Why"], [
            ["Every paragraph makes a point about the field, not about one paper", "Synthesis, not summary"],
            ["Key numbers come with uncertainties and the data they came from", "Lets the reader compare like with like"],
            ["Recent work (last 2–3 years) is included", "Shows the review is current"],
            ["Review articles are cited for background, original papers for specific results", "Credit goes to the right place"],
            ["The final section states the gap clearly", "It sets up the rest of the dissertation"],
            ["All citations resolve (no <code>[?]</code> in the PDF)", "BibTeX keys match the .bib file"],
            ["Paraphrased material is still cited", "Paraphrasing without citing is plagiarism"],
        ]))))

    register("research-litreview.html", G, "Literature review · Joana's Physics Notebook", "Research & writing · literature review",
             "Writing the <em>literature review</em>",
             "How to turn a pile of papers into an argument: structure, synthesis paragraphs, a comparison matrix and a final checklist.",
             S, nav="Literature review", after=nav(1))


# ---------------------------------------------------------------- zotero
ADS_BIB = r'''
@ARTICLE{2011ApJ...729...54C,
       author = {{Cowan}, Nicolas B. and {Agol}, Eric},
        title = "{The Statistics of Albedo and Heat Recirculation on Hot Exoplanets}",
      journal = {\apj},
         year = 2011,
       volume = {729},
       number = {1},
          eid = {54},
        pages = {54},
          doi = {10.1088/0004-637X/729/1/54},
       adsurl = {https://ui.adsabs.harvard.edu/abs/2011ApJ...729...54C},
}
'''

CITE_DEMO = r'''
\usepackage[numbers,sort&compress]{natbib}   % in the preamble
...
Hot Jupiters are expected to be tidally locked \citep{cowan2011}.
\citet{cowan2011} derived day and night temperatures.
Several studies \citep{shporer2017, winn2010, cowan2011} ...
...
\bibliographystyle{unsrtnat}    % numbered in order of first citation
\bibliography{references}       % references.bib, without the extension
'''


def zotero():
    S = []
    S.append(("why", "The workflow", section("why", "Overview", "Why a reference manager", prose(
        "Typing references by hand is slow and error-prone. The workflow below collects papers with one click, keeps a "
        "<code>.bib</code> file up to date automatically, and lets LaTeX format the bibliography.")
        + '<div class="steps">'
          '<div class="step"><h4>Collect</h4><p>Zotero + its browser connector save a paper (and its PDF) from ADS, arXiv or a journal page.</p></div>'
          '<div class="step"><h4>Export</h4><p>Better BibTeX writes a <code>references.bib</code> that updates itself whenever the Zotero collection changes.</p></div>'
          '<div class="step"><h4>Cite</h4><p>Upload the .bib to Overleaf (or keep it next to <code>main.tex</code>) and use <code>\\citep{key}</code>.</p></div>'
          '</div>')))

    S.append(("zotero", "Set up Zotero", section("zotero", "Step 1", "Set up Zotero",
        table(["Do", "How"], [
            ["Install Zotero", "Download from zotero.org (free) and make a free account so your library syncs"],
            ["Install the Zotero Connector", "Browser extension from the same site; click it on any paper page to save it"],
            ["Install Better BibTeX", "Download the latest <code>.xpi</code> from its GitHub releases page, then in Zotero: Tools → Plugins (Add-ons) → gear icon → Install from file"],
            ["Make a collection", "e.g. <i>Dissertation</i>, with sub-collections per chapter if you like"],
        ])
        + callout("tip", "Citation keys", "Better BibTeX generates stable keys such as <code>cowan2011</code> (author + year "
                  "style; you can change the pattern in its settings). Stable keys mean your <code>\\cite</code> commands never "
                  "break when the library changes."))))

    S.append(("export", "Auto-export", section("export", "Step 2", "Export a .bib that keeps itself updated", prose(
        "Right-click the collection → <b>Export Collection…</b> → format <b>Better BibTeX</b> → tick <b>Keep updated</b> → "
        "save as <code>references.bib</code> in your dissertation folder. From then on, every paper you add to that "
        "collection appears in the file automatically.")
        + callout("gotcha", "Capital letters in titles", "BibTeX styles may lower-case titles, turning \"TESS\" into \"Tess\". "
                  "Protect words with braces in the title: <code>{TESS}</code>. Better BibTeX and ADS both do this for you in "
                  "most cases."))))

    S.append(("ads-bib", "BibTeX from ADS", section("ads-bib", "Alternative", "BibTeX straight from ADS", prose(
        "On any ADS abstract page, <b>Export → BibTeX</b> gives a ready entry (you can also select many results and export "
        "them all at once). ADS entries use journal <i>macros</i>:")
        + code(ADS_BIB, "bibtex", "references.bib · an ADS entry")
        + callout("gotcha", "Undefined control sequence \\apj", "<code>\\apj</code>, <code>\\mnras</code>, <code>\\aap</code> "
                  "and friends are defined in the AAS and MNRAS LaTeX classes but not in a normal report. Either define them "
                  "in the preamble (the <a href=\"research-thesis.html\">dissertation template</a> already does), or change "
                  "the journal name format in ADS's export settings to full names or abbreviations.")
        + callout("tip", "Rename the key", "ADS keys are bibcodes like <code>2011ApJ...729...54C</code>. They work, but "
                  "<code>cowan2011</code> is easier to type. Rename it in the .bib (or let Zotero/Better BibTeX handle it)."))))

    S.append(("overleaf", "Overleaf", section("overleaf", "Step 3", "Getting it into Overleaf", prose(
        "In your Overleaf project: <b>Upload</b> (the arrow icon above the file list) → choose <code>references.bib</code>. "
        "When you add papers, upload it again and replace the old one.")
        + callout("why", "Linking Zotero directly", "Overleaf can link to a Zotero library so the .bib refreshes with one click, "
                  "but that has been a feature of paid plans. If your account doesn't have it, re-uploading the file is the "
                  "free route and works fine.")
        + callout("tip", "Working locally instead", "If you write in VS Code or TeXShop on the Mac, keep the Better BibTeX "
                  "export in the same folder as <code>main.tex</code>, and the bibliography is always current."))))

    S.append(("cite", "Citing", section("cite", "Step 4", "Citing with natbib",
        code(CITE_DEMO, "latex", "main.tex")
        + table(["Command", "Numbered style gives", "Author–year style gives"], [
            ["<code>\\citep{cowan2011}</code>", "[4]", "(Cowan &amp; Agol 2011)"],
            ["<code>\\citet{cowan2011}</code>", "Cowan and Agol [4]", "Cowan &amp; Agol (2011)"],
            ["<code>\\citep[see][]{cowan2011}</code>", "[see 4]", "(see Cowan &amp; Agol 2011)"],
            ["<code>\\citep{a,b,c}</code>", "[2–4] (with <code>sort&amp;compress</code>)", "(A 2001; B 2002; C 2003)"],
        ])
        + callout("tip", "Switching to author–year", "Astronomy journals use author–year. Change the package line to "
                  "<code>\\usepackage[authoryear]{natbib}</code> and the style to <code>plainnat</code>; nothing else "
                  "changes. Check which your module handbook asks for.")
        + callout("gotcha", "Citations show as [?]", "Run the full cycle: pdflatex → bibtex → pdflatex → pdflatex (Overleaf "
                  "does this). If one stays as [?], the key in <code>\\cite{}</code> doesn't exactly match the .bib, or the "
                  ".bib has a syntax error (check the log for the first BibTeX error)."))))

    register("research-zotero.html", G, "Zotero, BibTeX & Overleaf · Joana's Physics Notebook", "Research & writing · references",
             "Zotero → BibTeX → <em>Overleaf</em>",
             "Collect papers with one click, keep a .bib file updated automatically, and cite them with natbib.",
             S, nav="Zotero → BibTeX → Overleaf", after=nav(2))


# ---------------------------------------------------------------- thesis template
def thesis():
    S = []
    S.append(("download", "Download", section("download", "Template", "A ready-to-use dissertation template", prose(
        "A complete LaTeX project for the dissertation: title page, abstract, contents, chapters with an example equation, "
        "figure, table, subfigures and the TikZ flowchart, and a bibliography from ADS-style BibTeX. It compiles as it is.")
        + fig("assets/research/thesis_pages.png", "Pages 1, 8, 10 and 15 of the compiled template: title page, a theory chapter with an equation and figure, the method flowchart, and the bibliography.",
              "Four pages of the compiled dissertation template")
        + '<div class="chips" style="margin-top:6px">'
          '<a class="chip sec" href="assets/research/thesis-template.zip" download>Download the project (.zip)</a>'
          '<a class="chip sec" href="assets/research/thesis-template.pdf">View the compiled PDF</a></div>'
        + callout("tip", "Open it in Overleaf", "Overleaf → <b>New Project</b> → <b>Upload Project</b> → choose the .zip. "
                  "It compiles straight away. Then change the title page and start replacing text."))))

    S.append(("files", "What's inside", section("files", "Files", "What's inside",
        table(["File", "What it is"], [
            ["<code>main.tex</code>", "The whole document: preamble, front matter, chapters, bibliography, appendix"],
            ["<code>references.bib</code>", "BibTeX entries (in the format ADS exports)"],
            ["<code>figures/flowchart.tex</code>", "The TikZ processing flowchart, included with <code>\\input</code>"],
            ["<code>figures/*.png</code>", "Example figures: matplotlib's default style, which prints better than the dark site style"],
        ])
        + callout("mine", "Making figures for print", "The figures on this website use a dark style. For the dissertation, "
                  "use matplotlib's default style (or call <code>plt.rcdefaults()</code> at the top of the notebook) and save as "
                  "PDF for sharp vector graphics: <code>fig.savefig('lightcurve.pdf')</code>."))))

    S.append(("main", "main.tex", section("main", "Source", "main.tex",
        code(T.MAIN_TEX, "latex", "main.tex"))))

    S.append(("bib", "references.bib", section("bib", "Source", "references.bib and the flowchart",
        code(T.BIB, "bibtex", "references.bib")
        + code(T.FLOWCHART_BODY, "latex", "figures/flowchart.tex")
        + callout("gotcha", "Check every reference", "These entries are there to show the format. Before submitting, export "
                  "each one fresh from ADS so the details (pages, DOI, author list) are exactly right."))))

    S.append(("tips", "Writing tips", section("tips", "Habits", "Habits that save time",
        table(["Habit", "Why"], [
            ["One sentence per line in the .tex", "Easier to find things, and Overleaf's history shows exactly what changed"],
            ["Labels with prefixes: <code>fig:</code>, <code>tab:</code>, <code>eq:</code>, <code>ch:</code>", "You always know what a label points to"],
            ["<code>\\cref{fig:flowchart}</code> instead of <code>Figure~\\ref{…}</code>", "cleveref writes \"Figure 4.1\" (or \"Figures 4.2a and 4.2b\") for you"],
            ["Macros for repeated symbols (<code>\\Rp</code>, <code>\\Tday</code>)", "Change notation once, everywhere"],
            ["<code>siunitx</code> for numbers and units", "Consistent spacing: <code>\\SI{120}{\\second}</code>, <code>\\num{203.6 +- 3.4}</code>"],
            ["Write the abstract and introduction last", "You only know what you're introducing once the results exist"],
        ])
        + prose("More LaTeX on the <a href=\"latex.html\">LaTeX page</a>; the flowchart is explained on the "
                "<a href=\"diss-data-review.html#flowchart\">data review page</a>."))))

    register("research-thesis.html", G, "Dissertation template · Joana's Physics Notebook", "Research & writing · LaTeX template",
             "The dissertation <em>template</em>",
             "A complete, compiling LaTeX project for the dissertation, ready to upload to Overleaf.",
             S, nav="Dissertation template", after=nav(3))


def build():
    papers(); litreview(); zotero(); thesis()
