This chapter collects the standard ways of expressing non-linear-looking rules with linear constraints. Each pattern gives the rule in words, the constraints, and PuLP code. Appendix C repeats them on two pages for quick lookup.

## The big-M idea {#ix-bigm}

Many patterns use a binary variable $y$ to **switch a constraint on or off**. The trick is a large constant $M$:

```model
switch | a \cdot x \le b + M(1 - y)  ## if y = 1: a·x ≤ b is enforced; if y = 0: a·x ≤ b + M, which is harmless
```

$M$ must be large enough that the switched-off constraint never cuts off a valid solution, and **as small as possible**, because a huge $M$ gives a weak LP relaxation (slow branch-and-bound) and invites numerical errors. Good values come from the data: a capacity, a horizon, the largest possible value of $a \cdot x - b$ given the variable bounds. Never use 10⁹ "to be safe".

```pulp-static
prob += a_x <= b + M * (1 - y)  #> Generic switch: active only when the binary `y` is 1.
prob += x <= U * y  #> Special case "x can be positive only if y = 1", with U = an upper bound on x.
```

## Absolute values {#ix-abs}

**Minimizing** an absolute value (or using it in a $\le$ constraint) is easy: introduce $d$ with two inequalities.

```model
minimize |x - t| | \min d   s.t.  d \ge x - t,   d \ge t - x
limit | |x - y| \le k  \Leftrightarrow  x - y \le k,   y - x \le k
```

This gives a classic data-analysis tool: **least absolute deviations (L1) regression**, which is robust to outliers. Fitting a line $\hat y = a + bx$ that minimizes $\sum_i |y_i - a - bx_i|$ is a linear program:

```pulp
import pulp

xs = [1, 2, 3, 4, 5, 6, 7, 8]
ys = [2.1, 3.9, 6.2, 7.8, 10.1, 30.0, 14.2, 15.8]  #> One gross outlier at x = 6.
prob = pulp.LpProblem("L1fit", pulp.LpMinimize)
a = prob.add_variable("a")  #> Intercept and slope are free (no bounds).
b = prob.add_variable("b")
d = prob.add_variable_dicts("d", range(len(xs)), 0)  #> One absolute-error variable per point.
prob += pulp.lpSum(d.values())
for i, (x, y) in enumerate(zip(xs, ys)):
    prob += d[i] >= y - (a + b * x)  #> d ≥ residual…
    prob += d[i] >= (a + b * x) - y  #> …and d ≥ −residual, so d ≥ |residual|.
prob.solve(pulp.COIN_CMD(msg=False))
print(f"L1 fit: y = {a.value():.2f} + {b.value():.2f} x")

n = len(xs)  #> Compare with ordinary least squares, computed by hand.
mx, my = sum(xs) / n, sum(ys) / n
bo = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) \
    / sum((x - mx) ** 2 for x in xs)
print(f"OLS fit: y = {my - bo * mx:.2f} + {bo:.2f} x")
```

The L1 line ignores the outlier and recovers the trend of the other points ($y \approx 2x$); least squares is pulled towards it.

:::warn Maximizing an absolute value is different
"Maximize $|x - t|$" or "$|x - y| \ge k$" is **not** convex and needs a binary: $x - y \ge k - M z$, $y - x \ge k - M(1 - z)$.
:::

## Minimum and maximum {#ix-minmax}

| Rule | Linear form |
|---|---|
| minimize $\max_i f_i$ (min–max, fairness, makespan) | $\min z$ s.t. $z \ge f_i \;\forall i$ |
| maximize $\min_i f_i$ (max–min, worst case) | $\max z$ s.t. $z \le f_i \;\forall i$ |
| $\max_i f_i \le k$ | $f_i \le k \;\forall i$ |
| $\min_i f_i \ge k$ | $f_i \ge k \;\forall i$ |
| $z = \max(f_1, f_2)$ **exactly** (needed elsewhere) | $z \ge f_1$, $z \ge f_2$, $z \le f_1 + M y$, $z \le f_2 + M(1-y)$, $y$ binary |

Examples M09 (fairest roster), H03 (makespan) and the following **Chebyshev (min–max) fit** use the first row:

