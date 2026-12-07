"""Shared helpers: content building blocks, the page registry, and the page template
(sidebar + artwork banner). Pages register themselves; render_all() writes them."""
import html, textwrap
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site"

GROUPS = [  # id, label (order = sidebar order)
    ("home", "Home"), ("dissertation", "Dissertation"), ("python", "Python"), ("libraries", "Python libraries"),
    ("latex", "LaTeX"), ("animation", "Animation"), ("medical", "Medical physics"),
]
GROUP_OF_FILE = {"index.html": "home", "latex.html": "latex", "python.html": "python"}

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700&family=Figtree:ital,wght@0,400;0,500;0,600;1,400&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">')

MATHJAX = """<script>
window.MathJax = {
  tex: { inlineMath: [["\\\\(", "\\\\)"]], displayMath: [["\\\\[", "\\\\]"], ["$$", "$$"]], tags: "none" },
  options: { skipHtmlTags: ["script", "noscript", "style", "textarea", "pre", "code"] },
  chtml: { scale: 0.98 }
};
</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-mml-chtml.js"></script>"""

PRISM = """<script>window.Prism = window.Prism || {}; window.Prism.manual = true;</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/prism.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-latex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-python.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-bash.min.js"></script>"""

LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true"><defs><radialGradient id="pl" cx="35%" cy="35%" r="70%">'
        '<stop offset="0" stop-color="#ffe2a8"/><stop offset=".55" stop-color="#f5c56b"/><stop offset="1" stop-color="#8a5a1c"/>'
        '</radialGradient></defs><ellipse cx="20" cy="21" rx="18" ry="5.2" fill="none" stroke="#b18cff" stroke-width="1.6" '
        'opacity=".55" transform="rotate(-16 20 21)"/><circle cx="20" cy="20" r="10" fill="url(#pl)"/>'
        '<path d="M3.2 25.6 A18 5.2 -16 0 0 36.8 15.4" fill="none" stroke="#b18cff" stroke-width="1.6" transform="rotate(0)"/>'
        '<circle cx="33" cy="8" r="1.3" fill="#e8ecf8"/><circle cx="6" cy="9" r=".9" fill="#e8ecf8" opacity=".7"/></svg>')

ICONS = {
    "tip": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.1V17h6v-.2c0-.8.4-1.6 1-2.1A7 7 0 0 0 12 2z"/></svg>',
    "gotcha": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0zM12 9v4M12 17h.01"/></svg>',
    "mine": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg>',
    "why": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/></svg>',
}
SEARCH_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
CHEV = '<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 6 6 6-6 6"/></svg>'
MENU_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
THUMB = '<link rel="artifact-thumbnail" href="thumb.png">'
LANG_NAME = {"python": "Python", "latex": "LaTeX", "bash": "Terminal", "text": "Output", "bibtex": "BibTeX"}


# ============================================================ building blocks
def esc(s):
    return html.escape(s, quote=False)


def dd(s):
    return textwrap.dedent(s).strip("\n")


def code(src, lang="python", title=None):
    """A code window with filename bar, line numbers and a copy button. `src` is plain text."""
    src = dd(src)
    n = src.count("\n") + 1
    gutter = "\n".join(str(i) for i in range(1, n + 1))
    fname = esc(title) if title else LANG_NAME.get(lang, lang)
    return (f'<figure class="code" data-lang="{lang}"><div class="code-bar"><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>'
            f'<span class="fname">{fname}</span><span class="lang">{LANG_NAME.get(lang, lang)}</span>'
            f'<button class="copy" type="button">Copy</button></div><div class="code-body">'
            f'<pre class="gutter" aria-hidden="true">{gutter}</pre>'
            f'<pre class="src"><code class="language-{lang}">{esc(src)}</code></pre></div></figure>')


def output(name, title="Output"):
    """The printed output of an example script, saved by make_extra.py."""
    p = Path(__file__).resolve().parent / "outputs" / f"{name}.txt"
    text = p.read_text().rstrip() if p.exists() else "(run make_extra.py to generate)"
    return code(text, "text", title)


