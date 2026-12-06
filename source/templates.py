"""HTML templates for covers, part pages, TOC, finder and index."""
import html
import math
import random
import re

PART_COLORS = {
    "I": ("#12324a", "#e9a23b"), "II": ("#1d3b33", "#9fd3a8"), "III": ("#1f4d33", "#a8e0b5"),
    "IV": ("#5a3b0e", "#f6c56b"), "V": ("#4a1622", "#f19aa5"), "VI": ("#25275e", "#b9bcff"),
    "VII": ("#2b2b2b", "#e9a23b"),
}


def esc(s):
    return html.escape(s, quote=False)


# ------------------------------------------------------------------ cover art
def cover_art(w=504, h=720, seed=7, back=False):
    """Feasible region, integer lattice, objective isolines, optimum glow."""
    random.seed(seed)
    s = []
    P_ = "b" if back else "f"
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}pt" height="{h}pt" viewBox="0 0 {w} {h}">')
    s.append(f"""<defs>
<linearGradient id="{P_}bg" x1="0" y1="0" x2="0.35" y2="1">
 <stop offset="0" stop-color="#0a1a2a"/><stop offset="0.55" stop-color="#0f2840"/><stop offset="1" stop-color="#143656"/></linearGradient>
<linearGradient id="{P_}feas" x1="0" y1="1" x2="1" y2="0">
 <stop offset="0" stop-color="#2bb3a3" stop-opacity="0.10"/><stop offset="1" stop-color="#2bb3a3" stop-opacity="0.42"/></linearGradient>
<radialGradient id="{P_}glow"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.95"/>
 <stop offset="0.35" stop-color="#e9a23b" stop-opacity="0.45"/><stop offset="1" stop-color="#e9a23b" stop-opacity="0"/></radialGradient>
<radialGradient id="{P_}vign" cx="0.5" cy="0.62" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/>
 <stop offset="1" stop-color="#000" stop-opacity="0.45"/></radialGradient>
<linearGradient id="{P_}bk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1a2a" stop-opacity="0.92"/><stop offset="0.62" stop-color="#0a1a2a" stop-opacity="0.80"/><stop offset="1" stop-color="#0a1a2a" stop-opacity="0.15"/></linearGradient>
</defs>""")
    s.append(f'<rect width="{w}" height="{h}" fill="url(#{P_}bg)"/>')
    # coordinate system for the art
    ox, oy = (70, 632) if not back else (90, 700)      # origin
    u = 25 if not back else 24                                      # unit length
    # lattice of integer points
    for i in range(0, 15):
        for j in range(0, 19):
            x, y = ox + i * u, oy - j * u
            if x > w - 10 or y < 20:
                continue
            s.append(f'<circle cx="{x}" cy="{y}" r="1.1" fill="#9ec3dd" fill-opacity="0.22"/>')
    # axes
    s.append(f'<line x1="{ox}" y1="{oy}" x2="{w-24}" y2="{oy}" stroke="#9ec3dd" stroke-opacity="0.45" stroke-width="0.8"/>')
    s.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{30}" stroke="#9ec3dd" stroke-opacity="0.45" stroke-width="0.8"/>')
    # feasible polygon (in lattice units)
    poly = [(0, 0), (11, 0), (12, 3), (10.5, 7), (7, 10), (2, 11), (0, 9)]
    P = lambda a, b: (ox + a * u, oy - b * u)
    pts = " ".join(f"{P(a,b)[0]:.1f},{P(a,b)[1]:.1f}" for a, b in poly)
    # constraint lines extended (faint dashed)
    for (a1, b1), (a2, b2) in zip(poly[1:], poly[2:] + poly[:1]):
        dx, dy = a2 - a1, b2 - b1
        L = math.hypot(dx, dy) or 1
        ex1 = (a1 - dx / L * 6, b1 - dy / L * 6)
        ex2 = (a2 + dx / L * 6, b2 + dy / L * 6)
        x1, y1 = P(*ex1); x2, y2 = P(*ex2)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#7fd6c9" '
                 f'stroke-opacity="0.22" stroke-width="0.7" stroke-dasharray="3 4"/>')
    s.append(f'<polygon points="{pts}" fill="url(#{P_}feas)" stroke="#7fd6c9" stroke-opacity="0.85" stroke-width="1.3"/>')
    # integer points inside polygon highlighted
    def inside(x, y):
        c = False
        n = len(poly)
        for k in range(n):
            (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % n]
            if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1):
                c = not c
        return c
    for i in range(0, 13):
        for j in range(0, 12):
            if inside(i + 1e-6, j + 1e-6) or (i == 0 and j <= 9) or (j == 0 and i <= 11):
                x, y = P(i, j)
                s.append(f'<circle cx="{x}" cy="{y}" r="1.9" fill="#d8f3ee" fill-opacity="0.75"/>')
    # objective isolines  3x + 4y = c ; perpendicular direction (3,4)
    opt = (7, 10)
    cbest = 3 * opt[0] + 4 * opt[1]
    for k, c in enumerate([12, 22, 32, 42, 52, cbest]):
        # points where 3x+4y=c, x from -2 to 16
        xa, xb = 2.5, 15
        ya, yb = (c - 3 * xa) / 4, (c - 3 * xb) / 4
        x1, y1 = P(xa, ya); x2, y2 = P(xb, yb)
        op = 0.18 + 0.12 * k
        sw = 0.8 if c != cbest else 1.6
        col = "#e9a23b"
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" '
                 f'stroke-opacity="{min(op,0.95):.2f}" stroke-width="{sw}"/>')
    # simplex path
    path = [(0, 0), (11, 0), (12, 3), (10.5, 7), (7, 10)]
    d = " ".join(("M" if i == 0 else "L") + f"{P(a,b)[0]:.1f},{P(a,b)[1]:.1f}" for i, (a, b) in enumerate(path))
    s.append(f'<path d="{d}" fill="none" stroke="#ffd27a" stroke-width="1.6" stroke-dasharray="1 5" '
             f'stroke-linecap="round" stroke-opacity="0.9"/>')
    for a, b in path[:-1]:
        x, y = P(a, b)
        s.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#0f2840" stroke="#ffd27a" stroke-width="1.2"/>')
    # optimum glow
    x, y = P(*opt)
    s.append(f'<circle cx="{x}" cy="{y}" r="46" fill="url(#{P_}glow)"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="#ffe2a3" stroke="#fff6dd" stroke-width="1.2"/>')
    # gradient arrow (direction of improvement)
    gx, gy = P(2.0, 2.5)
    gx2, gy2 = P(2.0 + 1.8, 2.5 + 2.4)
    s.append(f'<line x1="{gx}" y1="{gy}" x2="{gx2:.1f}" y2="{gy2:.1f}" stroke="#e9a23b" stroke-width="1.3"/>')
    s.append(f'<polygon points="{gx2:.1f},{gy2:.1f} {gx2-7:.1f},{gy2+2.5:.1f} {gx2-2.5:.1f},{gy2+7:.1f}" fill="#e9a23b"/>')
    if not back:
        s.append(f'<text x="{x+12}" y="{y-10}" font-family="Fraunces" font-style="italic" font-size="15" fill="#ffe2a3">x*</text>')
        s.append(f'<text x="{gx2+6:.1f}" y="{gy2-2:.1f}" font-family="JetBrains Mono" font-size="8.5" fill="#e9a23b" fill-opacity="0.9">∇ c·x</text>')
    s.append(f'<rect width="{w}" height="{h}" fill="url(#{P_}vign)"/>')
    if back:
        s.append(f'<rect width="{w}" height="{h}" fill="url(#{P_}bk)"/>')
    s.append("</svg>")
    return "".join(s)


