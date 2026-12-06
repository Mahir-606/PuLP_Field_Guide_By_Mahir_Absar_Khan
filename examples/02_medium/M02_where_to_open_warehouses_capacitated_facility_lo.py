"""
M02 - Where to Open Warehouses: Capacitated Facility Location
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
An e-commerce company may open warehouses at up to five candidate sites to
serve eight customer zones. Opening a site has a fixed monthly cost and
gives a capacity. Shipping costs $0.04 per unit per km. Each zone's demand
must be met, possibly from several warehouses. Which sites should open, and
how should zones be served, to minimize fixed plus transport cost?

Locations are given as (x, y) coordinates in km; distance is straight-line
(Euclidean).

Concepts: fixed costs with binary variables, linking (big-M) constraints
PuLP syntax: binary and continuous variables together, lpSum over pairs,
cost breakdown with pulp.value

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M02_where_to_open_warehouses_capacitated_facility_lo.py
"""
import math
import pulp

# site: (x, y, fixed cost $/month, capacity units/month).
sites = {
    "W1": (10, 40, 9000, 900), "W2": (45, 70, 7000, 700),
    "W3": (60, 20, 8000, 1100), "W4": (85, 55, 6500, 600),
    "W5": (30, 10, 7500, 800),
}
# zone: (x, y, demand units/month).
zones = {
    "C1": (5, 30, 180), "C2": (20, 60, 220),
    "C3": (40, 45, 160), "C4": (55, 85, 140),
    "C5": (70, 35, 260), "C6": (90, 75, 120),
    "C7": (65, 5, 200), "C8": (25, 20, 170),
}
# math.dist gives Euclidean distance; [:2] takes the coordinates from each
# tuple.
dist = {(w, c): math.dist(sites[w][:2], zones[c][:2])
        for w in sites for c in zones}
# $ per unit per km.
RATE = 0.04

prob = pulp.LpProblem("CFLP", pulp.LpMinimize)
y = prob.add_variable_dicts("open", sites, cat="Binary")
# Flat dict keyed by (w, c).
x = prob.add_variable_dict("ship", (sites, zones), 0)

# Keep cost components as named expressions so we can report them separately
# afterwards.
fixed = pulp.lpSum(sites[w][2] * y[w] for w in sites)
trans = pulp.lpSum(RATE * dist[k] * x[k] for k in x)
prob += fixed + trans

for c in zones:
    prob += (pulp.lpSum(x[w, c] for w in sites)
             == zones[c][2], f"demand_{c}")
for w in sites:
    prob += (pulp.lpSum(x[w, c] for c in zones)
             # Linking: capacity × open-flag.
             <= sites[w][3] * y[w], f"cap_{w}")
    for c in zones:
        # Strong linking; names are optional, PuLP will generate _C1,
        # _C2, …
        prob += x[w, c] <= zones[c][2] * y[w]

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str)
print("open:", [w for w in sites if y[w].value() > 0.5])
# Evaluate the two stored cost expressions at the solution.
fx, tr = pulp.value(fixed), pulp.value(trans)
print(f"fixed ${fx:,.0f} + transport ${tr:,.0f}"
      f" = ${stats.objective:,.0f}")
for (w, c), v in x.items():
    if v.value() > 1e-6:
        print(f"  {w} -> {c}: {v.value():.0f}")