def needs(pkgs):
    """A note for code that needs packages this site's examples weren't run with."""
    return callout("why", "Run this on your Mac", f"This block uses <code>{pkgs}</code>, so it wasn't run to make this page. "
                   f"Install once in Terminal with <code>pip install {pkgs}</code>. The runnable from-scratch version "
                   "next to it shows what the library does under the hood.")


def pair(src, rendered, lang="latex", title=None):
    """LaTeX source next to how it renders."""
    return (f'<div class="pair">{code(src, lang, title)}'
            f'<div class="out"><span class="lbl">Renders as</span>{rendered}</div></div>')


def callout(kind, title, body):
    labels = {"tip": "Tip", "gotcha": "Gotcha", "mine": "Note", "why": "Why it works"}
    t = title or labels[kind]
    return (f'<div class="callout {kind}"><span class="ic">{ICONS[kind]}</span><span class="t">{esc(t)}</span>'
            f'<div>{body}</div></div>')


def prose(*paras):
    return '<div class="prose">' + "".join(p if p.lstrip().startswith("<") else f"<p>{p}</p>" for p in paras) + "</div>"


def table(head, rows, num_cols=()):
    th = "".join(f"<th>{h}</th>" for h in head)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(
            f'<td class="num">{c}</td>' if i in num_cols else f"<td>{c}</td>" for i, c in enumerate(r)) + "</tr>"
    return f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def fig(src, caption, alt, dark=False):
    return f'<figure class="fig"><img src="{src}" alt="{esc(alt)}" loading="lazy"><figcaption>{caption}</figcaption></figure>'


def section(sid, eyebrow, title, body):
    return (f'<section class="s" id="{sid}"><header><span class="eyebrow">{eyebrow}</span>'
            f'<h2>{title}</h2></header>{body}</section>')


def snippet(title, tags, desc, body):
    return (f'<div class="snip" data-tags="{" ".join(tags)}"><div class="meta"><h3 style="margin:0">{esc(title)}</h3>'
            f'<span class="tags">{" ".join("#" + t for t in tags)}</span></div>'
            f'<p class="muted small">{desc}</p>{body}</div>')


def library(snips):
    return ('<div class="lib"><div class="libbar"><label class="search">' + SEARCH_ICON +
            '<input type="search" placeholder="Search snippets" aria-label="Search snippets" autocomplete="off"></label>'
            '<div class="filters" role="group" aria-label="Filter by tag"></div></div>'
            + "".join(snips) + '<div class="empty" hidden></div></div>')


# ============================================================ page registry
PAGES = []


def register(file, group, title, eyebrow, h1, lede, sections=(), nav=None, after="", art=None,
             body=None, extra_banner="", maths=True):
    """Add a page. `sections` = [(id, short title, html)]. `body` replaces the standard banner+content."""
    PAGES.append(dict(file=file, group=group, title=title, eyebrow=eyebrow, h1=h1, lede=lede,
                      sections=list(sections), nav=nav or h1, after=after, art=art or group,
                      body=body, extra_banner=extra_banner, maths=maths))


def doc_page(filename, title, active, eyebrow, h1, lede, sections, nav=None):
    """Compatibility wrapper used by the LaTeX, Python and Notes pages."""
    register(filename, GROUP_OF_FILE.get(filename, "home"), title, eyebrow, h1, lede, sections, nav=nav)


def strip_tags(s):
    import re
    return re.sub("<[^>]+>", "", s).replace("&amp;", "&")


