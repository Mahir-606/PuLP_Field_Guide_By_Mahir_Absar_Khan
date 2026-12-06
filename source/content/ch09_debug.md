## When the status is not Optimal {#ix-debug-status}

Work through this checklist from the top. Most problems are found in the first three steps.

:::stuck Status checklist
1. **Print the status and `has_solution`.** Never read variable values before this.
2. **`print(prob)`** (or `prob.writeLP("debug.lp")`) and read it aloud. Look for a flipped sign, a wrong coefficient, a constraint added twice, or a "constraint" that became the objective (Section 4.2).
3. **Check variable bounds.** A missing `lowBound=0` allows negative values (often → unbounded); a too-small `upBound` causes infeasibility.
4. **Check units and data.** Is demand in kg but capacity in tonnes? Is total supply at least total demand?
5. **Shrink the instance.** Solve with 2 products and 2 periods, a case you can check by hand.
6. **If infeasible:** soften the constraints to find the conflict (Section 9.2).
7. **If unbounded:** look for a missing constraint or bound (Section 9.3).
8. **If `TimeLimit`:** look at the gap; then see Section 9.4.
:::

## Diagnosing infeasibility {#ix-infeasible}

"Infeasible" means the rules contradict each other, and the solver usually cannot tell you which ones. The most practical technique is to **soften** every suspect constraint with a non-negative violation variable, minimize total violation, and see which violations are positive. Those constraints are in conflict.

```pulp
import pulp

def build(soft):  #> The same staffing model, built hard or softened.
    prob = pulp.LpProblem("staff", pulp.LpMinimize)
    x = prob.add_variable_dicts("x", "ABC", 0, 10)  #> A string is iterable: its letters "A", "B", "C" become the indices.
    rules = {  #> Each rule: (expression, sense, right-hand side).
        "budget": (20*x["A"] + 25*x["B"] + 30*x["C"],
                   "<=", 400),
        "coverage": (x["A"] + x["B"] + x["C"], ">=", 22),
        "seniors": (x["C"], ">=", 6),
        "max_A": (x["A"], "<=", 4),
    }
    viol = {}
    for name, (lhs, sense, rhs) in rules.items():
        v = 0
        if soft:  #> A violation variable per rule when softened.
            v = prob.add_variable(f"viol_{name}", 0)
        viol[name] = v
        if sense == "<=":
            prob += lhs - v <= rhs, name
        else:
            prob += lhs + v >= rhs, name
    prob += pulp.lpSum(viol.values()) if soft else 0  #> Softened model: minimize total violation.
    return prob, viol

prob, _ = build(soft=False)
st = prob.solve(pulp.COIN_CMD(msg=False))
print("hard model:", st.status_str)
prob, viol = build(soft=True)
prob.solve(pulp.COIN_CMD(msg=False))
for name, v in viol.items():
    if v.value() > 1e-6:
        print(f"  '{name}' violated by {v.value():g}")
```

The cheapest way to restore feasibility is to fall 6.4 staff short of the coverage rule. That pinpoints the conflict: with at most 4 of the cheapest type A and at least 6 seniors (type C), the budget of 400 pays for only 15.6 staff (4 × 20 + 6 × 30 = 260, and the remaining 140 buys 5.6 of type B), not 22. The conflicting set is {budget, coverage, seniors, max_A}; softening reports one way out, and weights on the violations let you choose which rule should give way. Now you can decide which rule to relax, or report the shortfall as a finding. In a research setting, the size of each violation is itself useful information. Use weights on the violation variables if some rules are more important than others.

:::tip Find the smallest conflicting set
For large models, repeatedly drop constraints whose violation is zero and re-solve until every remaining constraint is needed. The result is an approximate **irreducible infeasible subsystem** (IIS). Commercial solvers (Gurobi, CPLEX) compute an IIS directly.
:::

## Unbounded models {#ix-unbounded}

An unbounded status nearly always means something is missing:

- a variable without a bound (most often a forgotten `lowBound=0`, so a "cost" variable runs to $-\infty$);
- a maximization with no capacity constraint on some profitable activity;
- a sign error that turns a cost into a profit.

Find the culprit by adding a large temporary bound to every variable (for example `upBound=1e6`, `lowBound=-1e6`), solving, and looking for variables that sit **at** these artificial bounds.

## Making slow models faster {#ix-performance}

In rough order of payoff:

1. **Check the gap.** If the log shows a good incumbent and a slowly moving bound, a `gapRel` of 0.5–1% or a time limit may be entirely acceptable, and you can report the gap.
2. **Tighten the formulation.** Use the smallest valid big-M values; add valid inequalities that link binaries to continuous variables more tightly ($x_{ij} \le d_j y_i$ instead of only $\sum_j x_{ij} \le K y_i$); prefer disaggregated forms of linking constraints. A tighter LP relaxation means a smaller search tree.
3. **Break symmetry** among interchangeable resources (Section 8.12).
4. **Shrink the model.** Create variables only for meaningful combinations (sparse index sets); prune obviously useless options (Example H10 keeps only the 25 nearest candidates); aggregate time periods or customers where the decision does not need the detail.
5. **Give a warm start** from a heuristic with `setInitialValue` and `warmStart=True` (Examples M08, H10).
6. **Try another solver.** HiGHS is often faster than CBC on LPs and many MILPs; commercial solvers (free for academics) are faster still on hard models. Changing one line is enough.
7. **Decompose.** Add constraints lazily in a loop (Example H01), generate columns (H09), or split the problem by scenario or period.

