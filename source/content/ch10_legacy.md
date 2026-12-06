## Why this chapter exists

PuLP 4 was released in 2026 with a new compiled core and a cleaner interface. Almost everything written before then (textbooks, course notes, Stack Overflow answers, GitHub repositories and the code behind the research papers in Part VI) uses the PuLP 2.x/3.x style. You will read such code constantly. This chapter lets you recognise the old style instantly and translate it in minutes.

How to tell which style a piece of code uses:

| If you see… | it is… |
|---|---|
| `LpVariable("x", …)`, `LpVariable.dicts(…)`, `PULP_CBC_CMD`, `LpStatus[prob.status]` | PuLP 2.x / 3.x style |
| `prob.add_variable(…)`, `prob.add_variable_dicts(…)`, `COIN_CMD`, `stats.status_str` | PuLP 4 style |

Check your installed version with `import pulp; print(pulp.__version__)`.

## The translation table {#ix-legacy-table}

| PuLP 2.x / 3.x | PuLP 4 | Notes |
|---|---|---|
| `x = LpVariable("x", 0, 10)` | `x = prob.add_variable("x", 0, 10)` | create the problem first |
| `LpVariable.dicts("x", I, 0)` | `prob.add_variable_dicts("x", I, 0)` | same arguments |
| `LpVariable.dict("x", I, 0)` | `prob.add_variable_dict("x", I, 0)` | |
| `LpVariable.matrix("x", I, 0)` | `prob.add_variable_matrix("x", I, 0)` | |
| `prob.addVariable(x)`, `prob.addVariables(xs)` | (not needed) | variables belong to their problem from creation |
| `LpVariable(..., e=...)`, `LpConstraintVar` | `prob.add_column(...)` | column-wise modelling |
| `LpAffineExpression({x: 1, y: 2})` | `LpAffineExpression.from_dict({x: 1, y: 2})` | also `.from_list(...)` |
| `LpConstraint(e, LpConstraintLE, "c", 10)` | `prob += e <= 10, "c"` | |
| `prob.constraints["c"]` | `prob.get_constraint_by_name("c")` | |
| `for n, c in prob.constraints.items():` | `for c in prob.constraints(): c.name` | `constraints()` is a method returning a list |
| `status = prob.solve(...)` | `stats = prob.solve(...)` | returns `LpSolveStats` |
| `LpStatus[prob.status]` | `stats.status_str` | `"Not Solved"` became `"NotSolved"` |
| `prob.status == LpStatusOptimal` | `stats.status == LpSolveStatus.Optimal` | integer comparisons still work |
| `prob.sol_status`, `LpSolution…` | `stats.has_solution` | |
| `prob.solutionTime` | `stats.time` (and `stats.cpu_time`) | |
| `prob.bestBound` | `stats.best_bound` | |
| `PULP_CBC_CMD(msg=0, timeLimit=60)` | `COIN_CMD(msg=False, timeLimit=60)` | install `pulp[cbc]` |
| `getSolver("PULP_CBC_CMD")` | `getSolver("COIN_CMD")` | |
| `from pulp.apis.coin_api import …` | `from pulp.apis.coin import …` | the `_api` suffix was dropped |
| `makeElasticSubProblem(...)`, `FixedElasticSubProblem` | explicit deviation variables | Section 8.11 |
| `prob.extend(...)` | add constraints explicitly | |
| `pickle.dumps(prob)` | `prob.toDict()` / `prob.toJson(...)` | |
| `prob.copy()` shares variables | `prob.copy()` copies variables | fetch them with `variablesDict()` |
| `y.cat == "Binary"` | `y.isBinary()` | binaries report `"Integer"` |

:::warn "Optimal" is stricter in PuLP 4
In 2.x/3.x, a time-limited CBC run that found a feasible solution often reported `Optimal`. PuLP 4 reports the real stop reason (`TimeLimit`, `GapLimit`, …). Code that accepted "Optimal" after a time limit must now test `stats.has_solution` (Section 7.4).
:::

## The same model in both styles

Here is a typical piece of older code, as you might find it in a repository accompanying a paper. It is shown for reading only.

