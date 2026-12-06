:::v4 About the syntax in Part II
This reference describes **PuLP 4.x** (the examples were run with 4.3.1). Where older code looks different, a version note like this one points to Chapter 10, which has the full translation table.
:::

## Creating a problem {#ix-lpproblem}

### `pulp.LpProblem(name="NoName", sense=LpMinimize)` {#ix-lpproblem-sig}

Creates an empty optimization problem: the container that will hold variables, the objective and constraints.

| Argument | Meaning | Values |
|---|---|---|
| `name` | a label used in printouts and files; keep it short, without spaces | any string |
| `sense` | whether to minimize or maximize the objective | `pulp.LpMinimize` (the constant 1, default) or `pulp.LpMaximize` (−1) |

```pulp
import pulp

cost_model = pulp.LpProblem("CostModel", pulp.LpMinimize)  #> A minimization problem.
profit_model = pulp.LpProblem("Profit", pulp.LpMaximize)  #> A maximization problem.
print(cost_model.name, cost_model.sense)  #> `.name` and `.sense` can be read back (1 = minimize).
print(profit_model.name, profit_model.sense)  #> −1 = maximize.
profit_model.sense = pulp.LpMinimize  #> `sense` can also be changed after creation.
print(profit_model.sense)
```

### `LpMinimize`, `LpMaximize` {#ix-lpminimize}

Constants for the objective sense. `LpMinimize == 1` and `LpMaximize == -1`. Use the names, not the numbers, for readability.

## Adding things with += {#ix-plus-equals}

### `prob += expression` and `prob += expression, "name"` {#ix-iadd}

The `+=` operator is how most models are built. What it does depends on what you add:

| You write | PuLP does |
|---|---|
| `prob += 3*x + 2*y` (an expression, no comparison) | sets the **objective** |
| `prob += 3*x + 2*y, "profit"` | sets the objective and names it |
| `prob += x + y <= 10` (contains `<=`, `>=` or `==`) | adds a **constraint** with an automatic name (`_C1`, `_C2`, …) |
| `prob += x + y <= 10, "capacity"` | adds a constraint named `capacity` |

:::warn Adding a second objective overwrites the first
If you `+=` another plain expression, PuLP replaces the objective and issues `UserWarning: Overwriting previously set objective.` That is a common accident when a `<=` sign is forgotten in a constraint: the "constraint" silently becomes the objective. Read warnings, and `print(prob)` when in doubt.
:::

### `prob.setObjective(expression)` {#ix-setobjective}

Sets (or replaces) the objective explicitly, without a warning. Use it when you deliberately change objectives, for example in multi-objective loops (Example M07).

### `prob.addConstraint(constraint, name=None)` {#ix-addconstraint}

Adds a constraint and **returns the stored `LpConstraint` object**. Use it instead of `+=` when you want to keep a handle to the constraint, to read its dual later or to change its right-hand side (Examples E10, M07, H09). `prob.add(constraint, name)` does the same.

```pulp
import pulp

prob = pulp.LpProblem("demo", pulp.LpMaximize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob.setObjective(2*x + 3*y)  #> Set the objective explicitly.
cap = prob.addConstraint(x + y <= 4, "cap")  #> Keep the returned constraint object…
prob += x <= 3, "x_limit"  #> …or add with `+=` when you don't need a handle.
prob.solve(pulp.COIN_CMD(msg=False))
print("before:", pulp.value(prob.objective))
cap.changeRHS(6)  #> …then edit it later through the handle (Section 6.5).
prob.solve(pulp.COIN_CMD(msg=False))
print("after :", pulp.value(prob.objective))
```

## Inspecting a problem {#ix-inspect}

| Call | Returns |
|---|---|
| `print(prob)` | readable listing of objective, constraints and variables |
| `prob.objective` | the objective as an `LpAffineExpression` (or `None`) |
| `prob.variables()`<span id="ix-variables"></span> | list of all variables, in the order they were created |
| `prob.variablesDict()` | dict `{name: variable}` |
| `prob.constraints()`<span id="ix-constraints"></span> | list of all constraints, in insertion order (a **method** in PuLP 4) |
| `prob.get_constraint_by_name(name)`<span id="ix-get-constraint"></span> | one constraint, or `None` if not found |
| `prob.numVariables()`, `prob.numConstraints()`<span id="ix-numvariables"></span> | model size |
| `prob.isMIP()` | true if any variable is integer or binary |
| `prob.sense`, `prob.name` | objective sense and problem name |

