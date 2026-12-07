"""Flowcharts for the project pages, drawn twice from one description:
   as SVG for the website and as TikZ source for the LaTeX report.
   Run this file directly to compile the TikZ versions with pdflatex as a check."""
import html, re, subprocess, pathlib

CW, RH, M = 215, 104, 20            # SVG: column width, row height, margin (px)
XS, YS = 4.7, 2.3                   # TikZ: column and row spacing (cm)
SIZE = {"process": (178, 52), "out": (178, 52), "term": (178, 46), "data": (178, 56), "decision": (172, 86)}

TEXMAP = [("BJD_TDB", r"BJD$_\mathrm{TDB}$"), ("HJD_UTC", r"HJD$_\mathrm{UTC}$"), ("T_c", "$T_c$"), ("Q′★", r"$Q'_\star$"),
          ("ΔBIC", r"$\Delta$BIC"), ("χ²", r"$\chi^2$"), ("±", r"$\pm$"), ("σ", r"$\sigma$"), ("β", r"$\beta$"),
          ("→", r"$\to$"), ("Σ", r"$\Sigma$"), ("÷", r"$\div$"), ("×", r"$\times$"), ("≥", r"$\geq$"), (" & ", r" \& "), ("dP/dt", r"$\dot P$"), ("−", "--"), (" > ", " $>$ "), (" < ", " $<$ ")]


def subs(s):
    """Subscripts for the SVG text (T_c, BJD_TDB, HJD_UTC)."""
    return re.sub(r"(T|BJD|HJD)_(c|TDB|UTC)", r'\1<tspan baseline-shift="sub" font-size="0.72em">\2</tspan>', s)


def tex(s):
    for a, b in TEXMAP:
        s = s.replace(a, b)
    s = re.sub(r"k = (\d)", r"$k=\1$", s)
    s = re.sub(r'"([^"]*)"', r"``\1''", s)
    return s


class Chart:
    def __init__(self, name, cols, rows):
        self.name, self.cols, self.rows, self.nodes, self.edges = name, cols, rows, {}, []

    def node(self, nid, kind, x, y, text, texlines=None):
        self.nodes[nid] = dict(kind=kind, x=x, y=y, lines=text.split("|"), tex=texlines)
        return self

    def edge(self, a, aa, b, ba, label="", route="--"):
        self.edges.append((a, aa, b, ba, label, route))
        return self

    # ---------- SVG
    def _c(self, n):
        return M + (n["x"] + 0.5) * CW, M + (n["y"] + 0.5) * RH

    def _anchor(self, nid, side):
        n = self.nodes[nid]; cx, cy = self._c(n); w, h = SIZE[n["kind"]]
        return {"north": (cx, cy - h / 2), "south": (cx, cy + h / 2), "east": (cx + w / 2, cy), "west": (cx - w / 2, cy)}[side]

    def svg(self):
        W, H = M * 2 + self.cols * CW, M * 2 + self.rows * RH
        out = [f'<svg class="flow" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{html.escape(self.name)}" xmlns="http://www.w3.org/2000/svg">',
               '<defs><marker id="ah-' + self.slug() + '" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
               '<path d="M0,0 L10,5 L0,10 z" class="fl-ah"/></marker></defs>']
        for a, aa, b, ba, label, route in self.edges:
            (x1, y1), (x2, y2) = self._anchor(a, aa), self._anchor(b, ba)
            if route == "-|": pts = [(x1, y1), (x2, y1), (x2, y2)]
            elif route == "|-": pts = [(x1, y1), (x1, y2), (x2, y2)]
            else: pts = [(x1, y1), (x2, y2)]
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            out.append(f'<path d="{d}" class="fl-edge" marker-end="url(#ah-{self.slug()})"/>')
            if label:
                (px, py), (qx, qy) = pts[0], pts[1]
                lx, ly = px + (qx - px) * 0.35, py + (qy - py) * 0.35
                dx, dy = (0, -6) if abs(qx - px) > abs(qy - py) else (8, 4)
                anchor = "middle" if dx == 0 else "start"
                out.append(f'<text x="{lx + dx:.1f}" y="{ly + dy:.1f}" class="fl-lab" text-anchor="{anchor}">{html.escape(label)}</text>')
        for nid, n in self.nodes.items():
            cx, cy = self._c(n); w, h = SIZE[n["kind"]]; k = n["kind"]
            if k == "decision":
                shape = f'<polygon points="{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}" class="fl-{k}"/>'
            elif k == "data":
                s = 10
                shape = f'<polygon points="{cx - w / 2 + s},{cy - h / 2} {cx + w / 2},{cy - h / 2} {cx + w / 2 - s},{cy + h / 2} {cx - w / 2},{cy + h / 2}" class="fl-{k}"/>'
            else:
                r = 22 if k == "term" else 9
                shape = f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{r}" class="fl-{k}"/>'
            lines = n["lines"]; lh = 14.5; y0 = cy - (len(lines) - 1) * lh / 2 + 4.5
            txt = "".join(f'<text x="{cx}" y="{y0 + i * lh:.1f}" class="fl-t{" fl-b" if i == 0 else ""}" text-anchor="middle">{subs(html.escape(t))}</text>' for i, t in enumerate(lines))
            out.append(f'<g>{shape}{txt}</g>')
        out.append("</svg>")
        return "".join(out)

    def slug(self):
        return re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")[:24]

    # ---------- TikZ
    def tikz(self):
        L = [r"% Requires: \usepackage{tikz}", r"% \usetikzlibrary{positioning, arrows.meta, shapes.geometric, calc}",
             r"\begin{tikzpicture}[",
             r"  base/.style={draw, thick, align=center, font=\small, text width=3.6cm, minimum height=1.0cm, inner sep=3pt,",
             r"    execute at begin node={\hyphenpenalty=10000\exhyphenpenalty=10000}},",
             r"  process/.style={base, rounded corners=3pt, fill=blue!6},",
             r"  result/.style={base, rounded corners=3pt, fill=green!14},",
             r"  term/.style={base, rounded corners=10pt, fill=gray!12},",
             r"  data/.style={base, trapezium, trapezium left angle=75, trapezium right angle=105, trapezium stretches=true, fill=orange!10, text width=3.2cm},",
             r"  decision/.style={base, diamond, aspect=2.2, fill=yellow!14, text width=2.7cm, inner sep=0pt, font=\footnotesize},",
             r"  arrow/.style={-{Stealth[length=2.4mm]}, thick},",
             r"  lab/.style={font=\footnotesize, inner sep=2pt}",
             r"]"]
        for nid, n in self.nodes.items():
            body = n["tex"] if n["tex"] else r" \\ ".join(tex(t) for t in n["lines"])
            first, *rest = body.split(r" \\ ")
            body = r"\textbf{" + first + "}" + ("".join(r" \\ " + r for r in rest))
            L.append(f"\\node[{'result' if n['kind'] == 'out' else n['kind']}] ({nid}) at ({n['x'] * XS:.2f},{-n['y'] * YS:.2f}) {{{body}}};")
        for a, aa, b, ba, label, route in self.edges:
            lab = ""
            if label:
                pos = "above" if route != "|-" and aa in ("east", "west") else "right"
                lab = f" node[lab, pos=0.3, {pos}] {{{tex(label)}}}"
            if route == "--":
                L.append(f"\\draw[arrow] ({a}.{aa}) --{lab} ({b}.{ba});")
            else:
                L.append(f"\\draw[arrow] ({a}.{aa}) {route}{lab} ({b}.{ba});")
        L.append(r"\end{tikzpicture}")
        return "\n".join(L)


