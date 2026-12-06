"""Generate content/app_syntaxref.md from syntaxref.py."""
import syntaxref as sr
L = "ABCDEFGHIJKLMNOPQ"
n = sum(len(g[3]) for g in sr.G)
out = [f"""This reference lists **every PuLP 4 name you are likely to use: {n} entries in {len(sr.G)} groups**, each with its **structure** (how to write it), its **meaning**, what it **returns**, and a short **example whose real output is printed beside it**. Every example was executed with PuLP 4.3.1 when this book was built.

**Three ways to find something:** use the group list below; use the **alphabetical list** at the end (every entry is a link); or search the PDF for the name. Entry codes such as **D3** are stable, so you can note them in your own code comments.

| Group | Covers |
|---|---|"""]
for i, (gid, title, intro, entries) in enumerate(sr.G):
    out.append(f"| [{L[i]} · {title}](#sr-{gid}) | {len(entries)} entries: `{entries[0].name}`, `{entries[1].name}` … |")
out.append(f"| [{L[len(sr.G)]} · Old syntax translated](#sr-legacy) | PuLP 2.x/3.x names and their PuLP 4 equivalents |")
out.append(f"| [Alphabetical list](#sr-alpha) | every entry, A to Z |")
out.append("""
:::note The shared example model
```syntaxcontext
```
In structures, `prob` is any problem, `v` any variable, `e` any expression, `c` any constraint, `stats` the object returned by `solve()`, and square brackets `[ ]` mark optional parts.
:::
""")
for i, (gid, title, intro, entries) in enumerate(sr.G):
    out.append(f"## {L[i]} · {title} {{#sr-{gid}}}\n\n{intro}\n\n```syntaxref\n{gid}\n```\n")
out.append(f"## {L[len(sr.G)]} · Old syntax translated {{#sr-legacy}}\n\nCode written for PuLP 2.x and 3.x (most tutorials and research repositories) uses the names on the left. Chapter 10 explains the differences in detail.\n\n```syntaxlegacy\n```\n")
out.append("## Alphabetical list {#sr-alpha}\n\nEvery entry in this reference, sorted by name (ignoring prefixes such as `prob.` and `pulp.`). Each line is a link; the number after the code is the page.\n\n```syntaxalpha\n```\n")
open("content/app_syntaxref.md", "w").write("\n".join(out))
print(n, "entries")
