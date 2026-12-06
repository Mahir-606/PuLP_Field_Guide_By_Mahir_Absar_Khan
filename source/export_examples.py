"""Export every code listing of the book as a runnable, commented Python file.

Line-by-line explanations from the book become comments above each line.
Usage: python export_examples.py OUTPUT_DIR
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
ANN_RE = re.compile(r"^(.*?)\s*#>\s?(.*)$")
FENCE_RE = re.compile(r"^```([\w-]+)?[^\n]*\n(.*?)^```\s*$", re.S | re.M)
BOOK = "PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference"
AUTHOR = "Mahir Absar Khan"

LATEX = {r"\le": "<=", r"\ge": ">=", r"\sum": "sum", r"\in": "in", r"\forall": "for all",
         r"\cdot": "*", r"\times": "x", r"\ne": "!=", r"\infty": "inf", r"\delta": "delta",
         r"\alpha": "alpha", r"\zeta": "zeta", r"\lambda": "lambda", r"\pi": "pi",
         r"\eta": "eta", r"\varepsilon": "eps", r"\epsilon": "eps", r"\{": "{", r"\}": "}",
         r"\mathbb{Z}": "Z", r"\lceil": "ceil(", r"\rceil": ")", r"\bmod": "mod",
         r"\vert": "|", r"\quad": " ", r"\hat": "", r"\Rightarrow": "=>", r"\to": "->"}


def unmath(p):
    """Remove $...$ math delimiters but keep currency like $70 (same rules as the book)."""
    out, i, n = [], 0, len(p)
    while i < n:
        ch = p[i]
        if ch == "$" and (i == 0 or not p[i-1].isalnum()):
            j = p.find("$", i + 1)
            nl = p.find("\n", i + 1)
            if j != -1 and (nl == -1 or j < nl):
                c = p[i+1:j]
                ok = c and not c[0].isspace() and not c[-1].isspace() and not (j + 1 < n and p[j+1].isdigit())
                if ok and c[0].isdigit():
                    words = re.findall(r"[A-Za-z]+", re.sub(r"\\[A-Za-z]+", "", c))
                    mathy = (re.match(r"^\d+(\.\d+)?[A-Za-z\\(]", c) or "\\" in c or "_" in c
                             or "^" in c or (words and all(len(w) == 1 for w in words)))
                    ok = bool(mathy) and "**" not in c
                if ok:
                    out.append(c)
                    i = j + 1
                    continue
        out.append(ch)
        i += 1
    return "".join(out)


def plain(md):
    """Markdown/math to readable plain text for docstrings and comments."""
    s = md
    s = unmath(s)
    for k in sorted(LATEX, key=len, reverse=True):
        s = s.replace(k, LATEX[k])
    s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"_\{([^{}]*)\}", r"_\1", s)
    s = re.sub(r"\^\{([^{}]*)\}", r"^\1", s)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("\u2009", " ")
    return s.strip()


def wrap(text, width=76, prefix=""):
    import textwrap
    out = []
    for para in text.split("\n"):
        if para.strip().startswith("|") or not para.strip():
            out.append(prefix + para.rstrip())
        else:
            out.extend(textwrap.wrap(para, width, initial_indent=prefix,
                                     subsequent_indent=prefix + ("   " if re.match(r"\s*(\d+\.|-)\s", para) else "")))
    return "\n".join(out)


def to_python(body):
    """Annotated listing -> code with explanation comments above lines."""
    lines = []
    raw = body.split("\n")
    i = 0
    pending = None
    for line in raw:
        m = ANN_RE.match(line)
        if line.lstrip().startswith("#>"):
            if lines and lines[-1][1]:
                lines[-1] = (lines[-1][0], lines[-1][1] + " " + line.lstrip()[2:].strip())
            continue
        if m:
            lines.append((m.group(1).rstrip(), m.group(2)))
        else:
            lines.append((line.rstrip(), ""))
    while lines and not lines[-1][0].strip():
        lines.pop()
    out = []
    for code, note in lines:
        if note:
            indent = re.match(r"\s*", code).group(0)
            out.append(wrap(plain(note), 79 - len(indent) - 2, indent + "# "))
        out.append(code)
    return "\n".join(out) + "\n"


def split_sections(md):
    """Split an examples file into (header_fields, body) per @example."""
    parts = re.split(r"^@example\s+(.*)$", md, flags=re.M)
    for k in range(1, len(parts), 2):
        yield [p.strip() for p in parts[k].split("|")], parts[k + 1]


def section_text(body, title):
    m = re.search(rf"^### {re.escape(title)}\s*\n(.*?)(?=^### |\Z)", body, re.S | re.M)
    return m.group(1).strip() if m else ""


def strip_blocks(text):
    text = FENCE_RE.sub("", text)
    text = re.sub(r"^:::\w+.*?^:::\s*$", "", text, flags=re.S | re.M)
    text = re.sub(r"<figure.*?</figure>", "", text, flags=re.S)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:48]


LEVELS = {"easy": "Easy", "medium": "Medium", "hard": "Hard", "research": "Research"}
FOLDERS = {"easy": "01_easy", "medium": "02_medium", "hard": "03_hard", "research": "04_research"}


def export_examples(out):
    index = []
    for f in ["ex_easy.md", "ex_medium.md", "ex_hard.md", "ex_research.md"]:
        md = (CONTENT / f).read_text()
        for fields, body in split_sections(md):
            eid, level, title = fields[0], fields[1], fields[2]
            concepts = plain(fields[3]) if len(fields) > 3 else ""
            syntax = plain(fields[4]) if len(fields) > 4 else ""
            problem = strip_blocks(section_text(body, "The problem") or section_text(body, "The research problem"))
            paper = ""
            pm = re.search(r"^:::paper\s*\n(.*?)^:::", body, re.S | re.M)
            if pm:
                paper = plain(pm.group(1))
            blocks = [(m.group(1), m.group(2)) for m in FENCE_RE.finditer(body)
                      if m.group(1) in ("pulp", "pulp-noout")]
            folder = out / FOLDERS[level]
            folder.mkdir(parents=True, exist_ok=True)
            for n, (_, code) in enumerate(blocks, 1):
                suffix = f"_part{n}" if len(blocks) > 1 else ""
                name = f"{eid}_{slug(title)}{suffix}.py"
                head = [f"{eid} - {title}" + (f" (part {n} of {len(blocks)})" if suffix else ""),
                        f"Level: {LEVELS[level]}",
                        f"From the book: {BOOK}",
                        f"Author: {AUTHOR}", ""]
                if paper:
                    head += ["Paper", "-----", wrap(paper), ""]
                if problem:
                    head += ["Problem", "-------", wrap(plain(problem)), ""]
                if concepts:
                    head += [wrap("Concepts: " + concepts)]
                if syntax:
                    head += [wrap("PuLP syntax: " + syntax)]
                head += ["", "Requires: Python 3.12+, pip install \"pulp[cbc]\" (some examples also use",
                         "highspy, numpy, pandas or scikit-learn; see requirements.txt).",
                         f"Run:      python {name}"]
                doc = '"""\n' + "\n".join(head).replace('"""', "'''") + '\n"""\n'
                (folder / name).write_text(doc + to_python(code))
                index.append((level, eid, title, f"{FOLDERS[level]}/{name}"))
    return index


