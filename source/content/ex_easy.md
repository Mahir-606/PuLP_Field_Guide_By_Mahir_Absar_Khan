@example E01 | easy | The Furniture Workshop: Your First Complete Model | linear program, feasible region, corner-point optimum | `LpProblem`, `LpMaximize`, `add_variable`, `+=`, `COIN_CMD`, `value`

### The problem

A small workshop makes **tables** and **chairs**. Every table needs 4 hours of carpentry and 2 hours of painting. Every chair needs 3 hours of carpentry and 1 hour of painting. This week the workshop has at most **240 carpentry hours** and **100 painting hours**. A table earns a profit of **$70** and a chair earns **$50**. Everything that is made can be sold.

How many tables and how many chairs should the workshop make this week to earn the largest possible profit, and what is that profit?

### Understanding the question

Before coding, answer three questions in words. This habit prevents most modelling mistakes.

| Question | Answer for this problem |
|---|---|
| What can we choose? (**decision variables**) | the number of tables $x_1$ and chairs $x_2$ to make |
| What are we trying to do? (**objective**) | make total profit $70x_1 + 50x_2$ as large as possible |
| What limits us? (**constraints**) | carpentry hours, painting hours, and no negative production |

### The model on paper

```model
maximize | Z = 70x_1 + 50x_2  ## total profit ($)
subject to | 4x_1 + 3x_2 \le 240  ## carpentry hours
 | 2x_1 + x_2 \le 100  ## painting hours
 | x_1, x_2 \ge 0  ## no negative production
```

<figure class="fig"><img src="content/figs/e01.svg" style="width:78%"/><figcaption><b>Figure E01.</b> The shaded polygon is the feasible region: every point inside obeys both hour limits. The dashed amber lines are profit levels. Pushing the profit line outward, the last feasible point it touches is the corner (30, 40).</figcaption></figure>

### The code, line by line

```pulp
import pulp  #> Load the PuLP library so we can use its names as `pulp.something`.

prob = pulp.LpProblem("Furniture", pulp.LpMaximize)  #> Create an empty problem named "Furniture". `LpMaximize` says we want the objective as **large** as possible.

tables = prob.add_variable("tables", lowBound=0)  #> Decision variable $x_1$. The problem creates it; `lowBound=0` forbids negative tables. No upper bound is needed.
chairs = prob.add_variable("chairs", lowBound=0)  #> Decision variable $x_2$, the number of chairs.

prob += 70*tables + 50*chairs, "profit"  #> The **first** expression added without a comparison sign becomes the objective. The string after the comma is its name.

prob += 4*tables + 3*chairs <= 240, "carpentry"  #> An expression with `<=` is a constraint. Name every constraint: names appear in output and make debugging easier.
prob += 2*tables + 1*chairs <= 100, "painting"  #> Painting hours used must not exceed 100.

stats = prob.solve(pulp.COIN_CMD(msg=False))  #> Send the model to the CBC solver. `msg=False` hides the solver's log. In PuLP 4, `solve()` returns a statistics object.

print("Status :", stats.status_str)  #> `status_str` is a readable status: here `Optimal`.
print("Tables :", tables.value())  #> `.value()` gives the value the solver chose for a variable.
print("Chairs :", chairs.value())
print("Profit :", pulp.value(prob.objective))  #> `pulp.value()` evaluates any expression, here the objective, at the solution.
```

### Reading the result

The solver reports `Optimal`, which means it **proved** that no other feasible plan earns more. Make 30 tables and 40 chairs for a profit of $4,100. Check it by hand: carpentry uses 4·30 + 3·40 = 240 hours and painting uses 2·30 + 40 = 100 hours, so both resources are used completely. Constraints that are used up exactly like this are called **binding** (or tight).

Notice that the answer sits at a corner of the feasible region in the figure. That is not a coincidence: whenever a linear program has an optimal solution, at least one optimal solution is a corner point. Chapter 1 explains why.

:::tip Why decimals like 30.0?
PuLP treats variables as continuous (real numbers) unless you say otherwise, so values print as floats. If fractional furniture were possible here, the solver might return 30.5. Example E04 shows how to demand whole numbers with `cat="Integer"`.
:::

:::try
1. Raise the chair profit to $60. Does the plan change? (Hint: compare the slope of the profit line with the slopes of the two constraints.)
2. Add a constraint that at least 35 chairs must be made for a standing order: `prob += chairs >= 35, "order"`.
3. Change `pulp.LpMaximize` to `pulp.LpMinimize` and explain the answer you get.
:::

@example E02 | easy | The Student Diet: Data in Dictionaries | indexed variables, sums over sets, minimization | `add_variable_dicts`, `lpSum`, `LpMinimize`, `upBound`

### The problem