```pulp
import pulp

xs = [0, 1, 2, 3, 4]
ys = [1.0, 2.6, 4.9, 7.2, 9.1]
prob = pulp.LpProblem("Chebyshev", pulp.LpMinimize)
a, b = prob.add_variable("a"), prob.add_variable("b")
z = prob.add_variable("max_err", 0)  #> The largest absolute error.
prob += z
for x, y in zip(xs, ys):
    prob += y - (a + b * x) <= z  #> Every error, in both directions, is at most z.
    prob += (a + b * x) - y <= z
prob.solve(pulp.COIN_CMD(msg=False))
print(f"y = {a.value():.3f} + {b.value():.3f} x,"
      f" max error {z.value():.3f}")
```

## Logical conditions with binary variables {#ix-logic}

Binary variables behave like true/false. With binaries $a$, $b$ and a binary result $z$:

| Logic | Linear constraints |
|---|---|
| NOT $a$ | $1 - a$ |
| $a \Rightarrow b$ (if $a$ then $b$) | $a \le b$ |
| $a \Rightarrow$ ($b$ or $c$) | $a \le b + c$ |
| at least one of $a, b, c$ | $a + b + c \ge 1$ |
| at most one (mutual exclusion) | $a + b + c \le 1$ |
| exactly one | $a + b + c = 1$ |
| $a \Leftrightarrow b$ | $a = b$ |
| $z = a$ AND $b$ | $z \le a$, $z \le b$, $z \ge a + b - 1$ |
| $z = a$ OR $b$ | $z \ge a$, $z \ge b$, $z \le a + b$ |
| $z = a$ XOR $b$ | $z \ge a - b$, $z \ge b - a$, $z \le a + b$, $z \le 2 - a - b$ |
| if $a$ then $g(x) \le c$ (indicator) | $g(x) \le c + M(1 - a)$ |
| if $g(x) > c$ then $a = 1$ | $g(x) \le c + M a$ (contrapositive of the above) |

The following snippet checks the AND and OR rows by enumerating all four combinations of $a$ and $b$, fixing them, and letting the solver find the only feasible $z$:

```pulp
import pulp

for A in (0, 1):
    for B in (0, 1):
        prob = pulp.LpProblem("logic", pulp.LpMinimize)
        a = prob.add_variable("a", cat="Binary")
        b = prob.add_variable("b", cat="Binary")
        z_and = prob.add_variable("z_and", cat="Binary")
        z_or = prob.add_variable("z_or", cat="Binary")
        prob += a == A; prob += b == B  #> Fix the inputs.
        prob += z_and <= a; prob += z_and <= b  #> AND
        prob += z_and >= a + b - 1
        prob += z_or >= a; prob += z_or >= b  #> OR
        prob += z_or <= a + b
        prob.solve(pulp.COIN_CMD(msg=False))
        print(f"a={A} b={B}  AND={z_and.value():.0f}"
              f"  OR={z_or.value():.0f}")
```

## Either–or and not-equal constraints {#ix-eitheror}

"At least one of two constraints must hold" uses one binary and two big-Ms. Job-shop sequencing (Example H03) is the classic case: either job $a$ finishes before $b$ starts, or the reverse.

```model
either–or | g_1(x) \le b_1 + M y,   g_2(x) \le b_2 + M(1 - y)  ## y = 0 enforces the first, y = 1 the second
not equal | x \le v - \epsilon + M y,   x \ge v + \epsilon - M(1 - y)  ## x ≠ v (for integers, ε = 1)
```

## Fixed costs, minimum batches and semi-continuous variables {#ix-fixedcharge}

| Rule | Constraints | Objective |
|---|---|---|
| fixed charge: pay $F$ if $x > 0$ | $x \le U y$ | $+ F y + c x$ |
| minimum batch: $x = 0$ or $L \le x \le U$ (semi-continuous) | $L y \le x \le U y$ | |
| capacity expansion: add $\Delta$ for cost $F$ | $x \le K + \Delta y$ | $+ F y$ |