CHAPTERS = [("ch01_concepts.md", 1, "Optimization in Plain Language"),
            ("ch02_setup.md", 2, "Installing PuLP and Its Solvers"),
            ("ch03_anatomy.md", 3, "The Anatomy of a PuLP Model"),
            ("ch04_problem.md", 4, "Problems: LpProblem"),
            ("ch05_variables.md", 5, "Decision Variables"),
            ("ch06_expressions.md", 6, "Expressions, Objectives and Constraints"),
            ("ch07_solving.md", 7, "Solving and Reading Results"),
            ("ch08_toolbox.md", 8, "The Modelling Toolbox: Linearization Tricks"),
            ("ch09_debug.md", 9, "Debugging, Errors and Performance"),
            ("ch10_legacy.md", 10, "Reading Older PuLP Code (2.x and 3.x)")]


def export_chapters(out):
    index = []
    folder = out / "00_chapters"
    folder.mkdir(parents=True, exist_ok=True)
    for f, num, title in CHAPTERS:
        md = (CONTENT / f).read_text()
        sec, secn, k = "", 0, 0
        pos = 0
        for m in re.finditer(r"^## ([^\n]*)$|^```([\w-]+)?[^\n]*\n(.*?)^```\s*$", md, re.S | re.M):
            if m.group(1):
                secn += 1
                sec = re.sub(r"\s*\{#[^}]+\}", "", m.group(1)).replace("`", "")
                continue
            kind = m.group(2)
            if kind not in ("pulp", "pulp-noout", "pulp-static"):
                continue
            k += 1
            static = kind == "pulp-static"
            name = f"ch{num:02d}_{k:02d}_{slug(sec)}.py"
            head = [f"Chapter {num}, section {num}.{secn}: {sec}",
                    f"Chapter title: {title}",
                    f"From the book: {BOOK}", f"Author: {AUTHOR}", ""]
            if static:
                if "V4 = hasattr" in m.group(3):
                    head += ["NOTE: helper functions that work with both PuLP 4 and PuLP 2.x/3.x.",
                             "Copy them into your own code; this file defines functions only."]
                elif "LpVariable.dicts" in m.group(3) or "PULP_CBC_CMD" in m.group(3):
                    head += ["NOTE: this listing shows OLD PuLP 2.x/3.x syntax for reference.",
                             "It runs only with an older PuLP:  pip install \"pulp<4\""]
                else:
                    head += ["NOTE: this is a template / fragment for reference.",
                             "Fill in the '...' parts before running it."]
            else:
                head += ["Requires: Python 3.12+, pip install \"pulp[cbc]\"", f"Run:      python {name}"]
            doc = '"""\n' + "\n".join(head) + '\n"""\n'
            (folder / name).write_text(doc + to_python(m.group(3)))
            index.append((num, sec, f"00_chapters/{name}", static))
    return index


