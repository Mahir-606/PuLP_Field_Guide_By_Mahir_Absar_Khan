## What is optimization?

Every day you make decisions under limits. You choose which assignments to finish first with only so many hours, which bus to take with only so much money, which groceries to buy to eat well on a budget. **Optimization** is the discipline of making such choices as well as possible, written down precisely enough for a computer to help.

In research and industry, optimization decides how much a factory produces, where warehouses are built, which nurse works which shift, how vaccines are distributed, how trucks are routed and how a power grid is dispatched. The formal object behind each of these is a **mathematical program** (here "program" means "plan", an older usage from the 1940s, not computer code). A mathematical program has three ingredients, which you will meet in every chapter of this book.

:::key The three questions
Before writing any code, answer in plain words:
1. **What can I decide?** (decision variables)
2. **What do I want?** (objective)
3. **What stops me?** (constraints)

If you can answer these clearly, the PuLP code is almost mechanical.
:::

## The ingredients of a model

### Decision variables

**Decision variables** are the unknown quantities that the solver will choose: how many tables to make, whether to open a warehouse, how many tonnes to ship along a route. We write them as letters such as $x$, $y$ or $x_{ij}$. A variable has a **type** (continuous, integer or binary) and usually **bounds** (for example $x \ge 0$).

### Parameters (data)

**Parameters** are the known numbers: costs, capacities, demands, distances, processing times. They are *not* chosen by the solver. A well-written model keeps parameters separate from structure, so you can change the data without touching the model. In Python, parameters live in dictionaries, lists, NumPy arrays or pandas DataFrames.

### Sets and indices

Real models have many similar variables: one for every product, every day, every product-day pair. We describe them with **sets** (the products $P$, the days $T$) and **indices** ($p \in P$, $t \in T$). The variable $x_{pt}$ then means "amount of product $p$ made on day $t$". In PuLP, sets are Python lists or ranges, and indexed variables are dictionaries keyed by the index values.

### Objective function

The **objective function** is the single quantity to make as large as possible (**maximize**, e.g. profit, coverage, utility) or as small as possible (**minimize**, e.g. cost, distance, makespan). It is a formula in the decision variables, such as $70x_1 + 50x_2$.

### Constraints

**Constraints** are the rules every acceptable plan must obey, written as equations or inequalities: $4x_1 + 3x_2 \le 240$ (hours available), $\sum_d x_{pd} = s_p$ (ship everything produced), $y_i \le y_j$ (choose $i$ only if $j$ is chosen). Each constraint has a **left-hand side** (an expression in the variables), a **sense** ($\le$, $\ge$ or $=$) and a **right-hand side** (usually a number).

### Solutions

A **solution** is any assignment of values to the variables. It is **feasible** if it satisfies every constraint and **infeasible** otherwise. The set of all feasible solutions is the **feasible region**. A feasible solution with the best possible objective value is an **optimal solution**, and its value is the **optimal value**.

```model
general form | \min (or \max)  f(x)  ## objective
subject to | g_i(x) \le b_i   i = 1, …, m  ## constraints
 | x \in X  ## variable types and bounds
```

## What "linear" means

PuLP builds **linear** models. A function is linear if every term is a **number times a single variable**, plus possibly a constant: $3x + 2y - 5$ is linear; $x \cdot y$, $x^2$, $|x|$, $\max(x, y)$ and $x / y$ are not.

| Expression | Linear? | Why / what to do |
|---|---|---|
| $3x + 2y$ | yes | numbers times variables |
| $0.3(b + i + t)$ | yes | a number times a sum of variables |
| $x / 1000$ | yes | dividing by a *number* is multiplying by 1/1000 |
| $x \cdot y$ | no | product of two variables; linearize if one is binary (Section 8.8) |
| $x / y$ | no | multiply out the denominator (Example E03, Section 8.9) |
| $\vert x - y\vert$ | no | use two inequalities (Section 8.2) |
| $\max(x, y)$ | no | auxiliary variable (Section 8.3, Example M09) |
| $x^2$ | no | piecewise-linear approximation (Section 8.7), or a different tool |
| "if $x > 0$ then pay $F$" | no | binary variable and big-M (Sections 8.1 and 8.6) |

