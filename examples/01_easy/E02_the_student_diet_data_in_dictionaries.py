"""
E02 - The Student Diet: Data in Dictionaries
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A student wants the cheapest daily menu built from six foods that still
meets three nutrition targets: at least 2,000 kcal, 55 g of protein and 800
mg of calcium. For variety, no food may be eaten more than 4 servings a day.
Servings can be fractional (half a banana is fine). The data per serving
are:

| Food | Cost ($) | Energy (kcal) | Protein (g) | Calcium (mg) |
|---|---|---|---|---|
| oats | 0.30 | 150 | 5 | 20 |
| milk | 0.40 | 120 | 8 | 300 |
| eggs | 0.25 | 75 | 6 | 25 |
| banana | 0.20 | 105 | 1 | 6 |
| lentils | 0.35 | 230 | 18 | 38 |
| rice | 0.15 | 205 | 4 | 16 |

What should the student eat, and what does the menu cost?

Concepts: indexed variables, sums over sets, minimization
PuLP syntax: add_variable_dicts, lpSum, LpMinimize, upBound

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E02_the_student_diet_data_in_dictionaries.py
"""
# Load PuLP.
import pulp

# Data live in ordinary Python dictionaries keyed by food name.
cost = {"oats": .30, "milk": .40, "eggs": .25,
        "banana": .20, "lentils": .35, "rice": .15}
# Nutrient table: nutr[n][f] is the amount of nutrient n in food f.
nutr = {
 "kcal":    {"oats": 150, "milk": 120, "eggs": 75,
             "banana": 105, "lentils": 230,
             "rice": 205},
 "protein": {"oats": 5, "milk": 8, "eggs": 6,
             "banana": 1, "lentils": 18, "rice": 4},
 "calcium": {"oats": 20, "milk": 300, "eggs": 25,
             "banana": 6, "lentils": 38, "rice": 16},
}
# Right-hand sides r_n.
need = {"kcal": 2000, "protein": 55, "calcium": 800}
# The set F: list(dict) gives the keys.
foods = list(cost)

# We want the smallest cost, so LpMinimize.
prob = pulp.LpProblem("Diet", pulp.LpMinimize)
# One variable per food, returned as a dict: x["milk"] is the milk variable.
# Names become serv_milk, etc.
x = prob.add_variable_dicts("serv", foods,
                            # Bounds are set at
                            # creation: 0 <= x_f
                            # <= 4.
                            lowBound=0, upBound=4)

# Objective sum_f c_f x_f. lpSum adds up a generator of terms efficiently.
prob += pulp.lpSum(cost[f] * x[f] for f in foods)

# "for all n in N" becomes a Python for loop.
for n in need:
    # Total amount of nutrient n in the menu…
    prob += (pulp.lpSum(nutr[n][f] * x[f]
                        for f in foods) >= need[n],
             # …must reach the requirement. The f-string gives
             # each constraint a unique name.
             f"min_{n}")

# Solve with CBC, quietly.
stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str)
# Print only foods that are actually used.
for f in foods:
    # Compare with a small tolerance, never with == 0: solvers work in
    # floating point.
    if x[f].value() > 1e-6:
        print(f"{f:8s} {x[f].value():5.2f} servings")
# Evaluate the objective at the solution.
print(f"Cost: ${pulp.value(prob.objective):.2f}")
