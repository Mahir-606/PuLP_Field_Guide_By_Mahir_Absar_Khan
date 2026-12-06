#!/usr/bin/env python3
r"""Build the PuLP book: Markdown chapters -> HTML -> PDF (WeasyPrint).

Custom syntax understood in content files
-----------------------------------------
```pulp            annotated code: `code  #> explanation`; executed, output shown
```pulp-noout      annotated code, executed (verified) but output not shown
```pulp-static     annotated code, NOT executed (old-version syntax, fragments)
```model           a mathematical model box; lines "label | expression"
```output          a static output box
```python/bash/text  plain highlighted block
:::kind Title      callout (tip, note, warn, v4, key, try, paper, recipe) ... :::
@example ID | level | Title | concepts | syntax      -> example header band
$...$              inline math (supports x_{ij}, x^{2}, \sum etc.)
"""
import hashlib, html, json, os, re, subprocess, sys, textwrap
from pathlib import Path

import markdown
from pygments.lexers import PythonLexer, BashLexer
from pygments.token import Token

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
BUILD = ROOT / "build"
CACHE = BUILD / "cache"
RUN = BUILD / "run"
for d in (BUILD, CACHE, RUN):
    d.mkdir(exist_ok=True, parents=True)

# ---------------------------------------------------------------- manifest
import importlib as _il  # noqa: E402
_man = _il.import_module(os.environ.get('BOOK_MANIFEST', 'manifest'))
MANIFEST, BOOK = _man.MANIFEST, _man.BOOK

# ---------------------------------------------------------------- helpers
LEVEL_NAMES = {"easy": "Easy", "medium": "Medium", "hard": "Hard", "research": "Research"}
WARNINGS = []


def slug(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "x"


def esc(s):
    return html.escape(s, quote=False)


# ---------------------------------------------------------------- math
GREEK = {
    r"\sum": "∑", r"\le": "≤", r"\ge": "≥", r"\in": "∈", r"\forall": "∀",
    r"\cdot": "·", r"\times": "×", r"\ne": "≠", r"\infty": "∞", r"\alpha": "α",
    r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\zeta": "ζ", r"\lambda": "λ",
    r"\mu": "μ", r"\sigma": "σ", r"\pi": "π", r"\theta": "θ", r"\epsilon": "ε",
    r"\rho": "ρ", r"\tau": "τ", r"\omega": "ω", r"\Delta": "Δ", r"\to": "→",
    r"\subseteq": "⊆", r"\cup": "∪", r"\cap": "∩", r"\ldots": "…", r"\approx": "≈",
    r"\min": "min", r"\max": "max", r"\quad": " ", r"\lor": "∨", r"\land": "∧",
    r"\neg": "¬", r"\Rightarrow": "⇒", r"\Leftrightarrow": "⇔", r"\emptyset": "∅",
    r"\mathbb{Z}": "ℤ", r"\mathbb{R}": "ℝ", r"\{": "{", r"\}": "}", r"\prod": "∏",
    r"\vert": "|", r"\bmod": " mod ", r"\lceil": "⌈", r"\rceil": "⌉", r"\lfloor": "⌊",
    r"\rfloor": "⌋", r"\eta": "η", r"\xi": "ξ", r"\nu": "ν", r"\phi": "φ", r"\psi": "ψ",
    r"\kappa": "κ", r"\Omega": "Ω", r"\Sigma": "Σ", r"\chi": "χ", r"\varepsilon": "ε", r"\notin": "∉", r"\sim": "∼", r"\pm": "±", r"\mid": "|",
}


def math_html(s):
    def _frac(m):
        a, b = m.group(1).strip(), m.group(2).strip()
        wrap = lambda t: t if re.fullmatch(r"[\w\\.]+", t) else f"({t})"
        return f"{wrap(a)}/{wrap(b)}"
    s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", _frac, s)
    s = re.sub(r"\\hat\s*\{?([A-Za-z])\}?", "\\1\u0302", s)
    import unicodedata
    s = unicodedata.normalize("NFC", s)
    s = esc(s)
    for k in sorted(GREEK, key=len, reverse=True):
        s = s.replace(k, GREEK[k])
    # _{...} and ^{...}
    for _ in range(3):
        s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
        s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9])", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([A-Za-z0-9])", r"<sup>\1</sup>", s)
    # italicise single-letter variables (latin letters not inside tags)
    def ital(m):
        return f"<i>{m.group(0)}</i>"
    parts = re.split(r"(<[^>]+>)", s)
    out = []
    for p in parts:
        if p.startswith("<"):
            out.append(p)
        else:
            out.append(re.sub(r"(?<![A-Za-z&#;])([A-Za-z])(?![A-Za-z;])", ital, p))
    return "".join(out)


