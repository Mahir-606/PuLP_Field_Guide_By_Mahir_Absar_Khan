"""
E05 - Packing a Hiking Bag: Binary Choices
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A hiker can carry at most 8 kg. Nine items are available, each with a weight
and a usefulness score (higher is better). Each item is either taken or left
behind. Which items maximize total usefulness without exceeding the weight
limit?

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

Concepts: 0–1 knapsack, yes/no decisions
PuLP syntax: cat=pulp.LpBinary, add_variable_dicts, reading binaries

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E05_packing_a_hiking_bag_binary_choices.py
"""
import pulp

# item: (weight in kg, usefulness).
items = {
    "tent": (3.5, 10), "sleeping_bag": (2.0, 9),
    "stove": (1.2, 6), "water_filter": (0.5, 7),
    "camera": (0.8, 4), "book": (0.6, 2),
    "first_aid": (0.4, 8), "rain_jacket": (1.5, 7),
    "food_pack": (2.5, 9),
}
prob = pulp.LpProblem("Knapsack", pulp.LpMaximize)
# One variable per item…
take = prob.add_variable_dicts("take", items,
                               # …each
                               # restricted to
                               # 0 or 1.
                               # pulp.LpBinary
                               # is the
                               # constant
                               # "Binary"; no
                               # bounds
                               # needed.
                               cat=pulp.LpBinary)

# Unpack the tuple: w is the weight, v the value.
prob += pulp.lpSum(v * take[i]
                   for i, (w, v) in items.items())
# Store the total-weight expression in a Python variable…
weight = pulp.lpSum(w * take[i]
                    for i, (w, v) in items.items())
# …then constrain it. Splitting long constraints this way keeps lines short.
prob += weight <= 8, "weight"

stats = prob.solve(pulp.COIN_CMD(msg=False))
# Collect items whose variable is (numerically) 1.
chosen = [i for i in items
          # Use > 0.5, not == 1: a solver may return 0.9999999.
          if take[i].value() > 0.5]
print(stats.status_str, "| score:", stats.objective)
print("Take:", ", ".join(chosen))
# Plain Python on the results: total weight of the chosen items.
used = sum(items[i][0] for i in chosen)
print("Weight used:", used, "kg")