def reduction():
    c = Chart("Reduction pipeline", 4, 3)
    c.node("raw", "data", 0, 0, "Raw frames|science + bias, dark, flat")
    c.node("mast", "process", 1, 0, "Master calibrations|ccdproc")
    c.node("cal", "process", 2, 0, "Calibrate frames|(raw − bias − dark) / flat")
    c.node("cen", "process", 3, 0, "Align & centroid|photutils · Gaia DR3 stars")
    c.node("ap", "process", 3, 1, "Aperture photometry|several radii, sky annulus")
    c.node("ens", "process", 2, 1, "Ensemble differential|target ÷ Σ comparisons")
    c.node("time", "process", 1, 1, "UTC → BJD_TDB|astropy.time, site + target")
    c.node("norm", "process", 0, 1, "Clean & normalise|σ-clip, out-of-transit median")
    c.node("lc", "data", 0, 2, "Light curve|BJD_TDB, flux, σ, covariates")
    c.node("fit", "process", 1, 2, "Transit fit|batman × airmass baseline")
    c.node("mc", "process", 2, 2, "Posterior + red noise|emcee · inflate errors by β")
    c.node("tc", "out", 3, 2, "Mid-transit time|T_c ± σ (BJD_TDB)")
    for a, b in [("raw", "mast"), ("mast", "cal"), ("cal", "cen")]: c.edge(a, "east", b, "west")
    c.edge("cen", "south", "ap", "north")
    for a, b in [("ap", "ens"), ("ens", "time"), ("time", "norm")]: c.edge(a, "west", b, "east")
    c.edge("norm", "south", "lc", "north")
    for a, b in [("lc", "fit"), ("fit", "mc"), ("mc", "tc")]: c.edge(a, "east", b, "west")
    return c