# ---------------------------------------------------------------- code highlighting
TOKCLASS = [
    (Token.Comment, "c"), (Token.Keyword, "k"), (Token.Name.Builtin, "nb"),
    (Token.Name.Function, "nf"), (Token.Name.Class, "nc"), (Token.Name.Decorator, "nd"),
    (Token.Literal.String, "s"), (Token.Literal.Number, "m"), (Token.Operator.Word, "k"),
    (Token.Operator, "o"), (Token.Name.Namespace, "nn"),
]
PULP_NAMES = {
    "LpProblem", "LpMaximize", "LpMinimize", "lpSum", "lpDot", "LpVariable", "LpBinary",
    "LpInteger", "LpContinuous", "COIN_CMD", "HiGHS", "GLPK_CMD", "LpSolveStatus",
    "LpAffineExpression", "LpConstraint", "value", "PULP_CBC_CMD", "LpStatus",
    "listSolvers", "getSolver", "LpSolveStats", "LpStatusOptimal",
}


def tok_class(tt, val):
    if tt in Token.Name and val in PULP_NAMES:
        return "pl"
    for t, c in TOKCLASS:
        if tt in t:
            return c
    return None


def highlight_lines(code, lang="python"):
    lexer = PythonLexer() if lang in ("python", "pulp") else BashLexer()
    lines = [[]]
    for tt, val in lexer.get_tokens(code):
        cls = tok_class(tt, val)
        pieces = val.split("\n")
        for i, piece in enumerate(pieces):
            if i > 0:
                lines.append([])
            if piece:
                e = esc(piece)
                lines[-1].append(f'<span class="{cls}">{e}</span>' if cls else e)
    out = ["".join(l) for l in lines]
    while out and out[-1] == "":
        out.pop()
    return out


# ---------------------------------------------------------------- code execution
def run_code(code, label):
    h = hashlib.sha1(code.encode()).hexdigest()[:16]
    cf = CACHE / f"{h}.json"
    if cf.exists():
        return json.loads(cf.read_text())["out"]
    src = RUN / f"{label}_{h}.py"
    src.write_text(code)
    try:
        p = subprocess.run([sys.executable, "-W", "ignore", src.name], cwd=RUN,
                           capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"TIMEOUT in {label}")
    if p.returncode != 0:
        print(f"\n===== ERROR in code block {label} =====\n{code}\n----\n{p.stderr}", file=sys.stderr)
        raise SystemExit(1)
    out = p.stdout
    # strip noisy solver banners
    out = "\n".join(l for l in out.splitlines()
                    if not l.startswith(("Running HiGHS", "Includes third-party", "Copyright (c)")))
    cf.write_text(json.dumps({"out": out}))
    return out


ANN_RE = re.compile(r"^(.*?)\s*#>\s?(.*)$")


def inline_md(s):
    s = s.strip()
    if not s:
        return ""
    h = markdown.markdown(protect_math(s))
    h = re.sub(r"^<p>|</p>$", "", h.strip())
    return restore_math(h)