A student wants the cheapest daily menu built from six foods that still meets three nutrition targets: at least **2,000 kcal**, **55 g of protein** and **800 mg of calcium**. For variety, no food may be eaten more than **4 servings** a day. Servings can be fractional (half a banana is fine). The data per serving are:

| Food | Cost ($) | Energy (kcal) | Protein (g) | Calcium (mg) |
|---|---|---|---|---|
| oats | 0.30 | 150 | 5 | 20 |
| milk | 0.40 | 120 | 8 | 300 |
| eggs | 0.25 | 75 | 6 | 25 |
| banana | 0.20 | 105 | 1 | 6 |
| lentils | 0.35 | 230 | 18 | 38 |
| rice | 0.15 | 205 | 4 | 16 |

What should the student eat, and what does the menu cost?

### The model on paper

Let $F$ be the set of foods and $N$ the set of nutrients. Let $c_f$ be the cost of food $f$, $a_{nf}$ the amount of nutrient $n$ in one serving of $f$, and $r_n$ the requirement for nutrient $n$.

```model
variables | x_f = servings of food f,  0 \le x_f \le 4
minimize | \sum_{f \in F} c_f x_f  ## daily cost
subject to | \sum_{f \in F} a_{nf} x_f \ge r_n   \forall n \in N  ## one constraint per nutrient
```

The key idea is that one line of mathematics with "for all $n$" becomes a **loop** in Python, and a $\sum$ becomes `lpSum`.

### The code, line by line

```pulp
import pulp  #> Load PuLP.

cost = {"oats": .30, "milk": .40, "eggs": .25,  #> Data live in ordinary Python dictionaries keyed by food name.
        "banana": .20, "lentils": .35, "rice": .15}
nutr = {  #> Nutrient table: `nutr[n][f]` is the amount of nutrient `n` in food `f`.
 "kcal":    {"oats": 150, "milk": 120, "eggs": 75,
             "banana": 105, "lentils": 230,
             "rice": 205},
 "protein": {"oats": 5, "milk": 8, "eggs": 6,
             "banana": 1, "lentils": 18, "rice": 4},
 "calcium": {"oats": 20, "milk": 300, "eggs": 25,
             "banana": 6, "lentils": 38, "rice": 16},
}
need = {"kcal": 2000, "protein": 55, "calcium": 800}  #> Right-hand sides $r_n$.
foods = list(cost)  #> The set $F$: `list(dict)` gives the keys.

prob = pulp.LpProblem("Diet", pulp.LpMinimize)  #> We want the **smallest** cost, so `LpMinimize`.
x = prob.add_variable_dicts("serv", foods,  #> One variable per food, returned as a dict: `x["milk"]` is the milk variable. Names become `serv_milk`, etc.
                            lowBound=0, upBound=4)  #> Bounds are set at creation: $0 \le x_f \le 4$.

prob += pulp.lpSum(cost[f] * x[f] for f in foods)  #> Objective $\sum_f c_f x_f$. `lpSum` adds up a generator of terms efficiently.

for n in need:  #> "for all $n \in N$" becomes a Python `for` loop.
    prob += (pulp.lpSum(nutr[n][f] * x[f]  #> Total amount of nutrient `n` in the menu…
                        for f in foods) >= need[n],
             f"min_{n}")  #> …must reach the requirement. The f-string gives each constraint a unique name.

stats = prob.solve(pulp.COIN_CMD(msg=False))  #> Solve with CBC, quietly.
print(stats.status_str)
for f in foods:  #> Print only foods that are actually used.
    if x[f].value() > 1e-6:  #> Compare with a small tolerance, never with `== 0`: solvers work in floating point.
        print(f"{f:8s} {x[f].value():5.2f} servings")
print(f"Cost: ${pulp.value(prob.objective):.2f}")  #> Evaluate the objective at the solution.
```

### Reading the result

The cheapest menu costs $2.83 and uses four foods. Lentils and rice hit the 4-serving cap: they are the cheapest sources of protein and energy, and without the cap the solver would use even more of them. Milk is the cheapest source of calcium, and a small amount of banana fills the remaining energy gap. Oats and eggs are never the cheapest way to meet any target, so they are left out.

Notice that only two foods (milk and banana) end up strictly *between* their bounds; the others sit at 0 or at 4. That is a general property of corner-point solutions: the number of variables strictly between their bounds is at most the number of constraints (here three nutrients). It is why diet LPs produce monotonous menus unless you add variety rules.

:::key The pattern you will reuse everywhere
**Data in dictionaries → variables in a dictionary with the same keys → `lpSum` over the keys.** Nearly every model in this book follows this shape. If your data are in a pandas DataFrame, turn columns into dictionaries with `df.set_index("food")["cost"].to_dict()`.
:::