```pulp
import pulp

prob = pulp.LpProblem("batches", pulp.LpMinimize)
lines = {"L1": (500, 4.0, 200, 900),  #> line: (fixed setup cost, unit cost, minimum batch, capacity).
         "L2": (300, 5.0, 150, 600),
         "L3": (100, 7.0, 50, 400)}
x = prob.add_variable_dicts("make", lines, 0)
y = prob.add_variable_dicts("run", lines, cat="Binary")
prob += pulp.lpSum(F * y[l] + c * x[l]
                   for l, (F, c, L, U) in lines.items())
for l, (F, c, L, U) in lines.items():
    prob += x[l] <= U * y[l]  #> Produce only if the line runs (and at most its capacity)…
    prob += x[l] >= L * y[l]  #> …and if it runs, at least its minimum batch.
prob += pulp.lpSum(x.values()) == 1000, "demand"
prob.solve(pulp.COIN_CMD(msg=False))
for l in lines:
    print(l, "runs" if y[l].value() > .5 else "idle",
          x[l].value())
print("cost:", pulp.value(prob.objective))
```

Examples M02 (warehouses), M10 (contractor) and H04 (setups) apply these patterns at scale.

## Piecewise-linear functions {#ix-piecewise}

A nonlinear cost or benefit curve can be approximated by straight segments between **breakpoints** $(b_k, c_k)$.

**Convex costs in a minimization** (marginal cost rises, e.g. overtime, congestion) need **no binaries**. Split the quantity into segment variables $q_k$ with $0 \le q_k \le b_k - b_{k-1}$, set $x = \sum_k q_k$ and cost $= \sum_k s_k q_k$ with slopes $s_k$. Because cheaper segments come first, the solver fills them in order automatically. The same holds for **concave benefits in a maximization**.

**Non-convex functions** (economies of scale, volume discounts, fixed costs, or any curve that bends both ways) need binaries. Use the λ-formulation with adjacency binaries shown in Example H07:

```model
λ-form | x = \sum_k \lambda_k b_k,   f = \sum_k \lambda_k c_k,   \sum_k \lambda_k = 1,   \lambda_k \ge 0
adjacency | \lambda_k \le z_{k-1} + z_k,   \sum_k z_k = 1,   z_k \in \{0,1\}
```

The adjacency rule is a **special ordered set of type 2 (SOS2)** condition. PuLP 4 can also pass SOS groups to solvers that support them, via `prob.add_sos_group(kind, name, {var: weight})`, where `kind` comes from PuLP's internal `SosKind` enumeration; the binary formulation is portable to every solver and is what this book uses.

## Products of variables {#ix-products}

| Product | Linearization (new variable $w$) |
|---|---|
| $w = a \cdot b$, both binary | $w \le a$, $w \le b$, $w \ge a + b - 1$ (the AND rule) |
| $w = y \cdot x$, $y$ binary, $0 \le x \le U$ | $w \le U y$, $w \le x$, $w \ge x - U(1 - y)$, $w \ge 0$ |
| $x \cdot y$, both continuous | no exact linear form; use piecewise approximations, discretize one variable, or a nonlinear solver |

The second row (a **McCormick** linearization that is exact when one factor is binary) appears in revenue models ("price × whether we sell"), in assignment-dependent costs and in many scheduling models.

```pulp
import pulp

U = 50
prob = pulp.LpProblem("mccormick", pulp.LpMaximize)
x = prob.add_variable("x", 0, U)
y = prob.add_variable("y", cat="Binary")
w = prob.add_variable("w", 0)  #> Will equal y·x.
prob += w - 12 * y  #> Earn x if we open (y = 1), but opening costs 12.
prob += w <= U * y
prob += w <= x
prob += w >= x - U * (1 - y)
prob += x <= 20, "market"  #> Only 20 can be sold.
prob.solve(pulp.COIN_CMD(msg=False))
print("y =", y.value(), " x =", x.value(),
      " w =", w.value())
print("profit =", pulp.value(prob.objective))
```

## Ratios, shares and averages {#ix-ratios}

