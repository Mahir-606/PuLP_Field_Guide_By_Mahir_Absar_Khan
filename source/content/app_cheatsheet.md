### Setup and the six steps

```python
# pip install "pulp[cbc]" highspy
import pulp
prob = pulp.LpProblem("name", pulp.LpMinimize)         # or pulp.LpMaximize
x = prob.add_variable("x", lowBound=0)                 # continuous, x >= 0
n = prob.add_variable("n", 0, 10, cat="Integer")       # integer 0..10
y = prob.add_variable("y", cat="Binary")               # 0/1
X = prob.add_variable_dicts("X", items, lowBound=0)    # X[i]
S = prob.add_variable_dicts("S", (I, J), 0)            # S[i][j]
F = prob.add_variable_dict("F", (I, J), 0)             # F[i, j]
prob += pulp.lpSum(c[i] * X[i] for i in items)         # objective
prob += pulp.lpSum(X[i] for i in items) <= 100, "cap"  # named constraint
for j in J:
    prob += pulp.lpSum(S[i][j] for i in I) >= d[j], f"dem_{j}"
stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
if stats.has_solution:
    print(stats.status_str, stats.objective, x.value())
```

### Variables

| Task | Code |
|---|---|
| bounds / type | `lowBound=`, `upBound=`, `cat="Continuous" / "Integer" / "Binary"` |
| per-variable bounds or sparse sets | `{k: prob.add_variable(f"x_{k}", 0, ub[k]) for k in keys}` |
| value after solving | `v.value()`, `v.varValue`; reduced cost `v.dj` |
| warm start | `v.setInitialValue(val)` + `COIN_CMD(warmStart=True)` |
| fix / bounds | `v.fixValue()`, `v.bounds(lo, up)`, `v.lowBound = 0` |
| tests | `v.isBinary()`, `v.isInteger()`, `v.isFree()` |

### Expressions and constraints

| Task | Code |
|---|---|
| sum, weighted sum, filtered sum | `lpSum(xs)`, `lpSum(c[i]*x[i] for i in I)`, `lpSum(x[i] for i in I if cond)` |
| dot product | `lpDot(coefs, vars)` |
| constraint senses | `<=`, `>=`, `==` (never `<`, `>`, `!=`) |
| keep a handle | `c = prob.addConstraint(expr <= 5, "name")` |
| edit | `c.changeRHS(8)`, `c[x] = 2` |
| look up | `prob.get_constraint_by_name("name")`, `prob.constraints()` |
| after solving (LP) | `c.pi` (shadow price), `c.slack`, `c.value()` |
| value of anything | `pulp.value(expr)` |

### Solving and status

| Task | Code |
|---|---|
| CBC / HiGHS | `pulp.COIN_CMD(msg=False)`, `pulp.HiGHS(msg=False)` |
| limits | `timeLimit=60`, `gapRel=0.01`, `gapAbs=5`, `threads=4` |
| which solvers work? | `pulp.listSolvers(onlyAvailable=True)` |
| status | `stats.status_str`, `stats.status == pulp.LpSolveStatus.Optimal` |
| solution exists? | `stats.has_solution` |
| bound, gap, time | `stats.best_bound`, `stats.gap_rel`, `stats.time` |
| lexicographic objectives | `prob.sequentialSolve([obj1, obj2], solver=...)` |
| inspect / save | `print(prob)`, `prob.writeLP("m.lp")`, `prob.toJson("m.json")` |

### Linearization quick reference (Chapter 8)

| Rule | Constraints |
|---|---|
| $x > 0$ only if $y = 1$ | `x <= U*y` |
| if $y$ then $a x \le b$ | `a*x <= b + M*(1-y)` |
| minimize $\vert e\vert$ | `d >= e`, `d >= -e`, minimize `d` |
| minimize the maximum | `z >= f[i]` for all i, minimize `z` |
| $a \Rightarrow b$ | `a <= b` |
| at most $k$ of a set | `lpSum(y[i] for i in S) <= k` |
| $z = a$ AND $b$ | `z <= a`, `z <= b`, `z >= a + b - 1` |
| $w = y \cdot x$ ($y$ binary, $x \le U$) | `w <= U*y`, `w <= x`, `w >= x - U*(1-y)` |
| soft constraint | `expr <= b + d`, `d >= 0`, add `penalty*d` to the objective |