:::try
Add a fourth nutrient, fibre (oats 4 g, milk 0, eggs 0, banana 3, lentils 8, rice 1), with a minimum of 25 g. Only the data dictionaries change; the model code stays the same.
:::

@example E03 | easy | Splitting an Investment: Percentage Rules | ratio constraints written linearly | `add_variable_dicts`, `lpSum`, named constraints

### The problem

A research grant office may invest up to **$100,000** across four funds with these expected annual returns: bonds 4%, an index fund 7%, a technology fund 11% and a real-estate fund 6%. Policy requires that:

1. at least **30%** of the amount invested is in bonds;
2. no more than **20%** of the amount invested is in technology;
3. the index fund holds at least as much as the technology fund;
4. real estate holds at most **$25,000**.

How should the money be split to maximize expected return?

### Turning percentages into linear constraints

"Bonds are at least 30% of the total invested" seems to need a division: $b / T \ge 0.3$, where $T$ is the total. Division by a variable is **not linear**, so we multiply both sides by $T$ (which is never negative): $b \ge 0.3\,T$. Because $T$ is itself a sum of variables, this is a perfectly linear constraint. This trick works for every "share of a total" rule.

```model
maximize | 0.04b + 0.07i + 0.11t + 0.06r
subject to | b + i + t + r \le 100000  ## budget
 | b \ge 0.30 (b + i + t + r)  ## ≥ 30% bonds
 | t \le 0.20 (b + i + t + r)  ## ≤ 20% technology
 | i \ge t
 | r \le 25000
 | b, i, t, r \ge 0
```

### The code, line by line

```pulp
import pulp

ret = {"bonds": .04, "index": .07,  #> Expected return per dollar for each fund.
       "tech": .11, "realty": .06}
prob = pulp.LpProblem("Grant", pulp.LpMaximize)
a = prob.add_variable_dicts("amt", ret, lowBound=0)  #> Dollars put in each fund. Passing the dict uses its keys as indices.
total = pulp.lpSum(a.values())  #> An **expression** for the total invested. We store it in a Python variable and reuse it; it is not a decision variable.

prob += pulp.lpSum(ret[f] * a[f] for f in ret)  #> Objective: total expected return in dollars.
prob += total <= 100_000, "budget"  #> Underscores in numbers are just for readability.
prob += a["bonds"] >= 0.30 * total, "bond_share"  #> The percentage rule written as a linear constraint.
prob += a["tech"] <= 0.20 * total, "tech_share"
prob += a["index"] >= a["tech"], "index_vs_tech"  #> Variables may appear on both sides; PuLP moves everything to one side internally.
prob += a["realty"] <= 25_000, "realty_cap"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str)
for f in ret:
    print(f"{f:7s} ${a[f].value():>10,.0f}")  #> Format with thousands separators.
print(f"Return  ${pulp.value(prob.objective):>10,.0f}")
print(f"Total   ${pulp.value(total):>10,.0f}")  #> `pulp.value` works on any expression, not just the objective.
```

### Reading the result

All $100,000 is invested, because more money always means more return here. Technology gets exactly its 20% cap ($20,000) because it has the highest return, and bonds sit exactly at their 30% minimum ($30,000). The remaining $50,000 goes to the index fund, which at 7% beats real estate (6%), so real estate gets nothing and the "index ≥ tech" rule is satisfied with room to spare. The binding constraints are the budget, the bond floor and the tech cap. This is typical: the optimum pushes against exactly the rules that stand between you and more return.

:::warn Common mistake
Writing `a["bonds"] / total >= 0.3` raises an error, because PuLP cannot divide by an expression. Always multiply out the denominator.
:::

@example E04 | easy | Buses for a School Trip: Integer Variables | integer programming, LP relaxation, rounding | `cat="Integer"`, `upBound`, solving twice

### The problem

A school must take **330 students** on a trip. It can hire coaches (50 seats, **$900** each) and minibuses (20 seats, **$340** each). At most **6 coaches** are available, and the school has only **11 drivers** (one per vehicle). Vehicles cannot be hired in fractions. What is the cheapest choice of vehicles?

To see why integer variables matter, we will solve the model twice: once allowing fractions (the **LP relaxation**) and once requiring whole vehicles.

```model
minimize | 900c + 340m
subject to | 50c + 20m \ge 330  ## seats
 | c + m \le 11  ## drivers
 | 0 \le c \le 6,  m \ge 0  ## coach availability
 | c, m \in \mathbb{Z}  ## whole vehicles (second solve only)
```

### The code, line by line