def render_annotated(body, kind, label):
    code_lines, notes = [], []
    for raw in body.split("\n"):
        m = ANN_RE.match(raw)
        if m and not raw.lstrip().startswith("#>"):
            code_lines.append(m.group(1).rstrip())
            notes.append(m.group(2))
        elif raw.lstrip().startswith("#>"):
            # continuation note for previous line
            if notes:
                notes[-1] += " " + raw.lstrip()[2:].strip()
        else:
            code_lines.append(raw.rstrip())
            notes.append("")
    while code_lines and not code_lines[-1].strip():
        code_lines.pop(); notes.pop()
    code = "\n".join(code_lines) + "\n"
    for i, l in enumerate(code_lines):
        if len(l) > 59:
            WARNINGS.append(f"{label}: line {i+1} is {len(l)} chars: {l}")
    hl = highlight_lines(code)
    while len(hl) < len(code_lines):
        hl.append("")
    rows = []
    for i, (h, n) in enumerate(zip(hl, notes), 1):
        blank = "" if code_lines[i - 1].strip() else " blank"
        rows.append(
            f'<tr class="cl{blank}"><td class="ln">{i}</td>'
            f'<td class="code"><pre>{h or " "}</pre></td>'
            f'<td class="note">{inline_md(n)}</td></tr>')
    tag = ' <span class="static-tag">reference only · not run</span>' if kind == "pulp-static" else ""
    out_html = ""
    if kind in ("pulp", "pulp-noout"):
        out = run_code(code, label)
        if kind == "pulp":
            out_html = render_output(out)
    table = ('<div class="ann-wrap">'
             f'<div class="ann-head"><span>#</span><span>Code{tag}</span><span>What this line does</span></div>'
             f'<table class="ann">{"".join(rows)}</table></div>')
    return table + out_html


def render_output(out, static=False):
    out = out.rstrip("\n")
    if not out.strip():
        out = "(no printed output)"
    lab = "Output" if not static else "Output"
    return (f'<div class="output"><div class="out-label">{lab}</div>'
            f'<pre>{esc(out)}</pre></div>')


def render_plain(body, lang):
    hl = highlight_lines(body.rstrip("\n") + "\n", "bash" if lang == "bash" else "python") \
        if lang in ("python", "bash") else [esc(l) for l in body.rstrip("\n").split("\n")]
    return f'<div class="plain {lang}"><pre>{chr(10).join(hl)}</pre></div>'


def render_model(body):
    rows = []
    for line in body.strip("\n").split("\n"):
        if not line.strip():
            rows.append('<div class="mrow gap"></div>')
            continue
        if "|" in line:
            lab, expr = line.split("|", 1)
        else:
            lab, expr = "", line
        expr, _, note = expr.partition("  ##")
        rows.append(f'<div class="mrow"><span class="mlab">{esc(lab.strip())}</span>'
                    f'<span class="mexp">{math_html(expr.strip())}</span>'
                    f'<span class="mnote">{inline_md(note.strip())}</span></div>')
    return f'<div class="model">{"".join(rows)}</div>'



# ---------------------------------------------------------------- syntax reference
SR_LETTERS = "ABCDEFGHIJKLMNOPQ"


def sr_groups():
    import importlib, syntaxref
    importlib.reload(syntaxref)
    return syntaxref


def sr_ids():
    sr = sr_groups()
    out = {}
    for gi, (gid, title, intro, entries) in enumerate(sr.G):
        for k, e in enumerate(entries, 1):
            out[(gid, k)] = f"{SR_LETTERS[gi]}{k}"
    return out


def sr_run_group(gid):
    sr = sr_groups()
    group = [g for g in sr.G if g[0] == gid][0]
    ids = sr_ids()
    payload = [(ids[(gid, k)], sr.PRE[e.ctx] + e.example) for k, e in enumerate(group[3], 1)]
    script = (
        "import io, contextlib, json, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        f"ENTRIES = {payload!r}\n"
        "res = {}\n"
        "for eid, code in ENTRIES:\n"
        "    buf = io.StringIO()\n"
        "    with contextlib.redirect_stdout(buf):\n"
        "        exec(compile(code, eid, 'exec'), {'__name__': '__sr__'})\n"
        "    res[eid] = buf.getvalue()\n"
        "print('@@JSON@@' + json.dumps(res))\n")
    out = run_code(script, f"sr_{gid}")
    return json.loads(out.split("@@JSON@@", 1)[1])


