"""
E06 - Shipping Cement Across Bangladesh: The Transportation Problem
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A cement company has three plants and four regional depots. Each plant has a
monthly supply (tonnes), each depot a demand, and each plant–depot route a
cost per tonne (in taka). Total supply equals total demand (1,000 t). Find
the cheapest shipping plan.

| Cost (Tk/t) | Sylhet | Rajshahi | Barishal | Rangpur | Supply |
|---|---|---|---|---|---|
| Dhaka | 8 | 7 | 6 | 9 | 300 |
| Chattogram | 9 | 12 | 8 | 14 | 400 |
| Khulna | 13 | 6 | 5 | 10 | 300 |
| Demand | 250 | 350 | 200 | 200 | |

Concepts: two-index variables, supply and demand constraints
PuLP syntax: add_variable_dicts with two index lists, nested lpSum

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E06_shipping_cement_across_bangladesh_the_transporta.py
"""
import pulp

plants = ["Dhaka", "Chattogram", "Khulna"]
depots = ["Sylhet", "Rajshahi", "Barishal", "Rangpur"]
supply = {"Dhaka": 300, "Chattogram": 400,
          "Khulna": 300}
demand = {"Sylhet": 250, "Rajshahi": 350,
          "Barishal": 200, "Rangpur": 200}
# The cost table as a list of rows…
rows = [[8, 7, 6, 9], [9, 12, 8, 14], [13, 6, 5, 10]]
# …converted to a dict keyed by (plant, depot). A dict comprehension with
# enumerate does it in one line.
cost = {(p, d): rows[i][j]
        for i, p in enumerate(plants)
        for j, d in enumerate(depots)}

prob = pulp.LpProblem("Transport", pulp.LpMinimize)
# A tuple of index lists creates a nested dict: x["Dhaka"]["Sylhet"]. Names
# look like ship_Dhaka_Sylhet.
x = prob.add_variable_dicts("ship", (plants, depots),
                            lowBound=0)

# A double sum is a generator with two for clauses.
prob += pulp.lpSum(cost[p, d] * x[p][d]
                   for p in plants for d in depots)
# One supply constraint per plant.
for p in plants:
    prob += (pulp.lpSum(x[p][d] for d in depots)
             # == makes an equality constraint.
             == supply[p], f"supply_{p}")
# One demand constraint per depot.
for d in depots:
    prob += (pulp.lpSum(x[p][d] for p in plants)
             == demand[d], f"demand_{d}")

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| cost: Tk", stats.objective)
for p in plants:
    for d in depots:
        # Show only routes that are used.
        if x[p][d].value() > 1e-6:
            q = x[p][d].value()
            print(f"  {p:10s} -> {d:9s} {q:5.0f} t")