```pulp
import pulp

for kind in ["Continuous", "Integer"]:  #> Build and solve the same model twice, changing only the variable category.
    prob = pulp.LpProblem("Trip", pulp.LpMinimize)
    c = prob.add_variable("coaches", lowBound=0,  #> `cat` sets the variable type: `"Continuous"` (default), `"Integer"` or `"Binary"`.
                          upBound=6, cat=kind)
    m = prob.add_variable("minibuses", lowBound=0,
                          cat=kind)
    prob += 900*c + 340*m, "cost"
    prob += 50*c + 20*m >= 330, "seats"  #> Enough seats for every student.
    prob += c + m <= 11, "drivers"
    stats = prob.solve(pulp.COIN_CMD(msg=False))
    print(f"{kind:10s} coaches={c.value():.2f} "  #> Same printing for both runs so we can compare.
          f"minibuses={m.value():.2f} "
          f"cost={stats.objective:.1f}")  #> `stats.objective` holds the objective value in PuLP 4.
```

### Reading the result

Per seat, a minibus ($17) is cheaper than a coach ($18), so the relaxation uses as many minibuses as the drivers allow and fills the rest with a fraction of a coach: 3.67 coaches and 7.33 minibuses for $5,793. Fractions of vehicles are meaningless. Rounding to the nearest whole numbers (4 coaches, 7 minibuses) is feasible and costs $5,980. The integer model finds something better that rounding would never suggest: **5 coaches and 4 minibuses for $5,860**. Because it uses fewer vehicles, the driver limit no longer binds and the mix flips towards coaches.

Two facts are worth memorising. First, the integer optimum ($5,860) can never be cheaper than the relaxation ($5,793), because adding the integer requirement only removes options. Second, the optimal integer plan need not be anywhere near the LP solution.

:::key Rounding is not optimizing
Rounding an LP solution can be infeasible (it breaks constraints) or, as here, more expensive than necessary. Declare variables integer and let the solver do branch-and-bound (Section 1.6). The LP value is still useful: it is a **bound** that tells you how good an integer answer could possibly be.
:::

@example E05 | easy | Packing a Hiking Bag: Binary Choices | 0–1 knapsack, yes/no decisions | `cat=pulp.LpBinary`, `add_variable_dicts`, reading binaries

### The problem

A hiker can carry at most **8 kg**. Nine items are available, each with a weight and a usefulness score (higher is better). Each item is either taken or left behind. Which items maximize total usefulness without exceeding the weight limit?

| Item | Weight (kg) | Usefulness |
|---|---|---|
| tent | 3.5 | 10 |
| sleeping bag | 2.0 | 9 |
| stove | 1.2 | 6 |
| water filter | 0.5 | 7 |
| camera | 0.8 | 4 |
| book | 0.6 | 2 |
| first-aid kit | 0.4 | 8 |
| rain jacket | 1.5 | 7 |
| food pack | 2.5 | 9 |

### The model on paper

A **binary variable** is an integer variable restricted to 0 or 1. It is the standard way to model a yes/no decision: $y_i = 1$ means "take item $i$".

```model
maximize | \sum_i v_i y_i
subject to | \sum_i w_i y_i \le 8
 | y_i \in \{0, 1\}  ## take it or leave it
```

### The code, line by line

```pulp
import pulp

items = {  #> item: (weight in kg, usefulness).
    "tent": (3.5, 10), "sleeping_bag": (2.0, 9),
    "stove": (1.2, 6), "water_filter": (0.5, 7),
    "camera": (0.8, 4), "book": (0.6, 2),
    "first_aid": (0.4, 8), "rain_jacket": (1.5, 7),
    "food_pack": (2.5, 9),
}
prob = pulp.LpProblem("Knapsack", pulp.LpMaximize)
take = prob.add_variable_dicts("take", items,  #> One variable per item…
                               cat=pulp.LpBinary)  #> …each restricted to 0 or 1. `pulp.LpBinary` is the constant `"Binary"`; no bounds needed.

prob += pulp.lpSum(v * take[i]  #> Unpack the tuple: `w` is the weight, `v` the value.
                   for i, (w, v) in items.items())
weight = pulp.lpSum(w * take[i]  #> Store the total-weight expression in a Python variable…
                    for i, (w, v) in items.items())
prob += weight <= 8, "weight"  #> …then constrain it. Splitting long constraints this way keeps lines short.

stats = prob.solve(pulp.COIN_CMD(msg=False))
chosen = [i for i in items  #> Collect items whose variable is (numerically) 1.
          if take[i].value() > 0.5]  #> Use `> 0.5`, not `== 1`: a solver may return 0.9999999.
print(stats.status_str, "| score:", stats.objective)
print("Take:", ", ".join(chosen))
used = sum(items[i][0] for i in chosen)  #> Plain Python on the results: total weight of the chosen items.
print("Weight used:", used, "kg")
```

### Reading the result

