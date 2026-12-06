# Building the book from source

The book is written in Markdown (`content/`) and typeset to PDF with
[WeasyPrint](https://weasyprint.org). The build **runs every code listing**
and inserts its real output, so a broken example stops the build.

```bash
cd source
python -m pip install -r ../requirements.txt
./fetch_fonts.sh                          # one-time: downloads the fonts (needs npm)
python figs.py                            # redraw the figures (optional)
python make_syntaxref_md.py               # regenerate Appendix B from syntaxref.py
python build.py                           # -> build/PuLP_Field_Guide_Mahir_Absar_Khan.pdf
BOOK_MANIFEST=manifest_ref python build.py   # -> build/PuLP_Syntax_Reference_Mahir_Absar_Khan.pdf
python export_examples.py ../examples     # re-export all listings as .py files
```

The first build takes a few minutes because every example is executed; results
are cached in `build/cache/`, so later builds are fast.

| File | Purpose |
|---|---|
| `manifest.py` | order of the book's parts, chapters and appendices |
| `manifest_ref.py` | contents of the stand-alone syntax reference |
| `content/` | chapter text (Markdown) and front/back matter (HTML) |
| `syntaxref.py` | data for the syntax reference (structure, meaning, examples) |
| `build.py` | Markdown → HTML → PDF, runs and caches code, builds links and page numbers |
| `templates.py` | covers, part pages, contents, Quick Finder and index |
| `style.css` | the book's design |
| `figs.py` | figures drawn with Matplotlib |
| `export_examples.py` | exports every listing as a commented, runnable `.py` file |

**Custom syntax used in `content/`:** ```` ```pulp ```` marks an annotated listing
(`code  #> explanation`) that is executed and followed by its output;
```` ```pulp-static ```` is shown but not run; ```` ```model ```` draws a model box;
`:::tip … :::` (also `note`, `warn`, `v4`, `key`, `try`, `paper`, `recipe`,
`stuck`) draws a callout; `@example ID | level | title | concepts | syntax`
starts an example; `$...$` is inline math.

Licensing: the scripts in this folder are MIT-licensed (see `../LICENSE`); the
book text in `content/` is all rights reserved (see `../LICENSE-BOOK.md`).
