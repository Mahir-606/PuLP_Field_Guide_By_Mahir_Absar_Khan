## What you need

- **Python 3.12 or newer** for PuLP 4. Check with `python --version`. (If you are stuck on an older Python, see Section 2.5.)
- A place to run code: a terminal, VS Code, PyCharm, Jupyter, or Google Colab in a browser.
- About two minutes.

PuLP itself contains no solver. The recommended installation adds the open-source **CBC** solver, which every example in this book uses unless stated otherwise.

## Installing PuLP with the CBC solver

Open a terminal (Command Prompt or PowerShell on Windows) and run:

```bash
python -m pip install "pulp[cbc]"
```

The `[cbc]` part is an **extra**: it installs PuLP plus the `cbcbox` package, which contains a CBC executable that PuLP finds automatically. Quoting the whole argument avoids problems with shells that treat square brackets specially (zsh on macOS, for example).

To add the HiGHS solver as well (recommended: it is fast, and it reports dual values with the textbook sign for maximization problems), also run:

```bash
python -m pip install highspy
```

**In Jupyter or Google Colab**, put an exclamation mark in front of the command in a code cell, then restart the runtime if asked:

```bash
!pip install "pulp[cbc]" highspy
```

**With conda**, create a fresh environment with a recent Python first, then use pip inside it:

```bash
conda create -n opt python=3.13
conda activate opt
python -m pip install "pulp[cbc]" highspy
```

:::tip Use a virtual environment per project
`python -m venv .venv`, then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS/Linux), then install. Each project keeps its own PuLP version, which matters when you need old code to keep working (Chapter 10).
:::

## Checking that a solver is available

Run this short script. It prints the PuLP version and the solvers PuLP can actually use on your machine, then solves a one-line model.

```pulp
import pulp

print("PuLP version:", pulp.__version__)  #> Always record this in research logs and papers.
print("Available solvers:",  #> Only solvers that are installed **and** working.
      pulp.listSolvers(onlyAvailable=True))

prob = pulp.LpProblem("check", pulp.LpMaximize)
x = prob.add_variable("x", 0, 10)
prob += x
stats = prob.solve()  #> No solver given: PuLP uses CBC if available, otherwise the first solver it finds.
print("Solver used:", stats.solver,
      "| status:", stats.status_str, "| x =", x.value())
```

The lines between the solver list and the last line are CBC's **log**: what it read, the problem size and how it finished. Because no solver object was given, CBC ran with its default `msg=True`. Logs are useful when a model is slow or misbehaves (Section 7.7); pass `pulp.COIN_CMD(msg=False)` to hide them, as the rest of the book does. (CBC reports the objective as −10 because it internally minimizes the negated objective of a maximization problem; PuLP converts it back.)

If the list of available solvers is empty, PuLP raises `PulpError: No solver available` when you call `solve()`. Re-run the installation command with `[cbc]`, or install HiGHS.

## Other solvers

PuLP can drive many solvers through the same code. You only change the solver object passed to `solve()` (Chapter 7).

| Solver | PuLP class | Install | Notes |
|---|---|---|---|
| CBC | `COIN_CMD` | `pip install "pulp[cbc]"` | default open-source MILP solver |
| HiGHS | `HiGHS`, `HiGHS_CMD` | `pip install highspy` | fast open-source LP/MILP |
| GLPK | `GLPK_CMD`, `PYGLPK` | `glpsol` on PATH or `pulp[glpk]` | classic, slower on hard MILPs |
| SCIP | `SCIP_PY`, `SCIP_CMD` | `pulp[scip]` | strong open-source MILP |
| OR-Tools | `CPSAT`, `GLOP` | `pulp[ortools]` | CP-SAT for bounded integer models |
| Gurobi | `GUROBI`, `GUROBI_CMD` | `gurobipy` + licence | commercial; free academic licences |
| CPLEX | `CPLEX_PY`, `CPLEX_CMD` | `cplex` + licence | commercial; free academic edition |
| Xpress, MOSEK, COPT | `XPRESS_PY`, `MOSEK`, `COPT` | vendor packages | commercial |

To install all the open-source solvers at once: `python -m pip install "pulp[open_py]"`.

## If you need an older PuLP

PuLP 4 (2026) changed how variables are created and how results are reported, and it removed the bundled `PULP_CBC_CMD` solver. If you must run code written for PuLP 2.x or 3.x unchanged, or your Python is older than 3.12, install the last 3.x release in a separate environment:

```bash
python -m pip install "pulp<4"
```

Chapter 10 explains every difference and shows how to translate old code to PuLP 4.

## A reproducible project setup

For research code that you, your supervisor or a reviewer may need to re-run months later:

1. **Pin versions** in a `requirements.txt`: `pulp[cbc]==4.3.1`, `highspy==1.16.0`, plus pandas and NumPy versions.
2. **Fix random seeds** for any generated data (`numpy.random.default_rng(42)`).
3. **Record solver settings** (time limit, gap, threads) alongside results.
4. **Save the model** with `prob.writeLP("model.lp")` or `prob.toJson("model.json")` for important runs, so you can inspect exactly what was solved.
5. **Log the statistics** returned by `solve()` (`stats.toDict()` gives a dictionary you can store as JSON).