The tent is left behind even though it is the most useful single item: at 3.5 kg it would push out several light, high-value items. Ranking items by "usefulness per kg" is a good heuristic, but only the integer program guarantees the best combination. With 9 items there are 2⁹ = 512 combinations, which a computer could check one by one; with 200 items there are more combinations than atoms in the universe, but branch-and-bound still solves such knapsacks in a fraction of a second.

:::tip Reading binary results safely
Always test binaries with `> 0.5` (or use `round(var.value())`). Solvers work with tolerances, and an "integer" may come back as `0.99999999` or `1e-10`.
:::

:::try
The stove is useless without the food pack. Add the rule "if stove then food pack": `prob += take["stove"] <= take["food_pack"]`. This **implication** pattern is explained in Section 8.4.
:::

@example E06 | easy | Shipping Cement Across Bangladesh: The Transportation Problem | two-index variables, supply and demand constraints | `add_variable_dicts` with two index lists, nested `lpSum`

### The problem

A cement company has three plants and four regional depots. Each plant has a monthly supply (tonnes), each depot a demand, and each plant–depot route a cost per tonne (in taka). Total supply equals total demand (1,000 t). Find the cheapest shipping plan.

| Cost (Tk/t) | Sylhet | Rajshahi | Barishal | Rangpur | **Supply** |
|---|---|---|---|---|---|
| Dhaka | 8 | 7 | 6 | 9 | **300** |
| Chattogram | 9 | 12 | 8 | 14 | **400** |
| Khulna | 13 | 6 | 5 | 10 | **300** |
| **Demand** | **250** | **350** | **200** | **200** | |

### The model on paper

```model
variables | x_{pd} \ge 0  ## tonnes shipped from plant p to depot d
minimize | \sum_p \sum_d c_{pd} x_{pd}
subject to | \sum_d x_{pd} = s_p   \forall p  ## each plant ships its whole supply
 | \sum_p x_{pd} = r_d   \forall d  ## each depot receives its demand
```

### The code, line by line

```pulp
import pulp

plants = ["Dhaka", "Chattogram", "Khulna"]
depots = ["Sylhet", "Rajshahi", "Barishal", "Rangpur"]
supply = {"Dhaka": 300, "Chattogram": 400,
          "Khulna": 300}
demand = {"Sylhet": 250, "Rajshahi": 350,
          "Barishal": 200, "Rangpur": 200}
rows = [[8, 7, 6, 9], [9, 12, 8, 14], [13, 6, 5, 10]]  #> The cost table as a list of rows…
cost = {(p, d): rows[i][j]  #> …converted to a dict keyed by (plant, depot). A dict comprehension with `enumerate` does it in one line.
        for i, p in enumerate(plants)
        for j, d in enumerate(depots)}

prob = pulp.LpProblem("Transport", pulp.LpMinimize)
x = prob.add_variable_dicts("ship", (plants, depots),  #> A **tuple of index lists** creates a nested dict: `x["Dhaka"]["Sylhet"]`. Names look like `ship_Dhaka_Sylhet`.
                            lowBound=0)

prob += pulp.lpSum(cost[p, d] * x[p][d]  #> A double sum is a generator with two `for` clauses.
                   for p in plants for d in depots)
for p in plants:  #> One supply constraint per plant.
    prob += (pulp.lpSum(x[p][d] for d in depots)
             == supply[p], f"supply_{p}")  #> `==` makes an equality constraint.
for d in depots:  #> One demand constraint per depot.
    prob += (pulp.lpSum(x[p][d] for p in plants)
             == demand[d], f"demand_{d}")

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| cost: Tk", stats.objective)
for p in plants:
    for d in depots:
        if x[p][d].value() > 1e-6:  #> Show only routes that are used.
            q = x[p][d].value()
            print(f"  {p:10s} -> {d:9s} {q:5.0f} t")
```

### Reading the result

Only six of the twelve routes are used. This is a general property: an optimal corner solution of a transportation problem with $m$ plants and $n$ depots uses at most $m + n - 1$ routes. Note also that every shipment is a whole number even though we never asked for integers. Transportation problems with whole-number supplies and demands always have whole-number optimal corner solutions (their constraint matrix is **totally unimodular**), so you get integrality for free.

:::tip Unbalanced problems
If total supply exceeds demand, change the supply constraints to `<=` (plants need not ship everything). If demand exceeds supply, the model is infeasible as written; add a "shortage" variable for each depot with a high penalty cost.
:::

@example E07 | easy | Assigning Analysts to Tasks: The Assignment Problem | one-to-one matching, binary two-index variables | `add_variable_dict` (tuple keys), `lpSum`, `==` constraints

### The problem

A lab manager must give four data-analysis tasks to four research assistants, **one task each**. The table shows how many hours each person would need for each task. Which assignment minimizes total hours?