def cover_front(B):
    return f"""
<section class="cover front-cover">
  <div class="cover-art">{cover_art()}</div>
  <div class="cover-top">
    <div class="cover-kicker">A Field Guide &amp; Reference</div>
    <div class="cover-title">PuLP</div>
    <div class="cover-sub">Linear &amp; Integer Optimization<br/>in Python</div>
    <div class="cover-rule"></div>
    <div class="cover-tag">Concepts · Every Syntax Explained · 40 Line-by-Line Models<br/>for Research, Assignments &amp; Practice</div>
    <div class="cover-badge">Covers PuLP 4.x <span>· with notes for 2.x / 3.x code</span></div>
  </div>
  <div class="cover-author">{esc(B['author']).upper()}</div>
</section>"""


def cover_back(B):
    return f"""
<section class="cover back-cover">
  <div class="cover-art">{cover_art(seed=3, back=True)}</div>
  <div class="bc-inner">
    <div class="bc-quote">“Write the model on paper. Then let PuLP write it for the solver.”</div>
    <p class="bc-blurb">You are in the middle of an assignment or a research experiment. You know what you want to optimize,
    but you cannot remember how to create a dictionary of binary variables, why your model says
    <i>Infeasible</i>, or how a big-M constraint is written. This book is meant to sit open beside your editor for exactly those moments.</p>
    <div class="bc-cols">
      <div>
        <div class="bc-h">Inside</div>
        <ul>
          <li>Optimization concepts in plain language</li>
          <li>Every PuLP class, function and argument, explained</li>
          <li>10 easy, 10 medium and 10 hard end-to-end problems</li>
          <li>10 models drawn from recent research papers</li>
          <li>Every line of code explained beside it</li>
          <li>Real solver output, a cheat sheet and a glossary</li>
        </ul>
      </div>
      <div class="bc-code"><pre><span class="k">import</span> pulp
prob = pulp.LpProblem(<span class="s">"plan"</span>, pulp.LpMaximize)
x = prob.add_variable(<span class="s">"x"</span>, lowBound=<span class="m">0</span>)
y = prob.add_variable(<span class="s">"y"</span>, lowBound=<span class="m">0</span>)
prob += <span class="m">3</span>*x + <span class="m">4</span>*y
prob += x + <span class="m">2</span>*y &lt;= <span class="m">14</span>
stats = prob.solve()
<span class="nb">print</span>(stats.status_str)</pre></div>
    </div>
    <div class="bc-author"><b>{esc(B['author'])}</b> is an industrial and production engineer and a Research Assistant at the
    Computational Intelligence and Operations Laboratory, working on machine learning and LLMs in supply chains,
    manufacturing and healthcare.</div>
  </div>
  <div class="bc-foot">Python · Operations Research · Data Science</div>
</section>"""