Linearity is not as limiting as it looks. Chapter 8 shows that most rules you meet in practice (fixed costs, logical conditions, absolute deviations, minimum batch sizes, piecewise costs) can be written exactly with linear constraints plus integer or binary variables. When a model is truly nonlinear (for example, it has $x^2$ in an engineering formula), use a nonlinear modelling tool such as Pyomo, CVXPY or a solver's own API instead.

## Kinds of models

| Name | Variables | Typical example | How hard? |
|---|---|---|---|
| **LP**: linear program | all continuous | blending, diet, product mix (E01, E02, E08) | easy, even with millions of variables |
| **IP** / **ILP**: integer (linear) program | all integer | buses for a trip (E04) | can be hard |
| **BIP**: binary integer program | all 0/1 | knapsack, assignment, set covering (E05, E07, M03) | can be hard |
| **MILP** / **MIP**: mixed-integer (linear) program | some continuous, some integer or binary | facility location, scheduling, unit commitment (M02, H03, H08) | can be hard |

"Can be hard" means that the time needed may grow very quickly with problem size (Section 1.9). In practice, modern solvers handle many integer programs with thousands or even millions of variables, especially when the model is well formulated.

:::def Convexity in one sentence
A linear program is **convex**: its feasible region has no dents or holes, so any locally best solution is globally best. Integer requirements destroy convexity, which is why integer programs need a search (branch-and-bound) rather than a single walk to the optimum.
:::

## The geometry of a linear program

With two variables we can draw a model. Each constraint is a straight line that cuts the plane in half; the feasible region is the polygon where all the allowed halves overlap. The objective's **level lines** (all points with the same objective value) are parallel straight lines. Maximizing means sliding the level line in the direction of improvement until it is about to leave the feasible region.

<figure class="fig"><img src="content/figs/ch1_region.svg" style="width:74%"/><figcaption><b>Figure 1.1.</b> Maximize 3x + 4y subject to x + y ≤ 8, x + 3y ≤ 18, x ≤ 6.5, x, y ≥ 0. The dashed amber lines are objective levels 8 and 18; the solid one (value 29) touches the region only at the corner (3, 5), the optimum. The teal dots mark all corner points.</figcaption></figure>

This picture explains four facts that hold in any dimension:

1. **The optimum is at a corner.** If an LP has an optimal solution, at least one optimal solution is a corner point (a **vertex**, or **basic feasible solution**) of the feasible region. This is why the simplex method only visits corners.
2. **Several optima are possible.** If the objective's level lines are parallel to an edge of the region, every point on that edge is optimal (**alternative optima**). The solver returns one of them.
3. **The model may be infeasible.** If the constraints contradict each other (e.g. $x \ge 5$ and $x \le 3$), there is no feasible region at all.
4. **The model may be unbounded.** If the region extends forever in the direction of improvement, the objective can grow without limit. In practice this almost always means a constraint is missing.

```pulp
import pulp

def status_of(build):  #> Build a tiny model with the given function and report the solver status.
    m = pulp.LpProblem("demo", pulp.LpMaximize)
    x = m.add_variable("x", lowBound=0)
    build(m, x)
    return m.solve(pulp.COIN_CMD(msg=False)).status_str

def ok(m, x):
    m += x; m += x <= 4  #> Two statements on one line, separated by `;`, just to keep the demo short.
def infeasible(m, x):
    m += x; m += x >= 5; m += x <= 3
def unbounded(m, x):
    m += x; m += x >= 1  #> Nothing stops x from growing.

for f in (ok, infeasible, unbounded):
    print(f"{f.__name__:10s} -> {status_of(f)}")
```

## How solvers find answers

You never have to implement these algorithms: PuLP passes your model to a **solver** that does. But knowing roughly what happens inside helps you write models that solve quickly and read solver output with confidence.

### Simplex and interior-point methods (for LPs)