def oc():
    c = Chart("O−C model comparison", 3, 7)
    c.node("new", "data", 0, 0, "New mid-time(s)|2027 transits, T_c ± σ")
    c.node("arc", "data", 2, 0, "Archive mid-times|Yee 2020 · Biswas 2026|ETD · ExoClock · TESS refit")
    c.node("conv", "process", 1, 1, "Put all on BJD_TDB|(ETD is often HJD_UTC)")
    c.node("tab", "data", 1, 2, "Timing table|epoch E, T_c, σ, source")
    c.node("lin", "process", 0, 3, "Linear ephemeris|k = 2")
    c.node("dec", "process", 1, 3, "Orbital decay|k = 3 (quadratic)")
    c.node("aps", "process", 2, 3, "Apsidal precession|k = 5")
    c.node("bic", "process", 1, 4, "χ² fit + emcee|BIC = χ² + k ln n", r"\textbf{$\chi^2$ fit + emcee} \\ BIC $=\chi^2+k\ln n$")
    c.node("q", "decision", 1, 5, "Decay preferred?|ΔBIC > 10")
    c.node("yes", "out", 2, 5, "dP/dt and Q′★|\"consistent with decay\"")
    c.node("no", "process", 0, 5, "Linear or apsidal|limit on dP/dt")
    c.node("spin", "term", 1, 6, "Spin-up cross-check|Lopes & do Nascimento 2026")
    c.edge("new", "south", "conv", "west", route="|-")
    c.edge("arc", "south", "conv", "east", route="|-")
    c.edge("conv", "south", "tab", "north")
    for m in ("lin", "dec", "aps"): c.edge("tab", "south", m, "north")
    for m in ("lin", "dec", "aps"): c.edge(m, "south", "bic", "north")
    c.edge("bic", "south", "q", "north")
    c.edge("q", "east", "yes", "west", "yes")
    c.edge("q", "west", "no", "east", "no")
    c.edge("yes", "south", "spin", "east", route="|-")
    c.edge("no", "south", "spin", "west", route="|-")
    return c


def nightly():
    c = Chart("Nightly decision tree", 4, 6)
    c.node("start", "term", 1, 0, "Start of night|mid-March 2027 (assumed)")
    c.node("sky", "decision", 1, 1, "Clear enough|to observe?")
    c.node("wait", "process", 0, 1, "Calibrations|re-check hourly")
    c.node("full", "decision", 1, 2, "Full WASP-12b|transit tonight?")
    c.node("part", "decision", 1, 3, "WASP-12b partial?|8, 11, 20 Mar")
    c.node("back", "decision", 1, 4, "Backup with a|full transit?")
    c.node("arch", "process", 1, 5, "No transit tonight|archival pipeline work")
    c.node("o1", "process", 2, 2, "Observe WASP-12b|9 or 21 Mar")
    c.node("o2", "process", 2, 3, "Observe the partial|tighter duration prior")
    c.node("o3", "process", 2, 4, "Observe backup|XO-3b · TrES-3b · WASP-43b")
    c.node("ql", "decision", 3, 3, "Quick look:|expected depth?")
    c.node("flag", "process", 3, 2, "Flag the night|repeat on a spare night")
    c.node("keep", "out", 3, 4, "Keep · back up raw data|→ reduction pipeline")
    c.edge("start", "south", "sky", "north")
    c.edge("sky", "west", "wait", "east", "no")
    c.edge("sky", "south", "full", "north", "yes")
    c.edge("full", "east", "o1", "west", "yes")
    c.edge("full", "south", "part", "north", "no")
    c.edge("part", "east", "o2", "west", "yes")
    c.edge("part", "south", "back", "north", "no")
    c.edge("back", "east", "o3", "west", "yes")
    c.edge("back", "south", "arch", "north", "no")
    for o in ("o1", "o2", "o3"): c.edge(o, "east", "ql", "west")
    c.edge("ql", "north", "flag", "south", "no")
    c.edge("ql", "south", "keep", "north", "yes")
    return c


CHARTS = {"reduction": reduction, "oc": oc, "nightly": nightly}

if __name__ == "__main__":
    d = pathlib.Path("/tmp/tikzcheck"); d.mkdir(exist_ok=True)
    for name, f in CHARTS.items():
        doc = ("\\documentclass[tikz,border=6pt]{standalone}\n\\usetikzlibrary{positioning,arrows.meta,shapes.geometric,calc}\n"
               "\\begin{document}\n" + f().tikz() + "\n\\end{document}\n")
        (d / f"{name}.tex").write_text(doc)
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", f"{name}.tex"], cwd=d, capture_output=True, text=True)
        errs = [l for l in r.stdout.splitlines() if l.startswith("!")]
        print(name, "OK" if r.returncode == 0 and not errs else "FAILED", errs[:3])
        subprocess.run(["pdftoppm", "-png", "-r", "70", "-singlefile", f"{name}.pdf", name], cwd=d)
        (d / f"{name}.svg").write_text(f().svg())
