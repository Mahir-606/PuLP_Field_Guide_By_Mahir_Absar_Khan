"""
Chapter 3, section 3.4: A template to copy
Chapter title: The Anatomy of a PuLP Model
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

NOTE: this is a template / fragment for reference.
Fill in the '...' parts before running it.
"""
import pulp

# ---------- 1. data ----------
# Sets: lists or ranges.
ITEMS = [...]
# Parameters: dicts keyed by set elements.
cost = {...}

# ---------- 2. problem ----------
prob = pulp.LpProblem("MyModel", pulp.LpMinimize)

# ---------- 3. variables ----------
x = prob.add_variable_dicts("x", ITEMS, lowBound=0)

# ---------- 4. objective ----------
prob += pulp.lpSum(cost[i] * x[i] for i in ITEMS), "cost"

# ---------- 5. constraints ----------
for i in ITEMS:
    # Unique, meaningful names.
    prob += x[i] >= ..., f"min_{i}"

# ---------- 6. solve and check ----------
stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
print(stats.status_str)
# Never read values without a solution.
if not stats.has_solution:
    raise SystemExit("No feasible solution: see Chapter 9")
for i in ITEMS:
    if x[i].value() > 1e-6:
        print(i, x[i].value())
print("objective:", pulp.value(prob.objective))
