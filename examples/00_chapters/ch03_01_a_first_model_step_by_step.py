"""
Chapter 3, section 3.2: A first model, step by step
Chapter title: The Anatomy of a PuLP Model
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch03_01_a_first_model_step_by_step.py
"""
# Step 1: import and data
# Step 1. Import PuLP.
import pulp

# Data: profit per batch…
profit = {"bread": 30, "cake": 40}
# …flour use (kg per batch)…
flour = {"bread": 2, "cake": 1}
# …and oven use (hours per batch).
oven = {"bread": 1, "cake": 2}
# Available resources.
FLOUR_KG, OVEN_H = 10, 12

# Step 2: create the problem
# Step 2. A named, empty maximization problem.
prob = pulp.LpProblem("Bakery", pulp.LpMaximize)

# Step 3: create the variables
# Step 3. One integer, non-negative variable per product, keyed by product
# name.
batches = prob.add_variable_dicts(
    "batches", profit, lowBound=0, cat="Integer")

# Step 4: objective
# Step 4. Total profit. The first expression added becomes the objective.
prob += pulp.lpSum(profit[p] * batches[p] for p in profit)

# Step 5: constraints
# Step 5. Flour used ≤ flour available…
prob += (pulp.lpSum(flour[p] * batches[p] for p in profit)
         <= FLOUR_KG, "flour")
# …and oven hours used ≤ hours available.
prob += (pulp.lpSum(oven[p] * batches[p] for p in profit)
         <= OVEN_H, "oven")

# Step 6: solve and read results
# Step 6. Solve with CBC without printing its log.
stats = prob.solve(pulp.COIN_CMD(msg=False))
print("Status:", stats.status_str)
for p in profit:
    print(f"  {p}: {batches[p].value():.0f} batches")
print("Profit: $", pulp.value(prob.objective))
