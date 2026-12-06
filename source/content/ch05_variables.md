## Creating one variable {#ix-add-variable}

### `prob.add_variable(name, lowBound=None, upBound=None, cat="Continuous")`

Creates a decision variable that belongs to `prob` and returns it.

| Argument | Meaning | Default |
|---|---|---|
| `name` | variable name used in printouts, files and solver logs | required |
| `lowBound` | smallest allowed value; `None` means $-\infty$ | `None` |
| `upBound` | largest allowed value; `None` means $+\infty$ | `None` |
| `cat` | category: `"Continuous"`, `"Integer"` or `"Binary"` | `"Continuous"` |

```pulp
import pulp

prob = pulp.LpProblem("vars", pulp.LpMinimize)
x = prob.add_variable("x", lowBound=0)  #> Continuous, x ≥ 0: the most common case.
n = prob.add_variable("n", 0, 10, cat="Integer")  #> Arguments can also be given by position: name, lowBound, upBound, cat.
b = prob.add_variable("open", cat=pulp.LpBinary)  #> Binary: bounds 0 and 1 are set automatically.
f = prob.add_variable("free")  #> No bounds at all: a **free** variable (can be negative).
for v in (x, n, b, f):
    print(f"{v.name:5s} cat={v.cat:10s} "
          f"bounds=[{v.lowBound}, {v.upBound}]")
```

:::warn The default lower bound is minus infinity
A variable created without `lowBound` can be **negative**. Many models need `lowBound=0`; forgetting it is a classic cause of strange or unbounded results. Note also that in PuLP 4 unset bounds are reported as `-inf` and `inf`.
:::

:::v4 Variables are created by the problem
In PuLP 2.x and 3.x you wrote `x = LpVariable("x", lowBound=0)` and the variable joined a problem when first used. In PuLP 4, `LpVariable(...)` raises a `TypeError`; the problem must exist first and creates its variables. Helper functions therefore receive the problem as an argument: `def make_vars(prob, items): return prob.add_variable_dicts(...)`.
:::

## Variable categories and bounds {#ix-categories}

