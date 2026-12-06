This reference lists **every PuLP 4 name you are likely to use: 158 entries in 14 groups**, each with its **structure** (how to write it), its **meaning**, what it **returns**, and a short **example whose real output is printed beside it**. Every example was executed with PuLP 4.3.1 when this book was built.

**Three ways to find something:** use the group list below; use the **alphabetical list** at the end (every entry is a link); or search the PDF for the name. Entry codes such as **D3** are stable, so you can note them in your own code comments.

| Group | Covers |
|---|---|
| [A · Importing PuLP and its constants](#sr-import) | 10 entries: `import pulp`, `from pulp import *` … |
| [B · Creating and managing the problem](#sr-problem) | 24 entries: `LpProblem()`, `prob.name` … |
| [C · Saving, loading and exporting models](#sr-files) | 6 entries: `prob.writeLP()`, `prob.writeMPS()` … |
| [D · Creating variables](#sr-vars) | 10 entries: `prob.add_variable()`, `free variable` … |
| [E · Variable attributes and methods](#sr-varattr) | 16 entries: `v.name`, `v.lowBound / v.upBound` … |
| [F · Building expressions](#sr-expr) | 15 entries: `arithmetic`, `pulp.lpSum()` … |
| [G · Constraints](#sr-cons) | 11 entries: `<=   >=   ==`, `naming constraints` … |
| [H · Solving](#sr-solve) | 13 entries: `prob.solve()`, `prob.solve(solver)` … |
| [I · Solver options (keyword arguments)](#sr-solveropts) | 13 entries: `msg`, `timeLimit` … |
| [J · Results: the LpSolveStats object](#sr-stats) | 12 entries: `stats.status`, `stats.status_str` … |
| [K · Status codes: LpSolveStatus](#sr-status) | 8 entries: `Optimal (1)`, `NotSolved (0)` … |
| [L · Values and utility functions](#sr-util) | 7 entries: `pulp.value()`, `pulp.valueOrDefault()` … |
| [M · Exceptions](#sr-errors) | 3 entries: `pulp.PulpError`, `pulp.PulpSolverError` … |
| [N · Python patterns used with PuLP](#sr-python) | 10 entries: `generator inside lpSum`, `loop for "for all" constraints` … |
| [O · Old syntax translated](#sr-legacy) | PuLP 2.x/3.x names and their PuLP 4 equivalents |
| [Alphabetical list](#sr-alpha) | every entry, A to Z |

:::note The shared example model
```syntaxcontext
```
In structures, `prob` is any problem, `v` any variable, `e` any expression, `c` any constraint, `stats` the object returned by `solve()`, and square brackets `[ ]` mark optional parts.
:::

## A · Importing PuLP and its constants {#sr-import}

Names that select the objective sense, variable types and constraint senses.

```syntaxref
import
```

## B · Creating and managing the problem {#sr-problem}

The `LpProblem` object holds the objective, the variables and the constraints.

```syntaxref
problem
```

## C · Saving, loading and exporting models {#sr-files}

Files let you inspect a model, send it to another solver, or rebuild it later.

```syntaxref
files
```

## D · Creating variables {#sr-vars}

In PuLP 4, variables are created **through the problem**. `lowBound`/`upBound` = `None` means no bound.

```syntaxref
vars
```

## E · Variable attributes and methods {#sr-varattr}

Everything you can read from, or do to, an `LpVariable`.

```syntaxref
varattr
```

## F · Building expressions {#sr-expr}

Arithmetic on variables builds linear expressions (`LpAffineExpression`), evaluated later by the solver.

```syntaxref
expr
```

## G · Constraints {#sr-cons}

A constraint is an expression compared with `<=`, `>=` or `==`; PuLP keeps a stored copy in the problem.

```syntaxref
cons
```

## H · Solving {#sr-solve}

`solve()` sends the model to a solver and returns an `LpSolveStats` object.

```syntaxref
solve
```

## I · Solver options (keyword arguments) {#sr-solveropts}

Pass these when creating a solver object, e.g. `pulp.COIN_CMD(msg=False, timeLimit=60)`. Not every solver accepts every option.

```syntaxref
solveropts
```

## J · Results: the LpSolveStats object {#sr-stats}

Returned by `solve()`. Check `has_solution` before reading values.

```syntaxref
stats
```

## K · Status codes: LpSolveStatus {#sr-status}

Compare with `stats.status == pulp.LpSolveStatus.Optimal`. A robust success test: `stats.has_solution and (stats.status == pulp.LpSolveStatus.Optimal or (stats.gap_rel or 0) <= 1e-6)`.

```syntaxref
status
```

## L · Values and utility functions {#sr-util}

Helpers for reading values and preparing data.

```syntaxref
util
```

## M · Exceptions {#sr-errors}

What PuLP raises and the usual causes.

```syntaxref
errors
```

## N · Python patterns used with PuLP {#sr-python}

Plain Python that appears in almost every model.

```syntaxref
python
```

## O · Old syntax translated {#sr-legacy}

Code written for PuLP 2.x and 3.x (most tutorials and research repositories) uses the names on the left. Chapter 10 explains the differences in detail.

```syntaxlegacy
```

## Alphabetical list {#sr-alpha}

Every entry in this reference, sorted by name (ignoring prefixes such as `prob.` and `pulp.`). Each line is a link; the number after the code is the page.

```syntaxalpha
```