```pulp
import pulp

prob = pulp.LpProblem("inspect", pulp.LpMinimize)
x = prob.add_variable_dicts("x", ["a", "b", "c"], 0)
prob += x["a"] + 2*x["b"] + 3*x["c"]
prob += x["a"] + x["b"] >= 2, "ab"
prob += x["b"] + x["c"] >= 3, "bc"

print([v.name for v in prob.variables()])  #> Variable names, sorted.
print([c.name for c in prob.constraints()])  #> Constraint names, in the order they were added.
print(prob.get_constraint_by_name("bc"))  #> A constraint prints as readable algebra.
print(prob.numVariables(), prob.numConstraints(),  #> Sizes, and whether any variable is integer (0 = no).
      prob.isMIP())
by_name = {c.name: c for c in prob.constraints()}  #> For many lookups, build a dict once.
print(by_name["ab"].sense)  #> −1 means `<=`, 1 means `>=`, 0 means `==`.
```

:::v4 Constraints are a list now
In PuLP 2.x and 3.x, `prob.constraints` was an attribute holding a dictionary (`prob.constraints["cap"]`). In PuLP 4 it is a method returning a list: write `prob.constraints()` and use `get_constraint_by_name`. Old code that indexes it raises `TypeError: 'method' object is not subscriptable` (Chapter 10).
:::

## Copying a problem {#ix-copy}

### `prob.copy()` and `prob.deepcopy()`

Both create an independent copy of the whole model, **including its own variables**. Because a PuLP 4 variable belongs to exactly one problem, look up the copy's variables by name before adding constraints to the copy:

```pulp
import pulp

base = pulp.LpProblem("base", pulp.LpMaximize)
x = base.add_variable("x", 0, 10)
base += x
variant = base.copy()  #> An independent copy with its own variables.
xv = variant.variablesDict()["x"]  #> Fetch the copy's own `x` by name.
variant += xv <= 4, "extra_limit"
base.solve(pulp.COIN_CMD(msg=False))
variant.solve(pulp.COIN_CMD(msg=False))
print("base:", x.value(), "| variant:", xv.value())
```

:::warn Never mix variables from different problems
The migration guide says that using a variable of problem A inside problem B raises `PulpError: Expression is bound to a different model`. In PuLP 4.3.1, as we tested while writing this book, some mixtures are **not** caught: adding `x` from one problem to `z` from another can silently produce a wrong expression (we saw `x + z` turn into `2*x`). Always create fresh variables for each problem, or fetch them from a copy by name.
:::

## Saving and loading models {#ix-save}

| Call | What it does |
|---|---|
| `prob.writeLP("m.lp")`<span id="ix-writelp"></span> | writes the model in LP format (human-readable text) |
| `prob.writeMPS("m.mps")`<span id="ix-writemps"></span> | writes the model in MPS format (for other solvers and benchmarks) |
| `prob.toDict()` / `prob.toJson("m.json")`<span id="ix-tojson"></span> | full model (and current values) as a dict or JSON file |
| `variables, prob = pulp.LpProblem.fromDict(d)` | rebuild from a dict; `variables` maps names to the new variables |
| `variables, prob = pulp.LpProblem.fromJson("m.json")`<span id="ix-fromjson"></span> | rebuild from a JSON file |
| `variables, prob = pulp.LpProblem.fromMPS("m.mps", sense)` | read an MPS file (e.g. a benchmark instance) |

```pulp
import pulp

prob = pulp.LpProblem("save_me", pulp.LpMinimize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += x + 2*y
prob += x + y >= 3, "need"
prob.toJson("save_me.json")  #> Save the whole model.

var, loaded = pulp.LpProblem.fromJson("save_me.json")  #> Load it back: a dict of variables and the problem.
loaded.solve(pulp.COIN_CMD(msg=False))
print(loaded.name, {n: v.value() for n, v in var.items()})
```

:::v4 Pickling is not supported
PuLP 4 problems cannot be pickled (`pickle.dumps(prob)` raises `TypeError: cannot pickle 'builtins.Model' object`), which also affects passing problems to `multiprocessing`. Use `toDict`/`fromDict` or JSON instead, or pass the *data* to worker processes and build the model there.
:::

## Checking a solution {#ix-valid}

| Call | What it does |
|---|---|
| `prob.valid(eps=0)` | true if the current variable values satisfy all bounds and constraints (within `eps`) |
| `prob.roundSolution(epsInt=1e-5, eps=1e-7)` | rounds integer variables that are within `epsInt` of an integer, and tiny values to zero |
| `prob.infeasibilityGap(mip=1)` | the largest violation of any constraint by the current values |

These are useful when you set variable values yourself (for example from a heuristic) and want to check feasibility before using or warm-starting them.
