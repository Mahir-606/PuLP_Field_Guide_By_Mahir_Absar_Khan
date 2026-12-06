## Calling solve() {#ix-solve}

### `stats = prob.solve(solver=None)`

Sends the model to a solver, waits, writes the solution values back into your variables and constraints, and returns an **`LpSolveStats`** object describing what happened.

- `prob.solve()` with no argument uses CBC if it is available, otherwise the first available solver. It prints the solver's log.
- `prob.solve(pulp.COIN_CMD(msg=False))` chooses CBC explicitly and hides the log. Being explicit is better for reproducible research.
- `prob.resolve(solver)` re-solves after changes; for most solvers it is the same as calling `solve` again.

After `solve` returns, read results with `var.value()`, `pulp.value(expression)`, `constraint.pi` and `constraint.slack`, **after checking that a solution exists** (Section 7.4).

:::v4 solve() returns statistics, not a number
In PuLP 2.x/3.x, `solve()` returned an integer status code and the problem had `prob.status`. In PuLP 4 it returns an `LpSolveStats` object, and the problem no longer has `status`, `sol_status`, `solutionTime` or `bestBound`. Use `stats.status`, `stats.status_str`, `stats.has_solution`, `stats.time` and `stats.best_bound` instead (Chapter 10).
:::

## Choosing a solver {#ix-solvers}

A **solver object** is created from a solver class with options, then passed to `solve()`. The same model runs on any solver.