def export_syntax_reference(out):
    import syntaxref as sr
    folder = out / "05_syntax_reference"
    folder.mkdir(parents=True, exist_ok=True)
    letters = "ABCDEFGHIJKLMNOPQ"
    index = []
    for gi, (gid, title, intro, entries) in enumerate(sr.G):
        L = letters[gi]
        name = f"{L}_{slug(title)}.py"
        parts = ['"""', f"Syntax reference, group {L}: {title}",
                 f"From the book: {BOOK} (Appendix B)", f"Author: {AUTHOR}", "",
                 wrap(plain(intro)), "",
                 "Each block below is one entry: its structure, meaning and example.",
                 "Every block runs on its own, so you can copy any single one.",
                 f"Run:      python {name}", '"""', ""]
        for k, e in enumerate(entries, 1):
            eid = f"{L}{k}"
            parts.append("# " + "=" * 74)
            parts.append(f"# {eid}  {e.name}")
            parts.append(wrap("Structure: " + e.structure, 76, "#   "))
            parts.append(wrap("Meaning:   " + plain(e.meaning), 76, "#   "))
            if e.returns:
                parts.append(f"#   Returns:   {e.returns}")
            if e.note:
                parts.append(wrap("Note:      " + plain(e.note), 76, "#   "))
            parts.append("# " + "=" * 74)
            setup = sr.PRE[e.ctx].rstrip("\n").replace("'", '"')
            body = setup + "\n" + e.example.rstrip("\n")
            func = f"entry_{eid}"
            if "import *" in body:
                # star imports are only allowed at module level
                parts.append(f"# ({eid} runs at module level because Python allows")
                parts.append("#  'from module import *' only outside functions.)")
                parts.append("print('--- " + eid + " " + e.name.replace("'", "") + "')")
                parts.extend(body.split("\n"))
                parts.append("")
                parts.append("")
                continue
            parts.append(f"def {func}():")
            parts.append("    print('--- " + eid + " " + e.name.replace("'", "") + "')")
            parts.extend("    " + l if l.strip() else "" for l in body.split("\n"))
            parts.append("")
            parts.append("")
        calls = [f"entry_{letters[gi]}{k}()" for k, e in enumerate(entries, 1)
                 if "import *" not in sr.PRE[e.ctx] + e.example]
        parts.append('if __name__ == "__main__":')
        parts.extend("    " + c for c in calls)
        (folder / name).write_text("\n".join(parts) + "\n")
        index.append((L, title, f"05_syntax_reference/{name}", len(entries)))
    return index


if __name__ == "__main__":
    out = Path(sys.argv[1])
    ex = export_examples(out)
    ch = export_chapters(out)
    sr_ = export_syntax_reference(out)
    import json
    (out / "_index.json").write_text(json.dumps({"examples": ex, "chapters": ch, "syntax": sr_}, indent=1))
    print(len(ex), "example files,", len(ch), "chapter files,", len(sr_), "syntax files")