def sr_short(out, max_lines=7, width=78):
    lines = out.rstrip("\n").split("\n")
    lines = [l if len(l) <= width else l[:width - 1] + "…" for l in lines]
    if len(lines) > max_lines:
        lines = lines[:max_lines] + ["…"]
    return "\n".join(lines)


def render_syntaxref(gid):
    sr = sr_groups()
    group = [g for g in sr.G if g[0] == gid][0]
    ids = sr_ids()
    outs = sr_run_group(gid)
    rows = []
    for k, e in enumerate(group[3], 1):
        eid = ids[(gid, k)]
        ex = "\n".join(highlight_lines(e.example.rstrip("\n") + "\n"))
        out = outs.get(eid, "").strip("\n")
        out_html = f'<pre class="sr-out">{esc(sr_short(out))}</pre>' if out.strip() else ""
        ret = f'<div class="sr-ret"><b>Returns</b> {esc(e.returns)}</div>' if e.returns else ""
        note = f'<div class="sr-note">{inline_md(e.note)}</div>' if e.note else ""
        rows.append(
            f'<tr class="sr-row" id="sr-{eid}"><td class="sr-left">'
            f'<div class="sr-head"><span class="sr-id">{eid}</span>'
            f'<span class="sr-name">{esc(e.name)}</span></div>'
            f'<pre class="sr-struct">{esc(e.structure)}</pre></td>'
            f'<td class="sr-right"><div class="sr-mean">{inline_md(e.meaning)}</div>{ret}{note}'
            f'<div class="sr-ex"><pre class="sr-code code">{ex}</pre>{out_html}</div></td></tr>')
    return (f'<table class="sr"><thead><tr><th>Syntax &amp; structure</th>'
            f'<th>Meaning · returns · example with its real output</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>')


def render_syntax_legacy():
    sr = sr_groups()
    rows = "".join(f"<tr><td><code>{esc(a)}</code></td><td><code>{esc(b)}</code></td></tr>"
                   for a, b in sr.LEGACY)
    return (f'<table class="sr-legacy"><thead><tr><th>PuLP 2.x / 3.x (old code, papers, tutorials)</th>'
            f'<th>PuLP 4 equivalent</th></tr></thead><tbody>{rows}</tbody></table>')


def render_syntax_alpha():
    sr = sr_groups()
    ids = sr_ids()
    items = []
    for gi, (gid, title, intro, entries) in enumerate(sr.G):
        for k, e in enumerate(entries, 1):
            items.append((re.sub(r"^(pulp\.|prob\.|v\.|e\.|c\.|stats\.|solver\.)", "", e.name).lower(),
                          e.name, ids[(gid, k)]))
    items.sort()
    rows, cur = [], None
    for key, name, eid in items:
        ch = key[0].upper() if key[0].isalpha() else "#"
        if ch != cur:
            rows.append(f'<div class="ix-letter">{ch}</div>')
            cur = ch
        rows.append(f'<div class="ix-row"><a class="sr-alpha" href="#sr-{eid}"><code>{esc(name)}</code>'
                    f' <span class="sr-aid">{eid}</span></a></div>')
    return f'<div class="index sr-index">{"".join(rows)}</div>'


def render_syntax_context():
    sr = sr_groups()
    return (f'<p class="sr-ctx-note">{esc(sr.CONTEXT_NOTE)}</p>'
            + render_plain(sr.CONTEXT_CODE, "python"))


# ---------------------------------------------------------------- math protection for markdown
_MATH = []