| Hours | Cleaning | Modelling | Visualising | Reporting |
|---|---|---|---|---|
| Ayesha | 9 | 12 | 7 | 10 |
| Rafi | 6 | 14 | 9 | 8 |
| Nusrat | 11 | 8 | 10 | 12 |
| Tanvir | 7 | 10 | 6 | 9 |

### The model on paper

```model
variables | y_{pt} \in \{0,1\}  ## 1 if person p does task t
minimize | \sum_{p,t} h_{pt} y_{pt}
subject to | \sum_t y_{pt} = 1   \forall p  ## each person gets exactly one task
 | \sum_p y_{pt} = 1   \forall t  ## each task gets exactly one person
```

### The code, line by line

This time we use `add_variable_dict` (singular), which returns a **flat** dictionary keyed by tuples, `y[("Rafi", "Cleaning")]`, instead of the nested dictionary that `add_variable_dicts` returns. Both are fine; use whichever makes your code read more naturally.

```pulp
import pulp

people = ["Ayesha", "Rafi", "Nusrat", "Tanvir"]
tasks = ["Cleaning", "Modelling", "Visualising",
         "Reporting"]
H = [[9, 12, 7, 10], [6, 14, 9, 8],
     [11, 8, 10, 12], [7, 10, 6, 9]]
hours = {(p, t): H[i][j] for i, p in enumerate(people)
         for j, t in enumerate(tasks)}

prob = pulp.LpProblem("Assign", pulp.LpMinimize)
y = prob.add_variable_dict("y", (people, tasks),  #> Flat dict with keys `(person, task)` covering every combination.
                           cat=pulp.LpBinary)

prob += pulp.lpSum(hours[k] * y[k] for k in y)  #> Iterating over a dict gives its keys, here every `(p, t)` pair.
for p in people:
    prob += (pulp.lpSum(y[p, t] for t in tasks)  #> `y[p, t]` is shorthand for `y[(p, t)]`.
             == 1, f"one_task_{p}")
for t in tasks:
    prob += (pulp.lpSum(y[p, t] for p in people)
             == 1, f"one_person_{t}")

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| hours:", stats.objective)
for (p, t), var in y.items():  #> `.items()` yields `(key, variable)` pairs; unpack the key directly.
    if var.value() > 0.5:
        print(f"  {p:7s} -> {t}")
```

### Reading the result

Each person gets exactly one task. Note that nobody is necessarily given their personal fastest task: Tanvir is fastest at Visualising, but the best *team* plan may give that task to someone else. Like the transportation problem, the assignment problem is totally unimodular, so even if you declared the variables continuous between 0 and 1 the solver would return a 0/1 answer. Declaring them binary is still good practice, because it documents your intent and protects you if you later add side constraints.

@example E08 | easy | Mixing Poultry Feed: The Blending Problem | blending, percentage requirements on a mixture | `add_variable_dicts`, constraints built from a nutrient table

### The problem

A feed mill must produce **1,000 kg** of poultry feed by blending four ingredients. The final mix must contain **at least 20% protein**, **at least 3% fat** and **at most 5% fibre**. For palatability, fishmeal may be at most **10%** of the mix. Find the cheapest blend.

| Ingredient | Protein | Fat | Fibre | Cost ($/kg) |
|---|---|---|---|---|
| corn | 9% | 4% | 2% | 0.30 |
| soybean meal | 44% | 1% | 7% | 0.55 |
| fishmeal | 60% | 9% | 1% | 1.10 |
| wheat bran | 15% | 4% | 11% | 0.20 |

### The model on paper

Because the batch size is fixed at 1,000 kg, "at least 20% protein" means "at least 200 kg of protein". If the batch size were a variable, we would use the share-of-total trick from E03.

```model
variables | x_i \ge 0  ## kg of ingredient i in the batch
minimize | \sum_i c_i x_i
subject to | \sum_i x_i = 1000  ## batch size
 | \sum_i p_i x_i \ge 0.20 \cdot 1000  ## protein
 | \sum_i f_i x_i \ge 0.03 \cdot 1000  ## fat
 | \sum_i b_i x_i \le 0.05 \cdot 1000  ## fibre
 | x_{fish} \le 0.10 \cdot 1000
```

### The code, line by line