def sidebar(cur):
    out = []
    for gid, label in GROUPS:
        pages = [p for p in PAGES if p["group"] == gid]
        if not pages:
            continue
        current_group = cur["group"] == gid
        if len(pages) == 1:
            p = pages[0]
            is_cur = p is cur
            head = (f'<a class="g-head" href="{p["file"]}"' + (' aria-current="page"' if is_cur else '')
                    + f'><span class="dot"></span>{label}</a>')
            sub = ""
            if is_cur and p["sections"]:
                sub = '<ul class="sub">' + "".join(f'<li><a href="#{sid}">{t}</a></li>' for sid, t, _ in p["sections"]) + "</ul>"
            out.append(f'<div class="g{" current" if current_group else ""}" style="--g: var(--c-{gid})">{head}{sub}</div>')
        else:
            items, prev_sub = [], None
            for p in pages:
                if p.get("subgroup") and p["subgroup"] != prev_sub:
                    items.append(f'<li class="subhead">{p["subgroup"]}</li>')
                    prev_sub = p["subgroup"]
                is_cur = p is cur
                sub = ""
                if is_cur and p["sections"]:
                    sub = '<ul class="sub">' + "".join(f'<li><a href="#{sid}">{t}</a></li>' for sid, t, _ in p["sections"]) + "</ul>"
                items.append(f'<li><a href="{p["file"]}"' + (' aria-current="page"' if is_cur else '') + f'>{p["nav"]}</a>{sub}</li>')
            out.append(f'<details class="g{" current" if current_group else ""}" style="--g: var(--c-{gid})"'
                       + (" open" if current_group else "") + f'><summary class="g-head"><span class="dot"></span>{label}'
                       f'<span class="count">{len(pages)}</span>{CHEV}</summary><ul>' + "".join(items) + "</ul></details>")
    return ('<aside class="sidebar" id="sidebar" aria-label="Site navigation">'
            f'<a class="brand" href="index.html">{LOGO}<span><b>Joana Adão</b><small>Physics notebook</small></span></a>'
            f'<label class="jump">{SEARCH_ICON}<input type="search" placeholder="Jump to…  ( / )" aria-label="Jump to a page or section" autocomplete="off"></label>'
            '<nav class="side-nav">' + "".join(out) + '</nav>'
            '<div class="side-foot">Physics with Astronomy &amp; Space Science · UCD</div></aside><div class="scrim"></div>')


def render(p):
    gid = p["group"]
    label = dict(GROUPS)[gid]
    mobile = (f'<header class="mobilebar"><button type="button" aria-controls="sidebar" aria-expanded="false">{MENU_ICON}Menu</button>'
              + (f'<span class="t">Joana Adão <i>·</i> Physics notebook</span></header>' if gid == "home"
                 else f'<span class="t">{label} <i>·</i> {strip_tags(p["nav"])}</span></header>'))
    if p["body"] is not None:
        main = p["body"]
    else:
        banner = (f'<header class="banner"><img src="assets/art/{p["art"]}.jpg" alt="" loading="eager">'
                  f'<div class="wrap"><span class="eyebrow">{p["eyebrow"]}</span><h1>{p["h1"]}</h1>'
                  f'<p class="lede">{p["lede"]}</p>{p["extra_banner"]}</div></header>')
        main = (banner + '<div class="wrap"><article class="content">'
                + "".join(h for _, _, h in p["sections"]) + p["after"] + '</article></div>')
    footer = ('<footer class="site"><div class="wrap"><span>Joana Adão · Physics with Astronomy &amp; Space Science, UCD</span>'
              '<span>Artwork drawn with Python &amp; SVG · updated December 2026</span></div></footer>')
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["title"])}</title>
<meta name="theme-color" content="#060a19">
{THUMB if p["file"] == "index.html" else ""}
{FONTS}
<link rel="stylesheet" href="assets/style.css">
</head>
<body data-sec="{gid}">
{sidebar(p)}
<div class="main">
{mobile}
{main}
{footer}
</div>
{PRISM}
<script src="assets/site.js"></script>
{MATHJAX if p["maths"] else ""}
</body>
</html>
"""
    (OUT / p["file"]).write_text(doc)


def render_all():
    OUT.mkdir(parents=True, exist_ok=True)
    for p in PAGES:
        render(p)
    return [p["file"] for p in PAGES]
