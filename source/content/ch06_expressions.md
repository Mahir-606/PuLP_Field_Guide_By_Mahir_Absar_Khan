## Building expressions with ordinary arithmetic {#ix-expressions}

When you combine variables and numbers with `+`, `-` and `*`, PuLP does not compute a number; it builds a **linear expression** (an `LpAffineExpression`), a recipe "coefficient × variable + … + constant" that the solver will later evaluate.

```pulp
import pulp

prob = pulp.LpProblem("expr", pulp.LpMinimize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)

e = 3*x + 2*y - 5  #> Numbers times variables, plus a constant.
print(e, "|", type(e).__name__)
print(2 * (x + y) - x / 4)  #> Brackets and division **by a number** are fine; PuLP simplifies.
print(e.constant, dict(e.items()))  #> `constant` and `items()` (variable, coefficient) pairs.
total = 0  #> Expressions can be accumulated in a loop…
for v, c in [(x, 1.5), (y, 2.5)]:
    total += c * v
print(total)  #> …but for many terms prefer `lpSum` (next section).
```

**What is allowed:** adding and subtracting variables and expressions; multiplying or dividing an expression by a **number**; adding constants. **What is not:** multiplying two variables, dividing by a variable, powers, `abs`, `max`, `min`, and strict inequalities. Section 6.7 lists the errors you get and the fixes.

## lpSum and lpDot {#ix-lpsum}

### `pulp.lpSum(iterable)`

Adds up a list, tuple or **generator** of expressions, variables and numbers into one expression. It is much faster than Python's built-in `sum` or a `+=` loop for large models, because it builds the result in one pass. Use it for every $\sum$ in your model.

### `pulp.lpDot(a, b)` {#ix-lpdot}

The **dot product** of two equal-length sequences, at least one of them numeric: `lpDot([2, 3], [x, y])` is `2*x + 3*y`. Handy when coefficients and variables are in parallel lists.

```pulp
import pulp

prob = pulp.LpProblem("sums", pulp.LpMinimize)
items = ["a", "b", "c"]
w = {"a": 2, "b": 5, "c": 1}
x = prob.add_variable_dicts("x", items, 0)

print(pulp.lpSum(x.values()))  #> Sum of all variables in a dict.
print(pulp.lpSum(w[i] * x[i] for i in items))  #> Weighted sum with a generator: the usual pattern.
print(pulp.lpSum(x[i] for i in items if w[i] > 1))  #> Filtering inside the generator: $\sum$ over a subset.
print(pulp.lpDot([w[i] for i in items],  #> Dot product of a coefficient list and a variable list.
                 [x[i] for i in items]))
print(pulp.lpSum([]))  #> An empty sum is the number 0: no error, which is convenient for empty subsets.
```

:::warn Don't pass (variable, coefficient) pairs to lpSum
In PuLP 4.3.1, `lpSum([(x, 2), (y, 3)])` does **not** produce `2x + 3y`; in our test it returned `x + y + 5`, treating the coefficients as constants. Write `lpSum(c * v for v, c in pairs)`, or use `pulp.lpSum_vars_coefs(pairs)`, which is made for pairs (or `LpAffineExpression.from_list(pairs)`).
:::

## LpAffineExpression objects {#ix-lpaffineexpression}

You rarely need to construct expressions directly, but the class methods are useful when coefficients come from data structures.

| Constructor | Result |
|---|---|
| `LpAffineExpression.from_dict({x: 2, y: 3}, constant=4)` | `2x + 3y + 4` |
| `LpAffineExpression.from_list([(x, 2), (y, 3)])` | `2x + 3y` |
| `LpAffineExpression.from_variable(x)` | `x` |
| `LpAffineExpression.from_constant(5)` | `5` |
| `LpAffineExpression.empty()` | an empty expression (0) to add terms to |

Useful members of any expression `e`: `e.value()` (its value at the current solution), `e.constant`, `e.items()`, `e.keys()` (variables), `e.values()` (coefficients), and `pulp.value(e)`, which works for expressions, variables and plain numbers alike.

:::v4 Constructors changed
PuLP 2.x/3.x code such as `LpAffineExpression({x: 1, y: 2})` or `LpAffineExpression([(x, 1), (y, 2)])` must become `LpAffineExpression.from_dict(...)` or `.from_list(...)` in PuLP 4.
:::

## Writing constraints {#ix-constraint}

A constraint is an expression compared with `<=`, `>=` or `==`. Either side may contain variables; PuLP moves everything to the left internally and keeps the constant on the right.

```pulp
import pulp

prob = pulp.LpProblem("cons", pulp.LpMaximize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += x + y
prob += 2*x + y <= 10, "capacity"  #> Less-than-or-equal.
prob += x >= 0.5 * y, "ratio"  #> Variables on both sides: becomes `x - 0.5y >= 0`.
prob += y == 4, "fixed_y"  #> Equality.
prob += 10 >= x  #> A number on the left is fine too.
for c in prob.constraints():
    print(f"{c.name:9s} {c}")  #> Note the automatic name `_C1` for the unnamed constraint.
```