# ------------------------------------------------------------------ part pages
def part_page(chap, chapters):
    num = chap["number"]
    bg, acc = PART_COLORS.get(num, ("#12324a", "#e9a23b"))
    items = []
    started = False
    for c in chapters:
        if c is chap:
            started = True
            continue
        if not started:
            continue
        if c["kind"] in ("part", "back", "backcover", "syntaxindex"):
            break
        if c["kind"] in ("chapter", "examples"):
            lab = f'Chapter {c["number"]}' if c.get("number") else ""
            items.append(f'<li><a href="#{c["id"]}"><span class="pl-num">{lab}</span>'
                         f'<span class="pl-t">{esc(c["title"])}</span></a></li>')
    return f"""
<section class="part-page part-{num}" id="{chap['id']}" style="--pbg:{bg};--pacc:{acc}">
  <div class="part-kicker">Part {num}</div>
  <h1 class="part-title">{esc(chap['title'])}</h1>
  <div class="part-rule"></div>
  <p class="part-desc">{chap.get('desc','')}</p>
  <ul class="part-list">{''.join(items)}</ul>
  <div class="part-big">{num}</div>
</section>"""


def chapter_open(chap):
    num = chap.get("number")
    kicker = chap.get("kicker") or (f"Chapter {num}" if num else "")
    learn = ""
    if chap.get("learn"):
        lis = "".join(f"<li>{x}</li>" for x in chap["learn"])
        learn = f'<div class="learn"><div class="learn-h">In this chapter</div><ul>{lis}</ul></div>'
    numbig = f'<div class="ch-num">{num}</div>' if num else ""
    return (f'<header class="ch-open">{numbig}<div class="ch-kicker">{kicker}</div>'
            f'<h1 class="ch-title" id="{chap["id"]}">{esc(chap["title"])}</h1>'
            f'{"<p class=ch-intro>" + chap["intro"] + "</p>" if chap.get("intro") else ""}{learn}</header>')


def page_wrap(chap):
    k = chap["kind"]
    cls = {"front": "frontmatter", "back": "backmatter"}.get(k, "mainmatter")
    extra = chap.get("cls", "")
    if chap.get("plain"):
        head = f'<h1 class="fm-title" id="{chap["id"]}">{esc(chap["title"])}</h1>' if chap.get("title") else f'<a id="{chap["id"]}"></a>'
    else:
        head = chapter_open(chap)
    return f'<section class="chapter {cls} {k} {extra}" data-title="{esc(chap.get("title",""))}">{head}{chap.get("html","")}</section>'