| Constant | String | Meaning |
|---|---|---|
| `pulp.LpContinuous` {#ix-lpcontinuous} | `"Continuous"` | any real number within the bounds |
| `pulp.LpInteger` {#ix-lpinteger} | `"Integer"` | whole numbers within the bounds |
| `pulp.LpBinary` {#ix-lpbinary} | `"Binary"` | 0 or 1 (an integer variable with bounds 0 and 1) |

Typical choices:

- **Quantities that can be fractional** (kilograms, hours, dollars, tonnes): continuous with `lowBound=0`.
- **Counts of indivisible things** (vehicles, workers, batches): integer with `lowBound=0`.
- **Yes/no decisions** (open a site, assign a task, select a project): binary.
- **Quantities that can be negative** (net cash flow, deviation, temperature change): free or with a negative lower bound.

Put simple limits into the bounds (`upBound=capacity`) rather than separate constraints: solvers treat bounds more efficiently, and the model is shorter.

:::tip Binary variables report "Integer"
In PuLP 4, binary variables are stored as integers with bounds 0 and 1, so `b.cat` returns `"Integer"`. To test whether a variable is binary, use `b.isBinary()`.
:::

## Families of variables: add_variable_dicts {#ix-add-variable-dicts}

Real models need one variable per product, per arc, per day. Create them all at once.

### `prob.add_variable_dicts(name, indices, lowBound=None, upBound=None, cat="Continuous")`

Returns a **dictionary** of variables keyed by the index values. With a tuple of several index lists, it returns a **nested** dictionary.

```pulp
import pulp

prob = pulp.LpProblem("families", pulp.LpMinimize)
foods = ["rice", "lentils", "milk"]
x = prob.add_variable_dicts("x", foods, lowBound=0)  #> One index list → flat dict `x["rice"]`.
print(x)
plants, cities = ["P1", "P2"], ["A", "B", "C"]
ship = prob.add_variable_dicts("ship", (plants, cities), 0)  #> A tuple of two lists → nested dict `ship["P1"]["B"]`.
print(ship["P1"])
days = prob.add_variable_dicts("on", range(3),
                               cat="Binary")  #> `range` works as an index list.
print(days)
arcs = [("A", "B"), ("B", "C")]
y = prob.add_variable_dicts("y", arcs, 0)  #> A list of tuples gives tuple keys (with uglier names).
print(y)
```

Notes on the generated names: PuLP joins the base name and the index values with underscores (`ship_P1_B`). With tuple keys, the name contains the tuple's text (`y_('A',_'B')`); this is harmless but untidy, so prefer separate index lists or build names yourself (next section).

## add_variable_dict, add_variable_matrix and comprehensions {#ix-add-variable-dict}

| Method | Returns | Access | Best for |
|---|---|---|---|
| `add_variable_dicts(name, (I, J))` | nested dict | `x[i][j]` | grouped access: `x[i].values()` = all variables of `i` |
| `add_variable_dict(name, (I, J))` | flat dict with tuple keys | `x[i, j]` | looping over all pairs: `for (i, j), v in x.items()` |
| `add_variable_matrix(name, (I, J))` {#ix-add-variable-matrix} | nested **lists** | `x[a][b]` with integer positions | matrix-style code with NumPy-like indexing |
| dict comprehension calling `add_variable` | anything you design | as designed | per-variable bounds, sparse index sets, custom names |

```pulp
import pulp

prob = pulp.LpProblem("forms", pulp.LpMinimize)
flat = prob.add_variable_dict("a", (["r1", "r2"], [1, 2]),
                              0)  #> Flat dict with every (row, col) combination as a key.
print(flat)
mat = prob.add_variable_matrix("m", (range(2), range(3)),
                               0)  #> Lists of lists: `mat[1][2]`.
print(mat)
cap = {("Dhaka", "Khulna"): 300,
       ("Khulna", "Jessore"): 120}
link = {(i, j): prob.add_variable(f"link_{i}_{j}", 0, c)  #> Comprehension: each variable gets its **own** upper bound and a clean name; only existing arcs get variables.
        for (i, j), c in cap.items()}
print(link, link[("Khulna", "Jessore")].upBound)
```

The comprehension form is the most flexible, and it is the right tool for **sparse** models where only some index combinations exist (Examples M05, R01, R03).

## Attributes and methods of a variable {#ix-variable-attrs}

| Attribute or method | Meaning |
|---|---|
| `v.name` | the variable's name |
| `v.lowBound`, `v.upBound` | current bounds (`-inf`/`inf` if unset); can be assigned |
| `v.cat` | `"Continuous"` or `"Integer"` (binaries report `"Integer"`) |
| `v.value()` {#ix-value-method} | value in the last solution, or `None` before solving |
| `v.varValue` {#ix-varvalue} | the same value as an attribute |
| `v.valueOrDefault()` | the value, or a default (0, or the nearest bound) if none |
| `v.roundedValue()` | value rounded to the nearest integer if very close to one |
| `v.dj` {#ix-dj} | reduced cost after solving an LP (Section 1.8) |
| `v.isBinary()`, `v.isInteger()`, `v.isFree()`, `v.isFixed()` | type and bound checks |
| `v.bounds(low, up)` | set both bounds at once |
| `v.positive()` | set the lower bound to 0 |
| `v.setInitialValue(val)` {#ix-setinitialvalue} | starting value for a warm start (with `warmStart=True`, Example M08) |
| `v.fixValue()` {#ix-fixvalue} | fix the variable at its current value (both bounds equal to it) |
| `v.unfixValue()` | intended to undo `fixValue` (see the note below) |

```pulp
import pulp

prob = pulp.LpProblem("attrs", pulp.LpMaximize)
x = prob.add_variable("x", 0, 5, cat="Integer")
y = prob.add_variable("y", 0)
prob += 3*x + 2*y
prob += x + y <= 7.5, "limit"
print("before solve:", x.value())  #> `None`: no solution yet.
prob.solve(pulp.COIN_CMD(msg=False))
print("after solve :", x.value(), x.varValue, y.value())
print("checks      :", x.isInteger(), x.isBinary(),
      y.isFree())

x.fixValue()  #> Fix x at its solved value (5)…
y.upBound = 1  #> …tighten y's bound directly…
prob.solve(pulp.COIN_CMD(msg=False))  #> …and re-solve the restricted model.
print("x fixed     :", x.value(), y.value(), x.isFixed())
x.bounds(0, 5)  #> Restore x's original bounds explicitly.
print("restored    :", x.lowBound, x.upBound)
```

:::warn `unfixValue()` in PuLP 4.3.1
In our tests with PuLP 4.3.1, `unfixValue()` left the fixed bounds in place instead of restoring the original ones. Until this is clarified, restore bounds explicitly with `v.bounds(low, up)` as above, and remember which bounds you changed.
:::

## Column-wise modelling and removing variables {#ix-add-column}

### `prob.add_column(name, lowBound=None, upBound=None, cat="Continuous", obj=0.0, coefficients=None)`

Creates a variable **and** places it into existing constraints in one step. `obj` is its objective coefficient and `coefficients` maps constraint objects to the variable's coefficient in each. This is the natural way to add columns in column generation (Example H09).

```pulp
import pulp

prob = pulp.LpProblem("columns", pulp.LpMinimize)
a = prob.add_variable("a", 0)
prob += 2*a
need1 = prob.addConstraint(a >= 4, "need1")  #> Keep handles to the constraints…
need2 = prob.addConstraint(0*a >= 3, "need2")  #> (`0*a` makes an expression with no real terms yet.)
b = prob.add_column("b", lowBound=0, obj=1.5,  #> …then add a new variable that appears in both.
                    coefficients={need1: 1, need2: 1})
print(prob.get_constraint_by_name("need2"))
prob.solve(pulp.COIN_CMD(msg=False))
print(a.value(), b.value(), pulp.value(prob.objective))
```

### `prob.remove_variables(variables)` {#ix-remove-variables}

Removes the given variables from the problem (and from its constraints and objective). Useful when pruning a model iteratively.

## Building variables from pandas {#ix-pandas-vars}

Data usually arrive as tables. Two clean patterns:

```pulp
import pandas as pd
import pulp

df = pd.DataFrame({"product": ["A", "B", "C"],
                   "profit": [30, 40, 35],
                   "max": [50, 30, 40]})
prob = pulp.LpProblem("pandas", pulp.LpMaximize)

df["var"] = [prob.add_variable(f"make_{p}", 0, m)  #> Pattern 1: store the variables in a DataFrame column, row by row.
             for p, m in zip(df["product"], df["max"])]
prob += pulp.lpSum(df["profit"] * df["var"])  #> Column arithmetic produces one expression per row; `lpSum` adds them up.
prob += pulp.lpSum(df["var"]) <= 80, "total"
prob.solve(pulp.COIN_CMD(msg=False))
df["make"] = df["var"].apply(lambda v: v.value())  #> Read results back into a new column.
print(df[["product", "make"]])

profit = df.set_index("product")["profit"].to_dict()  #> Pattern 2: convert columns to dicts and use `add_variable_dicts`.
print(profit)
```