The **simplex method** (George Dantzig, 1947) starts at a corner of the feasible region and repeatedly moves along an edge to a neighbouring corner with a better objective value, stopping when no neighbour is better. **Interior-point** (barrier) methods instead travel through the inside of the region towards the optimum. Both solve large LPs very fast; solvers choose automatically.

### Branch-and-bound (for integer programs)

Integer variables make the feasible set a scattered collection of lattice points rather than a solid polygon. Solvers handle this with **branch-and-bound**:

1. Solve the **LP relaxation**: the same model with the integer requirements dropped. Its value is a **bound**: no integer solution can be better (Figure 1.2).
2. If the LP solution happens to be integer, it is optimal. Otherwise pick a variable with a fractional value, say $x = 3.5$, and **branch**: create two subproblems, one with $x \le 3$ and one with $x \ge 4$. The fractional point is excluded from both, but no integer point is lost.
3. Solve the relaxation of each subproblem and repeat, building a search tree (Figure 1.3).
4. Keep the best integer solution found so far, the **incumbent**. Any subproblem whose bound is no better than the incumbent can be **pruned**, because nothing inside it can win.

<figure class="fig"><img src="content/figs/ch1_ip.svg" style="width:70%"/><figcaption><b>Figure 1.2.</b> Maximize 5x + 4y subject to 6x + 4y ≤ 24, x + 2y ≤ 6, with x and y integer. The dots are the feasible integer points. The LP relaxation's optimum (3, 1.5) has value 21; the best integer point (4, 0), the red square, has value 20. The integer optimum is not the rounded LP optimum.</figcaption></figure>

<figure class="fig"><img src="content/figs/ch1_bnb.svg" style="width:86%"/><figcaption><b>Figure 1.3.</b> The branch-and-bound tree for Figure 1.2's problem. Branching on y and then x finds integer solutions with values 18, 19 and 20. Once value 20 is found, every open node has a bound of 20 or less, so 20 is proven optimal.</figcaption></figure>

### Bounds, incumbents and the optimality gap

At every moment of a branch-and-bound search there are two numbers: the **incumbent** (the best integer solution found, a value you can actually achieve) and the **best bound** (the best value any solution could still possibly have). The difference, divided by the incumbent, is the **relative optimality gap**. When the gap reaches zero, the incumbent is proven optimal.

<figure class="fig"><img src="content/figs/ch1_gap.svg" style="width:70%"/><figcaption><b>Figure 1.4.</b> A typical solver run on a maximization problem: the best bound falls and the incumbent rises until they meet. Stopping early (a time limit or a gap tolerance) returns the incumbent together with a guarantee: it is within the current gap of optimal.</figcaption></figure>

This is why a solver can stop after 60 seconds and still tell you something valuable: "here is a plan, and no plan is more than 0.8% better". PuLP gives you these numbers in the `LpSolveStats` object (Section 7.4).

### Presolve, cuts and heuristics

Before branching, solvers **presolve** (remove redundant constraints, fix variables, tighten bounds), add **cutting planes** (extra inequalities that cut off fractional LP solutions without removing integer ones) and run **primal heuristics** (quick attempts to find good integer solutions early). These are why modern solvers are thousands of times faster than textbook branch-and-bound, and why the *same* model written two different ways can solve at very different speeds (Section 9.4).

## Modeller versus solver: where PuLP fits

**PuLP is a modelling language, not a solver.** It lets you describe a model in Python; it then writes the model in a standard format and asks a separate solver program to solve it, and finally reads the answer back into your Python variables.

| Layer | Examples | Job |
|---|---|---|
| Your code | your `.py` script or notebook | data, model logic, analysis of results |
| Modelling language | **PuLP**, Pyomo, CVXPY, JuMP (Julia), AMPL, GAMS | turn readable model code into solver input |
| Solver | **CBC**, **HiGHS**, GLPK, SCIP, Gurobi, CPLEX, Xpress | the algorithms: simplex, branch-and-bound, cuts |

