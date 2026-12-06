This book was written in Markdown and typeset as HTML and CSS into PDF with WeasyPrint. Body text is set in **Source Serif 4**, headings in **Fraunces**, labels and notes in **Inter**, and code in **JetBrains Mono**, all open-source typefaces.

Every runnable code listing was executed automatically during typesetting with Python 3.13, PuLP 4.3.1, the CBC solver (via `pulp[cbc]`) and HiGHS 1.16, and its printed output was inserted beneath it. If a listing had failed, the book would not have been built. Figures were drawn with Matplotlib from the same models. Syntax highlighting is by Pygments.

The cover shows a linear program: the shaded polygon is a feasible region, the dots are integer lattice points, the amber lines are levels of the objective function, the dotted path is a simplex walk along the edges, and the glowing vertex marks the optimum.