Rules worth remembering:

- **Names are optional but strongly recommended**, and must be unique within a problem.
- `<` and `>` (strict inequalities) are **not allowed**: optimization over a region with an open boundary may have no optimum. Use `<=` with a small margin if you truly need strictness, e.g. `x <= 3 - 1e-4`, or for integers `x <= 2`.
- `!=` is not supported. "x must differ from 3" needs binary variables (Section 8.5).

## The LpConstraint object {#ix-lpconstraint}

`prob.addConstraint(...)`, `prob.constraints()` and `prob.get_constraint_by_name(...)` give you `LpConstraint` objects.

| Member | Meaning |
|---|---|
| `c.name` | the constraint's name |
| `c.sense` | `-1` for `<=`, `1` for `>=`, `0` for `==` |
| `c.constant` | the constant term kept on the left side, i.e. **minus** the right-hand side |
| `c.changeRHS(v)` {#ix-changerhs} | set the right-hand side to `v` |
| `c[x] = 5` / `c.set_coefficient(x, 5)` | change the coefficient of `x` |
| `c.value()` | left-hand side minus right-hand side at the current solution |
| `c.pi` {#ix-pi} | shadow price (dual value) after solving an LP |
| `c.slack` {#ix-slack} | slack after solving (how far from binding) |
| `c.items()`, `c.keys()`, `c.values()` | its terms |

```pulp
import pulp

prob = pulp.LpProblem("edit", pulp.LpMaximize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += 3*x + 2*y
c = prob.addConstraint(x + y <= 4, "cap")  #> Keep the handle returned by `addConstraint`.
print(c, "| sense", c.sense, "| constant", c.constant)
c.changeRHS(6)  #> Right-hand side becomes 6.
c[x] = 2  #> Coefficient of x becomes 2.
print(c)
prob.solve(pulp.COIN_CMD(msg=False))
print("value", c.value(), "| slack", c.slack, "| pi", c.pi)  #> CBC reports the shadow price of a maximization problem with a minus sign (Example E10).
```

:::warn Edit the stored constraint, not your expression
In PuLP 4 the problem stores its own copy of each constraint. If you build `e = x + y`, add `prob += e <= 10`, and then change `e`, the problem does **not** change (PuLP may warn you). Always edit the `LpConstraint` returned by `addConstraint` or found with `get_constraint_by_name`.
:::

## Objectives {#ix-objective}

- The objective is any linear expression. A constant term is allowed (it shifts the value but not the solution).
- A problem without an objective is valid: the solver just looks for **any** feasible solution. This is useful for checking feasibility or for puzzles.
- To maximize `f`, either use `LpMaximize` or minimize `-f` with `LpMinimize`.
- Change the objective with `prob.setObjective(new)`. For several objectives, see Section 7.6 and Example M07.

```pulp
import pulp

prob = pulp.LpProblem("feasibility", pulp.LpMinimize)  #> No objective will be set.
x = prob.add_variable_dicts("x", range(3), 0, 10,
                            cat="Integer")
prob += x[0] + x[1] + x[2] == 17
prob += x[0] - x[1] >= 3
prob += x[2] >= 2 * x[1]
stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.has_solution, [x[i].value() for i in range(3)])  #> Some feasible point; with no objective, any one will do. (CBC labels this run `GapLimit`, see Section 7.4, so we print `has_solution` instead.)
```

## What is not linear, and what to do instead {#ix-nonlinear}

Writing a nonlinear expression raises an error immediately, which is helpful. These are the messages PuLP 4.3.1 gives and where to find the fix.

| You wrote | Error you see | Fix |
|---|---|---|
| `x * y` | `TypeError: Non-constant expressions cannot be multiplied` | if one is binary, Section 8.8; otherwise approximate |
| `3 / x` | `TypeError: unsupported operand type(s) for /` | multiply out denominators (Section 8.9) |
| `x ** 2` | `TypeError: unsupported operand type(s) for ** or pow()` | piecewise-linear approximation (Section 8.7) |
| `abs(x - y)` | `TypeError: bad operand type for abs()` | Section 8.2 |
| `max(x, y)` | `TypeError: '>' not supported between …` | Section 8.3 |
| `x < 3` | `TypeError: '<' not supported between …` | use `<=` (Section 6.4) |
| `if x >= 3:` | **no error**, always true | logic needs binaries (Section 8.4) |

:::warn Python `if` statements on variables
`x >= 3` creates a constraint object, and Python treats any such object as true, so `if x >= 3:` silently takes the "true" branch every time, before the solver has even run. Decisions that depend on variable values must be modelled with constraints and binary variables (Chapter 8), or made after solving using `x.value()`.
:::