- **Share of a total**: "$x_i$ is at least 30% of $\sum_j x_j$" becomes $x_i \ge 0.3 \sum_j x_j$ (Example E03).
- **Average quality of a blend**: "average protein at least 20%" becomes $\sum_i p_i x_i \ge 0.2 \sum_i x_i$ (Example E08).
- **A ratio of two variables in a constraint**: $x / y \le r$ with $y > 0$ becomes $x \le r y$.
- **A ratio as the objective** (maximize $\frac{c \cdot x + \alpha}{d \cdot x + \beta}$, e.g. efficiency): use the **Charnes–Cooper transformation** for LPs (substitute $t = 1/(d \cdot x + \beta)$ and $z = t x$), or bisection on the ratio value with a sequence of LPs.

## Counting, windows and sequences {#ix-counting}

| Rule | Linear form |
|---|---|
| at most $k$ of a set selected | $\sum_{i \in S} y_i \le k$ |
| between $k_1$ and $k_2$ | $k_1 \le \sum y_i \le k_2$ |
| at most $k$ working days in any 7 consecutive days | $\sum_{\tau=t}^{t+6} w_\tau \le k \;\forall t$ |
| at least $m$ consecutive hours once started (minimum up-time) | $\sum_{\tau=t}^{t+m-1} u_\tau \ge m \cdot v_t$, with start indicator $v_t \ge u_t - u_{t-1}$ (Example H08) |
| no isolated day off (pattern rules) | write each forbidden pattern as a sum: e.g. $w_{t-1} - w_t + w_{t+1} \le 1$ |
| count of items with $x_i > 0$ | add binaries $y_i$ with $x_i \le U y_i$ and count $\sum y_i$ |

## Soft constraints and goal programming {#ix-soft}

A **hard** constraint must hold. A **soft** constraint may be violated at a price: add a non-negative **deviation variable** and penalize it in the objective.

```model
soft ≤ | g(x) \le b + d,   d \ge 0,   objective + penalty \cdot d
goal = target | g(x) + d^{-} - d^{+} = T,   d^{-}, d^{+} \ge 0,   objective + w^{-} d^{-} + w^{+} d^{+}
```

**Goal programming** sets targets for several goals and minimizes weighted deviations. Soft constraints are also the best way to make an infeasible model tell you *which* rules conflict (Section 9.2).

```pulp
import pulp

prob = pulp.LpProblem("goals", pulp.LpMinimize)
x = prob.add_variable("product_A", 0)
y = prob.add_variable("product_B", 0)
under = prob.add_variable_dicts("under",  #> Shortfall below the profit and jobs targets.
                                ["profit", "jobs"], 0)
over = prob.add_variable_dicts("over", ["hours"], 0)
prob += (3*under["profit"] + 1*under["jobs"]
         + 2*over["hours"])  #> Weighted deviations: missing the profit goal hurts most.
prob += 40*x + 30*y + under["profit"] >= 2400, "profit"  #> Profit target 2,400 (shortfall allowed, penalized).
prob += 2*x + 4*y + under["jobs"] >= 120, "jobs"  #> Employment target 120 jobs.
prob += 5*x + 4*y - over["hours"] <= 280, "hours"  #> Machine hours target 280 (overtime allowed, penalized).
prob += x <= 50; prob += y <= 50
prob.solve(pulp.COIN_CMD(msg=False))
print("A =", x.value(), " B =", y.value())
print({k: v.value() for k, v in {**under, **over}.items()})
```

:::v4 Elastic constraints were removed
PuLP 2.x/3.x had `makeElasticSubProblem`, `FixedElasticSubProblem` and `FractionElasticSubProblem` for soft constraints. PuLP 4 removed them; write the deviation variables explicitly as above. It is clearer anyway.
:::

## Symmetry breaking and valid inequalities {#ix-symmetry}

Two techniques do not change which solutions are optimal but can speed up solving dramatically:

- **Symmetry breaking.** When identical resources (trucks, time slots, machines) are interchangeable, add ordering constraints such as "truck $b$ is used only if truck $b-1$ is" ($u_b \le u_{b-1}$), or "load of truck $b$ ≥ load of truck $b+1$". Examples M06 and M08 use them.
- **Valid inequalities.** Constraints that every integer solution satisfies anyway, but that cut off fractional LP solutions, such as $x_{wc} \le d_c y_w$ in facility location (M02) or $a_{dr} \le o_d$ in network design (H05). They make the LP relaxation tighter, so branch-and-bound has less to do. Section 9.4 discusses when they help.