```pulp
import pulp

ingr = {  #> ingredient: (protein, fat, fibre, cost per kg). Percentages are stored as fractions.
    "corn":     (0.09, 0.04, 0.02, 0.30),
    "soymeal":  (0.44, 0.01, 0.07, 0.55),
    "fishmeal": (0.60, 0.09, 0.01, 1.10),
    "bran":     (0.15, 0.04, 0.11, 0.20),
}
BATCH = 1000  #> Upper-case names for fixed parameters are a common convention.
P, F, B, C = 0, 1, 2, 3  #> Readable positions inside each tuple.

prob = pulp.LpProblem("Feed", pulp.LpMinimize)
kg = prob.add_variable_dicts("kg", ingr, lowBound=0)

def amount(k):  #> A small helper: total kilograms of property `k` in the mix. Helpers keep constraints short and readable.
    return pulp.lpSum(ingr[i][k] * kg[i] for i in ingr)

prob += amount(C), "cost"  #> Cost per kg times kg gives dollars; the helper works for cost too.
prob += pulp.lpSum(kg.values()) == BATCH, "batch"
prob += amount(P) >= 0.20 * BATCH, "protein"
prob += amount(F) >= 0.03 * BATCH, "fat"
prob += amount(B) <= 0.05 * BATCH, "fibre"
prob += kg["fishmeal"] <= 0.10 * BATCH, "fish_cap"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, f"| ${stats.objective:.2f}")
for i in ingr:
    print(f"  {i:9s}{kg[i].value():8.1f} kg")
for name, k in [("protein", P), ("fat", F),  #> Report the achieved percentages as a check.
                ("fibre", B)]:
    share = pulp.value(amount(k)) / BATCH
    print(f"  {name:8s}{share:7.1%}")
```

### Reading the result

The protein requirement is met exactly at 20%: protein is expensive, so the solver never adds more than needed. Fishmeal, the richest but most expensive protein source, is not used at all: soybean meal delivers protein more cheaply. Fibre also hits its 5% ceiling, because bran is the cheapest ingredient and the solver uses as much of it as the fibre limit allows. Printing the achieved percentages is a good habit: it confirms that the model means what you intended.

@example E09 | easy | Staffing a 24-Hour Help Desk: Covering Shifts | cyclic shift scheduling, integer variables, modular indexing | `add_variable_dicts` with `range`, `%` for wrap-around, `cat="Integer"`

### The problem

A university IT help desk runs 24 hours a day, split into six 4-hour blocks. The minimum number of staff needed in each block is:

| Block | 00–04 | 04–08 | 08–12 | 12–16 | 16–20 | 20–24 |
|---|---|---|---|---|---|---|
| Staff needed | 5 | 8 | 12 | 10 | 14 | 6 |

Every staff member works **8 consecutive hours**, that is, two consecutive blocks, and a shift starting at 20:00 continues into the next day's 00–04 block. How many people should start work at the beginning of each block so that every block is covered with the fewest staff in total?

### The model on paper

