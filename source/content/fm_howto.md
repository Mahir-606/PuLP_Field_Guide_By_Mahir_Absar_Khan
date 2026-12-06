## How the book is organised

| Part | What it gives you | When to read it |
|---|---|---|
| **I. Foundations** (Ch. 1–3) | concepts, installation, the six-step recipe | first, in order |
| **II. The PuLP Language** (Ch. 4–10) | every class, function and argument; modelling tricks; debugging; old-version code | skim once, then look things up |
| **III–V. Easy, medium, hard problems** | 30 complete, explained models | work through Part III; dip into IV–V by topic |
| **VI. PuLP in Research** | 10 reconstructed research models | when planning research or reading papers |
| **VII. Reference** | cheat sheet, **complete syntax reference** (every PuLP name with structure, meaning and a tested example), patterns, glossary, bibliography, index | whenever you are stuck |

## Three ways to read

- **"I am new to optimization."** Read Chapters 1–3, then Examples E01–E10 in order, typing the code yourself. Then read Chapter 8 and pick medium examples that interest you.
- **"I have an assignment due and I am stuck."** Go to the **Quick Finder** at the front, find what you need to do, and jump to an example that does it. Use the **Cheat Sheet** (Appendix A) for the most common syntax, the **Complete PuLP Syntax Reference** (Appendix B) to look up any PuLP name with its structure, meaning and an example, and the **Index** to find where it is explained.
- **"I am doing research."** Read Part VI for how published studies use PuLP, Chapter 9 for performance and debugging, and Chapter 10 to understand the older code that accompanies most papers.

## How every example is laid out

Each example starts on a new page, with a coloured label showing its level: <span class="fd-ref lvl-E" style="margin:0">E</span> easy, <span class="fd-ref lvl-M" style="margin:0">M</span> medium, <span class="fd-ref lvl-H" style="margin:0">H</span> hard and <span class="fd-ref lvl-R" style="margin:0">R</span> research. The header lists the **concepts** and the **PuLP syntax** the example uses. Then come:

1. **The problem**: the full question, with all data, exactly as you might receive it in an assignment.
2. **The model on paper**: decision variables, objective and constraints in mathematical notation, in an amber box.
3. **The code, line by line**: a three-column table with the line number, the code, and an explanation of what that line does. Blank explanations mean the line repeats an idea already explained.
4. **Output**: the real output printed when the code ran, in a dark box.
5. **Reading the result**: what the numbers mean and how to check them.
6. Sometimes **Try it yourself**: small variations to practise.

## Callout boxes

| Box | Meaning |
|---|---|
| **KEY IDEA** | a principle worth remembering |
| **TIP** | a practical shortcut or good habit |
| **WATCH OUT** | a common mistake or a surprising behaviour |
| **VERSION NOTE** | where PuLP 4 differs from older versions |
| **RECIPE** | a step-by-step procedure |
| **IF YOU ARE STUCK** | a troubleshooting checklist |
| **TRY IT YOURSELF** | practice exercises |
| **THE PAPER** | the citation of a research study (Part VI) |

## Conventions

- Code uses `import pulp` and the `pulp.` prefix, so you always know which names come from PuLP. Many tutorials use `from pulp import *` instead; both work.
- Solver output is hidden with `pulp.COIN_CMD(msg=False)` so that the printed results are easy to read.
- Mathematical symbols: $\sum$ means "sum over", $\forall$ means "for all", $\in$ means "belongs to", and subscripts are indices ($x_{ij}$ is the variable for the pair $i, j$).
- Numbers in examples are realistic but invented unless a citation box says they come from a paper.

## Copying code from the PDF

Every example is also available as a ready-to-run Python file, with the line-by-line explanations as comments, in the book's repository: **github.com/Mahir-606/PuLP_Field_Guide_By_Mahir_Absar_Khan** (folder `examples`). Downloading the files is the most reliable way to get working code.

You can select and copy code from the code column. PDF viewers sometimes lose indentation or join lines when copying, so check the indentation after pasting (Python depends on it). Retyping short examples is also the fastest way to learn them.