# ------------------------------------------------------------------ TOC
def toc_page(chapters):
    rows = []
    for c in chapters:
        k = c["kind"]
        if k in ("cover", "backcover", "toc", "rawcover") or c.get("notoc"):
            continue
        roman = c.get("roman")
        pc = "lower-roman" if roman else "decimal"
        if k == "part":
            rows.append(f'<div class="t-part"><a href="#{c["id"]}" data-pc="{pc}">'
                        f'<span class="t-pn">Part {c["number"]}</span> {esc(c["title"])}</a></div>')
            continue
        num = c.get("number")
        lab = f'<span class="t-cn">{num}</span>' if num else '<span class="t-cn"></span>'
        cls = "t-ch" + (" t-fm" if k in ("front", "back", "finder", "syntaxindex") else "")
        rows.append(f'<div class="{cls}"><a href="#{c["id"]}" class="{pc}">{lab}{esc(c["title"])}</a></div>')
        if c.get("toc_detail", True):
            for typ, title, anchor, n in c.get("toc", []):
                title = re.sub(r"<[^>]+>", "", title)
                if typ == "sec" and c.get("toc_secs", True):
                    rows.append(f'<div class="t-sec"><a href="#{anchor}" class="{pc}">'
                                f'<span class="t-sn">{n}</span>{esc(html.unescape(title))}</a></div>')
                elif typ == "ex":
                    lvl = n[0]
                    rows.append(f'<div class="t-ex"><a href="#{anchor}" class="{pc}">'
                                f'<span class="t-exid lvl-{lvl}">{n}</span>{esc(html.unescape(title))}</a></div>')
    return f'''<section class="toc-page" id="toc"><h1 class="fm-title">Contents</h1>
<p class="toc-hint">Every line below is a link: click a title or a page number to jump there. Your PDF reader's bookmarks panel shows the same outline.</p>
<div class="toc">{"".join(rows)}</div></section>'''


def finder_page(chapters, src):
    """src lines: '## Heading' or 'need text | EX-ID, EX-ID'"""
    out = []
    for line in src.strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            out.append(f'<h3 class="fd-h">{esc(line[3:])}</h3>')
            continue
        need, refs = line.split("|", 1)
        links = []
        for r in [x.strip() for x in refs.split(",") if x.strip()]:
            if r.startswith("#"):
                a, _, lab = r[1:].partition(" ")
                links.append(f'<a class="fd-ref sec" href="#{a}">{esc(lab)} <span class="pg"></span></a>')
            else:
                links.append(f'<a class="fd-ref lvl-{r[0]}" href="#ex-{r.lower()}">{r}</a>')
        out.append(f'<div class="fd-row"><span class="fd-need">{esc(need.strip())}</span>'
                   f'<span class="fd-links">{" ".join(links)}</span></div>')
    return (f'<section class="finder-page frontmatter" id="finder"><h1 class="fm-title">Quick Finder</h1>'
            f'<p class="toc-hint">Stuck on a task? Find what you need to do in the left column and jump to an example that does it. '
            f'Example IDs are coloured by level: <span class="fd-ref lvl-E">E</span> easy, <span class="fd-ref lvl-M">M</span> medium, '
            f'<span class="fd-ref lvl-H">H</span> hard, <span class="fd-ref lvl-R">R</span> research.</p>'
            f'<div class="finder">{"".join(out)}</div></section>')


def syntax_index_page(chapters, src):
    """src: lines 'term | anchor-id' grouped by '## Letter'"""
    out = []
    for line in src.strip().split("\n"):
        line = line.rstrip()
        if not line.strip():
            continue
        if line.startswith("## "):
            out.append(f'<div class="ix-letter">{esc(line[3:])}</div>')
            continue
        term, anchors = line.split("|", 1)
        refs = " ".join(f'<a class="ix-pg" href="#{a.strip()}"></a>' for a in anchors.split(",") if a.strip())
        tt = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(term.strip()))
        out.append(f'<div class="ix-row"><span class="ix-term">{tt}</span>{refs}</div>')
    return (f'<section class="index-page backmatter" id="index"><h1 class="fm-title">Index</h1>'
            f'<p class="toc-hint">Page numbers are links. PuLP names are in <code>monospace</code> type; concepts are in plain type.</p>'
            f'<div class="index">{"".join(out)}</div></section>')