| Class | Solver | Typical options |
|---|---|---|
| `pulp.COIN_CMD(...)` {#ix-coin-cmd} | CBC (command-line) | `msg`, `timeLimit`, `gapRel`, `gapAbs`, `threads`, `warmStart`, `options`, `keepFiles`, `logPath`, `presolve`, `cuts`, `maxNodes`, `randomSeed` |
| `pulp.HiGHS(...)` {#ix-highs} | HiGHS (Python API, `highspy`) | `msg`, `timeLimit`, `gapRel`, `gapAbs`, `threads`, `warmStart`, `logPath`, plus any HiGHS option as a keyword |
| `pulp.HiGHS_CMD(...)` | HiGHS (command-line) | `msg`, `timeLimit`, `gapRel`, `gapAbs`, `threads`, `options` |
| `pulp.GLPK_CMD(...)` | GLPK | `msg`, `timeLimit`, `options` |
| `pulp.SCIP_PY(...)`, `pulp.SCIP_CMD(...)` | SCIP | `msg`, `timeLimit`, `gapRel`, … |
| `pulp.GUROBI(...)`, `pulp.CPLEX_PY(...)` | commercial | `msg`, `timeLimit`, `gapRel`, solver-specific parameters |

Helper functions:

| Call | Meaning |
|---|---|
| `pulp.listSolvers(onlyAvailable=True)` {#ix-listsolvers} | names of solvers that are installed and working |
| `pulp.listSolvers()` | all solver interfaces PuLP knows about |
| `pulp.getSolver("HiGHS", msg=False)` {#ix-getsolver} | create a solver from its name, handy for command-line options or config files |

:::v4 PULP_CBC_CMD is gone
PuLP 2.x/3.x shipped CBC inside the package as `PULP_CBC_CMD`. PuLP 4 removed it: install `pulp[cbc]` and use `COIN_CMD`, which accepts the same arguments. Replace `PULP_CBC_CMD(msg=0)` with `COIN_CMD(msg=False)`.
:::

## Solver options you will actually use {#ix-solver-options}

| Option | Meaning | Example |
|---|---|---|
| `msg` | print the solver log (`True`) or not (`False`) | `msg=False` |
| `timeLimit` | stop after this many seconds and return the best solution found | `timeLimit=300` |
| `gapRel` | stop when the relative gap is at most this value (0.01 = 1%) | `gapRel=0.005` |
| `gapAbs` | stop when the absolute gap (objective units) is at most this value | `gapAbs=10` |
| `threads` | number of CPU threads | `threads=4` |
| `warmStart` | use values set with `setInitialValue` as a starting solution | `warmStart=True` |
| `logPath` | write the solver log to a file | `logPath="run.log"` |
| `keepFiles` | keep the temporary model and solution files (debugging) | `keepFiles=True` |
| `options` | extra solver-specific command-line options (list of strings) | `options=["presolve on"]` |
| `randomSeed` (CBC) | make runs reproducible when ties are broken randomly | `randomSeed=42` |

```pulp
import pulp, random

random.seed(0)
w = [random.randint(10, 60) for _ in range(40)]
v = [random.randint(10, 90) for _ in range(40)]
prob = pulp.LpProblem("knap", pulp.LpMaximize)
x = prob.add_variable_dicts("x", range(40), cat="Binary")
prob += pulp.lpSum(v[i] * x[i] for i in range(40))
prob += pulp.lpSum(w[i] * x[i] for i in range(40)) <= 400

configs = {  #> Same model, three different solver configurations.
    "CBC default": pulp.COIN_CMD(msg=False),
    "CBC 5% gap": pulp.COIN_CMD(msg=False, gapRel=0.05),
    "HiGHS 10 s": pulp.HiGHS(msg=False, timeLimit=10),
}
for name, solver in configs.items():
    st = prob.solve(solver)
    print(f"{name:11s} {st.status_str:9s}"
          f" obj={st.objective:5.0f}"
          f" bound={st.best_bound:7.1f}"
          f" t={st.time:.2f}s")
```

## Status codes and checking for success {#ix-status}

`stats.status` is a member of the **`LpSolveStatus`** enumeration (an integer enum), and `stats.status_str` is its name.

| `LpSolveStatus` | Value | Meaning | Solution available? |
|---|---|---|---|
| `Optimal` | 1 | proven optimal | yes |
| `NotSolved` | 0 | solve not called or not finished | no |
| `Infeasible` | −1 | no solution satisfies all constraints | no |
| `Unbounded` | −2 | objective can improve without limit | no |
| `Undefined` | −3 | solver could not decide (often numerical trouble) | check `has_solution` |
| `TimeLimit` | −4 | stopped at the time limit | maybe (check `has_solution`) |
| `MemoryLimit`, `NodeLimit`, `IterationLimit`, `SolutionLimit` | −5, −6, −8, −9 | stopped at another limit | maybe |
| `GapLimit` | −7 | stopped because the gap tolerance was reached | yes |
| `Interrupted`, `Stopped`, `NumericalError` | −10, −11, −12 | stopped for other reasons | maybe |

:::key `has_solution` is the first thing to check
`stats.has_solution` is `True` whenever a feasible solution is available, whatever the reason for stopping. Variable values are meaningless when it is `False`.
:::

:::warn `GapLimit` versus `Optimal` with CBC
In PuLP 4.3.1, when CBC reports "Optimal (within gap tolerance)", PuLP returns `GapLimit`, even with `gapRel=0` and a final gap of zero (Examples H08, H10). So do not test only `status == Optimal`. A robust check:

`ok = stats.has_solution and (stats.status == pulp.LpSolveStatus.Optimal or (stats.gap_rel is not None and stats.gap_rel <= 1e-6))`

For pure LPs and for HiGHS, `Optimal` is reported as usual.
:::

### The LpSolveStats object {#ix-lpsolvestats}

| Field | Meaning |
|---|---|
| `status`, `status_str` | stop reason (enum member) and its name |
| `has_solution` | whether a feasible solution is available |
| `objective` | objective value of the returned solution |
| `best_bound` | proven bound on the optimal value (for MIPs) |
| `gap_rel`, `gap_abs` | relative and absolute optimality gap |
| `time`, `cpu_time` | wall-clock and CPU seconds |
| `solver` | which solver ran |
| `num_variables`, `num_constraints`, `is_mip` | size and type of the solved model |
| `nodes`, `root_time`, `solver_version`, `solver_status` | parsed from the log (CBC, CPLEX, Gurobi, CP-SAT) |
| `toDict()`, `toJson(path)` | everything above as a dict or JSON file for your experiment logs |

```pulp
import pulp

prob = pulp.LpProblem("stats", pulp.LpMinimize)
x = prob.add_variable("x", 0, cat="Integer")
y = prob.add_variable("y", 0, cat="Integer")
prob += 4*x + 5*y
prob += 3*x + 4*y >= 25
st = prob.solve(pulp.COIN_CMD(msg=False))

print(st)  #> `print(stats)` gives a compact summary.
ok = st.has_solution and (
    st.status == pulp.LpSolveStatus.Optimal
    or (st.gap_rel is not None and st.gap_rel <= 1e-6))  #> The robust success test from the warning above.
print("success:", ok, "| status value:", int(st.status),
      "| name:", pulp.LpSolveStatus(int(st.status)).name)  #> Convert a stored integer code back to a name.
```

## Reading results {#ix-reading}

| Call | Gives |
|---|---|
| `var.value()` or `var.varValue` | a variable's value (`None` before solving) |
| `pulp.value(x)` {#ix-value} | the value of a variable, an expression, or a plain number (returned unchanged) |
| `pulp.value(prob.objective)` or `stats.objective` | the objective value |
| `con.value()` | constraint left side minus right side at the solution |
| `con.pi`, `con.slack`, `var.dj` | duals, slacks, reduced costs (LPs only, Section 1.8) |

A pattern used throughout the book collects results into a pandas DataFrame, ready for plotting, tables in a paper, or `to_csv`:

```pulp
import pandas as pd
import pulp

cost = {("P1", "A"): 4, ("P1", "B"): 6, ("P2", "A"): 5,
        ("P2", "B"): 3}
prob = pulp.LpProblem("toDF", pulp.LpMinimize)
x = prob.add_variable_dicts("x", cost, 0)
prob += pulp.lpSum(cost[k] * x[k] for k in cost)
prob += x["P1", "A"] + x["P2", "A"] >= 30
prob += x["P1", "B"] + x["P2", "B"] >= 20
prob += x["P1", "A"] + x["P1", "B"] <= 35
prob.solve(pulp.COIN_CMD(msg=False))

rows = [{"plant": p, "city": c, "qty": v.value(),  #> One row per variable: index values, solution value and cost.
         "unit_cost": cost[p, c]}
        for (p, c), v in x.items()]
df = pd.DataFrame(rows)
df["cost"] = df["qty"] * df["unit_cost"]
print(df[df["qty"] > 0])  #> Keep only routes that are used.
table = df.pivot(index="plant", columns="city",
                 values="qty")
print(table)  #> A plant × city table for a report.
```

## Several objectives: sequentialSolve {#ix-sequentialsolve}

### `prob.sequentialSolve(objectives, absoluteTols=None, relativeTols=None, solver=None)`

Optimizes a list of objectives **lexicographically**: first the first objective; then the second, subject to the first staying at its optimum (within a tolerance); and so on. It returns a list of `LpSolveStats`, one per objective. All objectives use the problem's sense, so negate an objective to maximize it in a minimization problem.

```pulp
import pulp

prob = pulp.LpProblem("lexi", pulp.LpMinimize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += x + y >= 4, "demand"
prob += x <= 3, "x_cap"
cost = x + y  #> Priority 1: total quantity (cost); many optimal solutions tie.
pref = -x  #> Priority 2: among the cheapest, prefer as much x as possible (negated because we minimize).
cbc = pulp.COIN_CMD(msg=False)
results = prob.sequentialSolve([cost, pref], solver=cbc)
print([r.status_str for r in results],
      x.value(), y.value())
print("constraints now:", prob.numConstraints())  #> `sequentialSolve` adds constraints that hold earlier objectives at their optima; they stay in the problem.
```

For trade-off curves (rather than strict priorities), use the weighted-sum or epsilon-constraint loops of Example M07.

## Logs, files and reproducibility {#ix-logs}

- **Logs.** `msg=True` prints the solver's progress: LP relaxation value, nodes, incumbents, gap and time. `logPath="run.log"` saves it. Read logs when a model is slow: if the gap closes quickly but proving optimality takes forever, a slightly larger `gapRel` may be acceptable; if no incumbent is found for a long time, a warm start helps.
- **Files.** With `keepFiles=True`, CBC's input (`.mps`) and output (`.sol`) files are kept for inspection.
- **Reproducibility.** Fix `threads` and, for CBC, `randomSeed`; record the PuLP and solver versions (`pulp.__version__`, `stats.solver_version`); save `stats.toDict()` with every result.