```pulp-static
from pulp import *                                     #> Star imports were common in old tutorials.

prob = LpProblem("production", LpMaximize)
make = LpVariable.dicts("make", ["A", "B"], lowBound=0,  #> Old: variables created by the class, not the problem.
                        cat=LpInteger)
prob += 3*make["A"] + 5*make["B"], "profit"
prob += 2*make["A"] + 4*make["B"] <= 40, "machine_hours"
prob += make["A"] + make["B"] <= 15, "labour"
prob.solve(PULP_CBC_CMD(msg=0, timeLimit=30))          #> Old bundled CBC.
print(LpStatus[prob.status], value(prob.objective))    #> Old: status code on the problem plus a lookup dict.
if prob.status == LpStatusOptimal:
    print(prob.constraints["labour"].slack)            #> Old: constraints stored in a dict.
```

And the PuLP 4 translation, which runs:

```pulp
import pulp

prob = pulp.LpProblem("production", pulp.LpMaximize)
make = prob.add_variable_dicts(  #> New: the problem creates its variables.
    "make", ["A", "B"], lowBound=0, cat=pulp.LpInteger)
prob += 3*make["A"] + 5*make["B"], "profit"
prob += 2*make["A"] + 4*make["B"] <= 40, "machine_hours"
prob += make["A"] + make["B"] <= 15, "labour"
solver = pulp.COIN_CMD(msg=False, timeLimit=30)  #> New: CBC through `COIN_CMD`.
stats = prob.solve(solver)
print(stats.status_str, stats.objective)  #> New: status and objective from the returned statistics.
if stats.has_solution:
    print(prob.get_constraint_by_name("labour").slack)  #> New: look constraints up by name.
```

Only five kinds of change were needed: variable creation, the solver name, reading the status, checking for a solution, and looking up a constraint. That is typical; most translations take a few minutes.

## Running old code unchanged

Sometimes you need to reproduce a paper's results exactly with the code as published. Create a separate virtual environment and install the version the paper used (papers often state it, e.g. "PuLP 2.7.0"):

```bash
python -m venv old_pulp
source old_pulp/bin/activate        # Windows: old_pulp\Scripts\activate
python -m pip install "pulp==2.7.0"
python paper_code.py
```

PuLP 2.x includes its own CBC binary, so no separate solver installation is needed. If the exact version will not install on your Python, `pip install "pulp<4"` gives the latest 3.x release, which runs nearly all 2.x code.

:::tip A tiny compatibility helper
If a script must run on both old and new PuLP (for example, shared lab code during a transition), isolate the differences in two helper functions and use them everywhere:
:::

```pulp-static
import pulp

V4 = hasattr(pulp.LpProblem, "add_variable")           #> True on PuLP 4.

def var_dicts(prob, name, idx, **kw):                   #> Create a family of variables in either version.
    if V4:
        return prob.add_variable_dicts(name, idx, **kw)
    return pulp.LpVariable.dicts(name, idx, **kw)

def solve(prob, **kw):                                  #> Solve with CBC and return (status_name, has_solution).
    if V4:
        st = prob.solve(pulp.COIN_CMD(**kw))
        return st.status_str, st.has_solution
    code = prob.solve(pulp.PULP_CBC_CMD(**kw))
    return pulp.LpStatus[code], code == 1
```

## Reading research code: a checklist

When you open the code accompanying a paper:

1. **Find the version.** Look in `requirements.txt`, the paper's methods section or the import lines. Old-style names identify 2.x/3.x code immediately.
2. **Find the six steps** of Chapter 3: data loading, problem creation, variables, objective, constraints, solve. Long scripts become readable once you locate these blocks.
3. **Map variables to the paper's notation.** Write a two-column list: paper symbol ↔ Python name. Mismatches between paper and code are common and worth knowing about.
4. **Check the solver settings.** Time limits and gap tolerances affect results, and older PuLP may have reported time-limited runs as "Optimal".
5. **Re-run on a small instance** before scaling up, and compare with the paper's reported values, as we did for the nurse-scheduling (R02) and biscuit (R06) studies.