def protect_math(s):
    def scan(p):
        out, i, n = [], 0, len(p)
        while i < n:
            ch = p[i]
            if ch == "$" and (i == 0 or not (p[i-1].isalnum() or p[i-1] == "\\")):
                j = p.find("$", i + 1)
                nl = p.find("\n", i + 1)
                if j != -1 and (nl == -1 or j < nl):
                    c = p[i+1:j]
                    ok = (c and not c[0].isspace() and not c[-1].isspace()
                          and not (j + 1 < n and p[j+1].isdigit()))
                    if ok and c[0].isdigit():
                        words = re.findall(r"[A-Za-z]+", re.sub(r"\\[A-Za-z]+", "", c))
                        mathy = (re.match(r"^\d+(\.\d+)?[A-Za-z\\(]", c) or "\\" in c
                                 or "_" in c or "^" in c
                                 or (words and all(len(w) == 1 for w in words)))
                        if not mathy or "**" in c:
                            ok = False  # currency such as $70, not math
                    if ok:
                        _MATH.append(math_html(c))
                        out.append(f"ZQXM{len(_MATH)-1}MXQZ")
                        i = j + 1
                        continue
            out.append(ch)
            i += 1
        return "".join(out)
    parts = re.split(r"(`[^`]*`)", s)  # don't touch inside backticks
    return "".join(p if p.startswith("`") else scan(p) for p in parts)


def restore_math(s):
    return re.sub("ZQXM(\\d+)MXQZ", lambda m: f'<span class="math">{_MATH[int(m.group(1))]}</span>', s)


# ---------------------------------------------------------------- markdown processing
MD_EXT = ["tables", "attr_list", "md_in_html", "sane_lists", "def_list", "abbr"]
FENCE_RE = re.compile(r"^```([\w-]+)?[^\n]*\n(.*?)^```\s*$", re.S | re.M)
CALLOUT_RE = re.compile(r"^:::(\w+)[ \t]*(.*?)\n(.*?)^:::\s*$", re.S | re.M)
CALLOUT_ICONS = {"tip": "TIP", "note": "NOTE", "warn": "WATCH OUT", "v4": "VERSION NOTE",
                 "key": "KEY IDEA", "try": "TRY IT YOURSELF", "paper": "THE PAPER",
                 "recipe": "RECIPE", "def": "DEFINITION", "stuck": "IF YOU ARE STUCK"}


class Ctx:
    def __init__(self, label):
        self.label = label
        self.ph = {}
        self.n = 0

    def put(self, htm):
        k = f"ZQXPH{self.n}XQZ"
        self.ph[k] = htm
        self.n += 1
        return f"\n\n{k}\n\n"


