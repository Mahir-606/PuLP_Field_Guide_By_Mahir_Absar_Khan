## The six-step recipe

Every PuLP model, of any size, is written in the same six steps. Learn this shape and you can read any example in the book at a glance.

:::recipe The six steps
1. **Import and data.** `import pulp`; put parameters in dictionaries, lists or DataFrames.
2. **Create the problem.** `prob = pulp.LpProblem("name", pulp.LpMinimize)` or `pulp.LpMaximize`.
3. **Create the variables** through the problem: `prob.add_variable(...)` or a family with `prob.add_variable_dicts(...)`.
4. **Set the objective.** `prob += expression` (the first expression without a comparison), or `prob.setObjective(expression)`.
5. **Add the constraints.** `prob += expression <= number, "name"`, usually inside loops.
6. **Solve and read the results.** `stats = prob.solve(...)`, check `stats.status_str`, then read `var.value()` and `pulp.value(prob.objective)`.
:::

## A first model, step by step

**Problem.** A small bakery makes bread and cakes. A batch of bread needs 2 kg of flour and 1 hour of oven time and earns $30; a batch of cakes needs 1 kg of flour and 2 hours of oven time and earns $40. Today there are 10 kg of flour and 12 oven hours. How many batches of each maximize profit, if only whole batches can be made?

```pulp
# Step 1: import and data
import pulp  #> Step 1. Import PuLP.

profit = {"bread": 30, "cake": 40}  #> Data: profit per batch…
flour = {"bread": 2, "cake": 1}  #> …flour use (kg per batch)…
oven = {"bread": 1, "cake": 2}  #> …and oven use (hours per batch).
FLOUR_KG, OVEN_H = 10, 12  #> Available resources.

# Step 2: create the problem
prob = pulp.LpProblem("Bakery", pulp.LpMaximize)  #> Step 2. A named, empty maximization problem.

# Step 3: create the variables
batches = prob.add_variable_dicts(  #> Step 3. One integer, non-negative variable per product, keyed by product name.
    "batches", profit, lowBound=0, cat="Integer")

# Step 4: objective
prob += pulp.lpSum(profit[p] * batches[p] for p in profit)  #> Step 4. Total profit. The first expression added becomes the objective.

# Step 5: constraints
prob += (pulp.lpSum(flour[p] * batches[p] for p in profit)  #> Step 5. Flour used ≤ flour available…
         <= FLOUR_KG, "flour")
prob += (pulp.lpSum(oven[p] * batches[p] for p in profit)  #> …and oven hours used ≤ hours available.
         <= OVEN_H, "oven")

# Step 6: solve and read results
stats = prob.solve(pulp.COIN_CMD(msg=False))  #> Step 6. Solve with CBC without printing its log.
print("Status:", stats.status_str)
for p in profit:
    print(f"  {p}: {batches[p].value():.0f} batches")
print("Profit: $", pulp.value(prob.objective))
```

The bakery should make 2 batches of bread and 5 of cakes for $260. Check by hand: flour 2·2 + 5 = 9 kg ≤ 10 and oven 2 + 2·5 = 12 h ≤ 12.

## Looking inside the model

Two tools let you see exactly what PuLP built, which is the first thing to do when results look wrong.

```pulp
import pulp

prob = pulp.LpProblem("Bakery", pulp.LpMaximize)
b = prob.add_variable("bread", 0, cat="Integer")
c = prob.add_variable("cake", 0, cat="Integer")
prob += 30*b + 40*c, "profit"
prob += 2*b + c <= 10, "flour"
prob += b + 2*c <= 12, "oven"

print(prob)  #> `print(prob)` shows the objective, every constraint and every variable in readable form.
prob.writeLP("bakery.lp")  #> Writes the same model as a standard LP file you can open in any text editor or give to another solver.
print(open("bakery.lp").read())  #> Show the file's contents.
```

Reading the printed model aloud ("maximize 30 bread plus 40 cake, subject to flour: 2 bread plus cake at most 10…") is the quickest way to catch a wrong coefficient, a flipped inequality or a missing constraint.

## A template to copy

Start every new model from this skeleton and fill in the blanks. It includes the checks that prevent the most common mistakes.

```pulp-static
import pulp

# ---------- 1. data ----------
ITEMS = [...]                          #> Sets: lists or ranges.
cost = {...}                           #> Parameters: dicts keyed by set elements.

# ---------- 2. problem ----------
prob = pulp.LpProblem("MyModel", pulp.LpMinimize)

# ---------- 3. variables ----------
x = prob.add_variable_dicts("x", ITEMS, lowBound=0)

# ---------- 4. objective ----------
prob += pulp.lpSum(cost[i] * x[i] for i in ITEMS), "cost"

# ---------- 5. constraints ----------
for i in ITEMS:
    prob += x[i] >= ..., f"min_{i}"    #> Unique, meaningful names.

# ---------- 6. solve and check ----------
stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
print(stats.status_str)
if not stats.has_solution:              #> Never read values without a solution.
    raise SystemExit("No feasible solution: see Chapter 9")
for i in ITEMS:
    if x[i].value() > 1e-6:
        print(i, x[i].value())
print("objective:", pulp.value(prob.objective))
```

## Naming conventions that save time

- **Name every constraint family** with an f-string that includes its index: `f"capacity_{plant}"`. Names appear in `print(prob)`, LP files, error messages and dual reports.
- **Use names made of letters, digits and underscores.** PuLP replaces spaces (and some other characters) with underscores, so `"my var"` becomes `my_var`; avoid surprises by not using them.
- **Never reuse a name** for two variables or two constraints. PuLP 4.3.1 accepts duplicates when you create them but raises `PulpError: Repeated variable names` (or constraint names) when you solve.
- **Use upper case for fixed parameters** (`CAP`, `BUDGET`) and lower case for variables and data structures. It makes models readable at a glance.