Build time matters too. Use `lpSum` with generators, never `+=` inside loops over terms, and build lookup structures (`defaultdict(list)`) once instead of filtering a big list inside every constraint (Example R03).

## Numerical trouble {#ix-numerics}

Solvers work in floating point with tolerances around 10⁻⁶ to 10⁻⁹. Symptoms of numerical trouble include "integer" variables with values such as 0.9999997, constraints that look slightly violated, a status of `Undefined` or `NumericalError`, and results that change when the data are reordered.

- **Scale the data.** Express money in thousands, quantities in tonnes rather than grams, so that coefficients lie roughly between 0.001 and 10,000.
- **Avoid huge big-M values** (Section 8.1). With M = 10⁹ and a tolerance of 10⁻⁹, a binary at 10⁻⁹ "switches on" a whole unit of the constraint.
- **Round when reading.** Use `round(v.value())` for integers and tolerances (`> 1e-6`, `> 0.5`) for comparisons, never `== 0` or `== 1`.

## Error messages and what they mean {#ix-errors}

These messages were produced with PuLP 4.3.1 while writing this book.

| Message | Cause | Fix |
|---|---|---|
| `TypeError: LpVariable.__init__() takes 2 positional arguments …` | creating `LpVariable(...)` directly (PuLP 2/3 style) | `prob.add_variable(...)` (Section 5.1) |
| `AttributeError: module 'pulp' has no attribute 'PULP_CBC_CMD'` | old solver name | `pulp.COIN_CMD(...)` and `pip install "pulp[cbc]"` |
| `AttributeError: module 'pulp' has no attribute 'LpStatus'` | old status dictionary | `stats.status_str` (Section 7.4) |
| `TypeError: 'method' object is not subscriptable` | `prob.constraints["name"]` | `prob.get_constraint_by_name("name")` |
| `PulpError: No solver available` | no solver installed | `pip install "pulp[cbc]"` or `highspy` (Chapter 2) |
| `PulpSolverError: PuLP: cannot execute glpsol` | a solver class was chosen whose program is not installed | install it, or check `pulp.listSolvers(onlyAvailable=True)` |
| `PulpError: Repeated variable names: {('v', 2)}` | two variables with the same name (raised at solve time) | unique names, e.g. include indices |
| `PulpError: Repeated constraint names: {('lim', 2)}` | two constraints with the same name | unique names |
| `TypeError: '<=' not supported between instances of 'LpAffineExpression' and 'numpy.int64'` | a NumPy **integer** on the right-hand side | convert: `int(v)` or `array.tolist()` |
| `TypeError: Non-constant expressions cannot be multiplied` | variable × variable | Section 8.8 |
| `TypeError: bad operand type for abs()` | `abs()` of a variable | Section 8.2 |
| `TypeError: '<' not supported …` | strict inequality | use `<=` |
| `TypeError: cannot pickle 'builtins.Model' object` | pickling or multiprocessing a problem | `toDict()` / JSON (Section 4.5) |
| `UserWarning: Overwriting previously set objective.` | a second plain expression added with `+=` | check for a missing `<=`, or use `setObjective` deliberately |
| `TypeError: unsupported format string passed to NoneType.__format__` | printing `v.value()` with a format when there is no solution | check `stats.has_solution` first |
| `KeyError: ('A', 'B')` | accessing a variable that was never created (sparse sets, typos, nested vs flat dict) | check how the family was created (Section 5.4) |

:::warn Silent mistakes (no error message)
- `if x >= 3:` on a variable is always true (Section 6.7).
- Variables from two different problems can be silently mixed into a wrong expression in 4.3.1 (Section 4.4).
- `lpSum` of (variable, coefficient) pairs adds the coefficients as constants (Section 6.2).
- A forgotten `lowBound=0` leaves a variable free to go negative.
- NumPy **floats** work as coefficients and right-hand sides, but NumPy **integers** on the right-hand side raise an error, so code can work with one dataset and fail with another.
:::

## Inspecting what you built {#ix-inspecting}

- `print(prob)` for small models; `prob.writeLP("m.lp")` for anything larger (open it in a text editor and search for a constraint name).
- `prob.numVariables()`, `prob.numConstraints()`: compare with what you expect from the formulation (e.g. $|I| \times |J|$ assignment variables).
- `for c in prob.constraints()[:5]: print(c.name, c)` to spot-check a family.
- After solving, check a few constraints by hand with `c.value()` and `c.slack`.
- For integer models, solve the LP relaxation too (change `cat` or relax by hand): if the LP is infeasible, so is the MIP, and the cause is in the linear structure rather than integrality.