def md_to_html(text, ctx, chap):
    # 0. anchors inside table rows: "text {#ix-id}" -> <span id>
    text = "\n".join(re.sub(r" \{#([\w-]+)\}", r'<span id="\1"></span>', l)
                     if l.startswith("|") else l for l in text.split("\n"))
    # 1. fences
    def fence(m):
        lang = (m.group(1) or "text").lower()
        body = m.group(2)
        ctx.n += 0
        lab = f"{ctx.label}_{ctx.n}"
        if lang in ("pulp", "pulp-noout", "pulp-static"):
            h = render_annotated(body, lang, lab)
        elif lang == "model":
            h = render_model(body)
        elif lang == "syntaxref":
            h = render_syntaxref(body.strip())
        elif lang == "syntaxlegacy":
            h = render_syntax_legacy()
        elif lang == "syntaxalpha":
            h = render_syntax_alpha()
        elif lang == "syntaxcontext":
            h = render_syntax_context()
        elif lang == "output":
            h = render_output(body, static=True)
        else:
            h = render_plain(body, lang)
        return ctx.put(h)
    text = FENCE_RE.sub(fence, text)

    # 2. example headers
    def exh(m):
        parts = [p.strip() for p in m.group(1).split("|")]
        while len(parts) < 5:
            parts.append("")
        eid, level, title, concepts, syntax = parts[:5]
        chap["examples"].append((eid, level, title))
        anchor = f"ex-{eid.lower()}"
        chips = ""
        if concepts:
            chips += f'<div class="exmeta"><b>Concepts</b> {inline_md(concepts)}</div>'
        if syntax:
            chips += f'<div class="exmeta"><b>Syntax used</b> {inline_md(syntax)}</div>'
        h = (f'<section class="example-start {level}" id="{anchor}">'
             f'<div class="exband"><span class="exid">{eid}</span>'
             f'<span class="exlevel">{LEVEL_NAMES.get(level, level)}</span></div>'
             f'<h2 class="extitle" data-exlabel="{eid}">{esc(title)}</h2>{chips}</section>')
        return ctx.put(h)
    text = re.sub(r"^@example\s+(.*)$", exh, text, flags=re.M)

    # 3. callouts (inner markdown rendered separately)
    def callout(m):
        kind, title, body = m.group(1), m.group(2).strip(), m.group(3)
        inner = md_to_html(body, ctx, chap)
        lab = CALLOUT_ICONS.get(kind, kind.upper())
        t = f'<div class="co-title">{inline_md(title)}</div>' if title else ""
        return ctx.put(f'<div class="callout {kind}"><div class="co-lab">{lab}</div>{t}'
                       f'<div class="co-body">{inner}</div></div>')
    text = CALLOUT_RE.sub(callout, text)

    # 4. markdown
    text = protect_math(text)
    h = markdown.markdown(text, extensions=MD_EXT, output_format="html5")
    h = restore_math(h)
    # 5. placeholders (possibly wrapped in <p>)
    for _ in range(4):
        for k, v in ctx.ph.items():
            h = h.replace(f"<p>{k}</p>", v).replace(k, v)
    return h


def number_headings(h, chap):
    """Number h2 sections (not example titles) and h3; collect into chapter toc."""
    cnum = chap.get("number")
    sec = [0]

    def h2(m):
        attrs, inner = m.group(1), m.group(2)
        if "extitle" in attrs:
            eid = re.search(r'data-exlabel="([^"]+)"', attrs).group(1)
            chap["toc"].append(("ex", inner, f"ex-{eid.lower()}", eid))
            return m.group(0)
        sec[0] += 1
        num = f"{cnum}.{sec[0]}" if cnum and chap.get("numbered", True) else ""
        mid = re.search(r'id="([^"]+)"', attrs)
        anchor = mid.group(1) if mid else f"{chap['id']}-{slug(inner)}"
        chap["toc"].append(("sec", inner, anchor, num))
        n = f'<span class="secnum">{num}</span>' if num else ""
        return f'<h2 id="{anchor}" class="sec">{n} {inner}</h2>'
    h = re.sub(r"<h2([^>]*)>(.*?)</h2>", h2, h)

    h3n = [0]

    def h3(m):
        attrs, inner = m.group(1), m.group(2)
        if "id=" in attrs:
            return m.group(0)
        h3n[0] += 1
        anchor = f"{chap['id']}-s{h3n[0]}-{slug(inner)[:30]}"
        return f'<h3 id="{anchor}"{attrs}>{inner}</h3>'
    h = re.sub(r"<h3([^>]*)>(.*?)</h3>", h3, h)
    return h