The file formats in between are **LP** (human-readable, see `prob.writeLP`) and **MPS** (older and column-oriented, see `prob.writeMPS`). Because PuLP speaks these standard formats, you can switch solvers by changing one line. CBC (COIN-OR Branch and Cut) is the traditional free default; HiGHS is a newer, fast open-source solver; Gurobi, CPLEX and Xpress are commercial, with free academic licences.

## Sensitivity analysis: duals, reduced costs and slack

An optimal plan answers "what should we do?". Managers and reviewers immediately ask "what if?": what if we had one more machine hour, or if a price changed? For **linear programs**, the solver computes extra numbers that answer such questions without re-solving.

**Slack.** For a $\le$ constraint, slack is right-hand side minus left-hand side: how much of the resource is unused. A constraint with zero slack is **binding** (tight, active); one with positive slack is **non-binding**.

**Shadow price (dual value).** The shadow price of a constraint is the rate at which the optimal objective would change if the right-hand side increased by one unit. If one extra machine hour would raise profit by $9.17, the machine constraint's shadow price is 9.17, and that is the most you should pay for an extra hour. Two rules of thumb: a non-binding constraint has a shadow price of zero (more of a resource you are not using is worthless), and shadow prices are valid only within a **range** of right-hand-side values; beyond it, the set of binding constraints changes. In PuLP: `constraint.pi`.

**Reduced cost.** The reduced cost of a variable that is zero in the optimal solution says how much its objective coefficient would have to improve before it becomes worth using. Variables that are already positive have a reduced cost of zero. In PuLP: `variable.dj`.

**Duality.** Every LP (the **primal**) has a twin LP, the **dual**, whose variables are exactly the shadow prices of the primal's constraints. Their optimal values are equal (**strong duality**). Duality is the foundation of sensitivity analysis and of advanced methods such as column generation (Example H09) and Benders decomposition.

:::warn Two cautions
1. Shadow prices and reduced costs are **only meaningful for linear programs**. For models with integer variables, the numbers PuLP reports come from the final LP relaxation and must not be interpreted as prices. Re-solve with the changed data instead.
2. Sign conventions differ between solvers, especially for maximization problems (Example E10). Verify one value by re-solving with a slightly changed right-hand side.
:::

## Why some problems are hard

Linear programs can be solved in **polynomial time**: the effort grows like a power of the model size, so doubling the size makes them a predictable amount harder. Most integer programs are **NP-hard**: no polynomial-time algorithm is known, and the worst-case effort may grow exponentially. A knapsack with 30 items has over a billion subsets.

That sounds discouraging, but three facts make integer programming practical:

- **Worst cases are rare in practice.** Branch-and-bound with good bounds prunes almost all of the tree.
- **Formulation matters more than size.** A model with more variables but a **tighter LP relaxation** (closer to the integer optimum) often solves far faster than a compact but weak one. Example H01 compares a compact TSP model with a stronger one; Example M02 shows how one extra family of constraints tightens facility location.
- **Good enough, with a certificate, is often enough.** A time limit plus the reported gap gives a high-quality plan with a guarantee.

## From word problem to model: a method

When you face a new problem, in an assignment or in research, work through these steps on paper before opening Python.

:::recipe Seven steps from words to a model
1. **List the sets.** What kinds of things are there? (products, plants, days, nurses, arcs)
2. **List the parameters**, with units. (cost per unit, capacity per day, demand per customer)
3. **Define the decision variables in words** first ("$x_{pt}$ = units of product $p$ made in week $t$"), then choose their type and bounds.
4. **Write the objective**, checking units: dollars plus dollars, never dollars plus kilograms.
5. **Write the constraints one family at a time**, each with a sentence ("for each plant, total shipments cannot exceed capacity") and its "for all" index.
6. **Check with a tiny instance** you can solve by hand. Does the model give the answer you expect?
7. **Only then code it**, following the six-step PuLP recipe of Chapter 3, and print the results in a form that lets you check them.
:::

The examples in Parts III to VI all follow this method. When you are stuck on an assignment, find an example with a similar structure in the Quick Finder at the front of the book and adapt it.