Let $x_t$ be the number of people who **start** in block $t$. Block $t$ is covered by those who started in block $t$ and those who started in the previous block $t - 1$ (with block 0's previous block being block 5).

```model
minimize | \sum_{t=0}^{5} x_t
subject to | x_t + x_{(t-1) \bmod 6} \ge d_t   \forall t
 | x_t \in \mathbb{Z},  x_t \ge 0
```

### The code, line by line

```pulp
import pulp

need = [5, 8, 12, 10, 14, 6]  #> Staff needed in blocks 0..5.
T = range(len(need))  #> `range(6)` is a perfectly good index set.
labels = ["00-04", "04-08", "08-12",
          "12-16", "16-20", "20-24"]

prob = pulp.LpProblem("HelpDesk", pulp.LpMinimize)
start = prob.add_variable_dicts("start", T, lowBound=0,  #> `start[t]` = people beginning work in block `t`.
                                cat="Integer")  #> The string `"Integer"` and the constant `pulp.LpInteger` are interchangeable.

prob += pulp.lpSum(start[t] for t in T), "staff"
for t in T:
    prev = (t - 1) % len(need)  #> Python's `%` wraps around: for `t = 0`, `(0-1) % 6` is 5, the 20–24 block of the previous day.
    prob += (start[t] + start[prev] >= need[t],
             f"cover_{t}")

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| staff:", stats.objective)
for t in T:
    s, sp = start[t].value(), start[(t-1) % 6].value()  #> Recompute coverage to show any surplus in each block.
    print(f"  {labels[t]}  start {s:3.0f}"
          f"  on duty {s + sp:3.0f}  need {need[t]:3d}")
```

### Reading the result

The solver needs **31 people**. Is that really the minimum? A quick bound says each person covers two blocks, so at least half the total demand, 55/2 = 27.5, that is 28 people. But a sharper argument proves 31: add up the three constraints for blocks 00–04, 08–12 and 16–20. Every starting variable appears in exactly one of them, so the total staff is at least 5 + 12 + 14 = 31. The solver's answer meets this bound, so it is provably optimal, and the printout shows where the unavoidable surplus sits (the 04–08 and 12–16 blocks).

This kind of hand-made bound is a useful habit in research: it tells you whether a solver's answer is plausible and, for heuristics, how far from optimal they might be. The same model handles nurses, call centres, bus drivers and security guards: only the block lengths and the coverage pattern change.

:::try
Allow 4-hour part-time staff who cost 60% of a full-timer, and change the objective to minimize cost. You will need a second family of variables, `part[t]`, that covers only block `t`.
:::

@example E10 | easy | What Is One More Hour Worth? Shadow Prices and Slack | sensitivity analysis, duals, reduced costs, re-solving | `constraints()`, `.pi`, `.slack`, `.dj`, `HiGHS`, `get_constraint_by_name`, `changeRHS`

### The problem

A workshop makes three products, A, B and C, with profits of $30, $40 and $35 per unit. Each unit uses machine time, labour and material:

| Resource | A | B | C | Available |
|---|---|---|---|---|
| machine (h) | 2 | 3 | 2 | 120 |
| labour (h) | 4 | 2 | 3 | 160 |
| material (kg) | 3 | 3 | 4 | 150 |

Find the best production plan. Then answer the manager's real questions: *Which resources are scarce? How much should we pay for one extra hour of machine time? How far would the profit of the unused product have to rise before we should make it?*

### Background in two sentences

The **shadow price** (dual value, `pi`) of a constraint is how much the optimal objective would improve if its right-hand side increased by one unit, assuming everything else stays the same. The **slack** is how much of the resource is left unused; a constraint with positive slack always has a shadow price of zero. The **reduced cost** (`dj`) of a variable that is zero at the optimum says how much its objective coefficient must improve before it becomes worth using. Section 1.8 explains these ideas in more depth.

### The code, line by line

```pulp
import pulp

profit = {"A": 30, "B": 40, "C": 35}
use = {"machine":  {"A": 2, "B": 3, "C": 2},
       "labour":   {"A": 4, "B": 2, "C": 3},
       "material": {"A": 3, "B": 3, "C": 4}}
cap = {"machine": 120, "labour": 160, "material": 150}

def build():  #> A function that builds a fresh model, so we can solve variants cleanly.
    prob = pulp.LpProblem("Mix", pulp.LpMaximize)
    x = prob.add_variable_dicts("make", profit,
                                lowBound=0)
    prob += pulp.lpSum(profit[p] * x[p] for p in profit)
    for r in cap:
        used = pulp.lpSum(use[r][p] * x[p]
                          for p in profit)
        prob += used <= cap[r], r  #> Name each constraint after its resource so we can find it later.
    return prob, x

prob, x = build()
stats = prob.solve(pulp.HiGHS(msg=False))  #> HiGHS reports duals with the textbook sign for maximization problems (see the warning below).
print(stats.status_str, "| profit:",
      round(stats.objective, 2))
for p in profit:
    print(f"  make {p}: {x[p].value():6.2f}"  #> `.dj` is the reduced cost of a variable.
          f"  reduced cost {x[p].dj:6.2f}")
for c in prob.constraints():  #> `constraints()` returns all constraints as a list (PuLP 4).
    print(f"  {c.name:8s} shadow price {c.pi:6.2f}"  #> `.pi` is the shadow price; `.slack` the unused amount.
          f"  slack {c.slack:6.2f}")

prob2, x2 = build()  #> Verify the machine shadow price by re-solving with one more machine hour.
prob2.get_constraint_by_name("machine").changeRHS(121)  #> Look a constraint up by name and change its right-hand side.
s2 = prob2.solve(pulp.HiGHS(msg=False))
print("profit with 121 machine hours:",
      round(s2.objective, 2))
```

### Reading the result

The output answers all three questions:

- **Which resources are scarce?** Those with zero slack and a positive shadow price. A resource with positive slack is not limiting: buying more of it is worthless (shadow price 0).
- **What is an extra machine hour worth?** Its shadow price. The re-solve with 121 hours confirms it: the profit rises by exactly that amount. Shadow prices are valid only within a range of right-hand-side values; beyond that the set of binding constraints changes and so does the price.
- **When would the unused product become worthwhile?** Product A is not made, and its reduced cost is −0.83: its profit would have to rise by about $0.83 (to roughly $30.83) before making it would pay. Products already in the plan have a reduced cost of zero. (Values such as `-0.00` are just floating-point zeros printed with a sign.)

:::warn Dual signs depend on the solver
In PuLP 4.3.1, HiGHS reports shadow prices for maximization problems with the economic sign shown above (positive for a scarce resource). CBC (`COIN_CMD`) reports the same magnitudes with the **opposite sign** for maximization problems, because it internally minimizes the negated objective. For minimization problems both agree. Whichever solver you use, check one shadow price by re-solving with a slightly larger right-hand side, as the last five lines of the code do. Also remember that **duals are only meaningful for linear programs**; for models with integer variables, the values PuLP reports come from the final LP and should not be interpreted as prices.
:::