def roman(n):
    vals = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
            (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    out = ""
    for v, r in vals:
        while n >= v:
            out += r; n -= v
    return out


# ---------------------------------------------------------------- page assembly
def build():
    from templates import (cover_front, cover_back, part_page, chapter_open,
                           toc_page, finder_page, syntax_index_page, page_wrap)
    chapters = []
    only = os.environ.get("ONLY")
    man = [m for m in MANIFEST if not only or m["id"] in only.split(",")]
    for item in man:
        chap = dict(item)
        chap.setdefault("examples", [])
        chap["toc"] = []
        if chap["kind"] in ("chapter", "examples", "front", "back") and chap.get("file"):
            src = (CONTENT / chap["file"]).read_text()
            ctx = Ctx(chap["id"])
            h = md_to_html(src, ctx, chap)
            h = number_headings(h, chap)
            chap["html"] = h
        chapters.append(chap)
        print("  built", chap["id"], file=sys.stderr)

    body = []
    for chap in chapters:
        k = chap["kind"]
        if k == "cover":
            body.append(cover_front(BOOK))
        elif k == "rawcover":
            body.append((CONTENT / chap["file"]).read_text())
        elif k == "backcover":
            body.append(cover_back(BOOK))
        elif k == "toc":
            body.append(toc_page(chapters))
        elif k == "finder":
            body.append(finder_page(chapters, (CONTENT / chap["file"]).read_text()))
        elif k == "syntaxindex":
            body.append(syntax_index_page(chapters, (CONTENT / chap["file"]).read_text()))
        elif k == "part":
            body.append(part_page(chap, chapters))
        elif k == "raw":
            body.append((CONTENT / chap["file"]).read_text())
        else:
            body.append(page_wrap(chap))
    css = (ROOT / "style.css").read_text().replace("FONTDIR", "fonts")
    css = css.replace('content:"PuLP · A Field Guide"', f'content:"{BOOK.get("runleft", "PuLP · A Field Guide")}"')
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
           f'<title>{BOOK["title"]}</title><meta name="author" content="{BOOK["author"]}">'
           f'<meta name="description" content="{BOOK["subtitle"]}">'
           f'<style>{css}</style></head><body>{"".join(body)}</body></html>')
    (BUILD / "book.html").write_text(doc)
    print("HTML written; rendering PDF…", file=sys.stderr)
    import weasyprint
    pdf_path = str(BUILD / BOOK["pdfname"])
    labels = {}
    for npass in range(2):  # pass 1 finds anchor pages, pass 2 uses them
        html_doc = re.sub(r'<a ([^>]*?)href="#([^"]+)"',
                          lambda m: f'<a {m.group(1)}href="#{m.group(2)}" data-pg="{labels.get(m.group(2), "00")}"',
                          doc)
        rendered = weasyprint.HTML(string=html_doc, base_url=str(ROOT)).render()
        where = {}
        for i, pg in enumerate(rendered.pages):
            for a in pg.anchors:
                where.setdefault(a, i)
        main0 = where[BOOK.get("main_anchor", "part-1")]
        def lab(i):
            return roman(i + 1) if i < main0 else str(i - main0 + 1)
        new = {a: lab(i) for a, i in where.items()}
        stable = new == labels
        labels = new
        print(f"  pass {npass + 1}: {len(rendered.pages)} pages, labels stable={stable}", file=sys.stderr)
    rendered.write_pdf(pdf_path)
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter(clone_from=PdfReader(pdf_path))
    w.set_page_label(0, main0 - 1, style="/r", start=1)
    w.set_page_label(main0, len(w.pages) - 1, style="/D", start=1)
    w.add_metadata({"/Title": BOOK["title"], "/Author": BOOK["author"],
                    "/Subject": BOOK["subtitle"],
                    "/Keywords": "PuLP, Python, linear programming, integer programming, optimization, operations research"})
    w.page_mode = "/UseOutlines"
    w.write(pdf_path)
    print("PDF written:", BUILD / BOOK["pdfname"], file=sys.stderr)
    if WARNINGS:
        print("\nWARNINGS:", *WARNINGS, sep="\n  ", file=sys.stderr)




def check_links():
    h = (BUILD / "book.html").read_text()
    ids = set(re.findall(r'id="([^"]+)"', h))
    hrefs = set(re.findall(r'href="#([^"]+)"', h))
    missing = sorted(hrefs - ids)
    dup = [i for i in ids if h.count(f'id="{i}"') > 1]
    print("missing link targets:", missing)
    print("duplicate ids:", dup[:20])


if __name__ == "__main__":
    build()
    check_links()
