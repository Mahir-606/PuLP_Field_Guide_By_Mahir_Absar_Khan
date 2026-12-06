"""
H02 - Delivering with a Small Fleet: Capacitated Vehicle Routing
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A pharmacy distributor serves eight clinics from one depot with vans that
each carry at most 15 boxes. At most three vans are available. Each clinic
must be visited exactly once by one van. Clinic demands (boxes) and
coordinates are in the code. Minimize total distance.

Concepts: CVRP, load-based subtour elimination, fleet size
PuLP syntax: add_variable_dicts on arcs, big-M load propagation, route
extraction

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H02_delivering_with_a_small_fleet_capacitated_vehicl.py
"""
import math
import pulp

depot = (50, 50)
# clinic: ((x, y), demand in boxes).
clinics = {1: ((15, 70), 4), 2: ((25, 90), 6),
           3: ((55, 85), 5), 4: ((85, 80), 3),
           5: ((90, 40), 7), 6: ((70, 15), 4),
           7: ((35, 20), 6), 8: ((10, 35), 5)}
# Van capacity and fleet size.
Q, K = 15, 3
# All locations, with the depot as node 0.  merges dictionaries.
loc = {0: depot, **{c: v[0] for c, v in clinics.items()}}
q = {c: v[1] for c, v in clinics.items()}
V = list(loc)
d = {(i, j): math.dist(loc[i], loc[j])
     for i in V for j in V if i != j}

prob = pulp.LpProblem("CVRP", pulp.LpMinimize)
x = prob.add_variable_dicts("x", d, cat="Binary")
# Each clinic's load variable gets its own lower bound (its demand).
l = {c: prob.add_variable(f"load_{c}", q[c], Q)
     for c in clinics}
prob += pulp.lpSum(d[a] * x[a] for a in d)

for c in clinics:
    prob += pulp.lpSum(x[c, j] for j in V if j != c) == 1
    prob += pulp.lpSum(x[j, c] for j in V if j != c) == 1
leave = pulp.lpSum(x[0, j] for j in clinics)
back = pulp.lpSum(x[j, 0] for j in clinics)
prob += leave == back, "depot_balance"
prob += leave <= K, "fleet"
for i in clinics:
    for j in clinics:
        if i != j:
            # Big-M = Q: inactive when x[i,j] = 0, enforces load
            # growth when 1.
            prob += l[j] >= l[i] + q[j] - Q * (1 - x[i, j])

stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
print(stats.status_str, f"| {stats.objective:.1f} km")
# Successor of every clinic (arcs out of the depot are handled separately).
succ = {i: j for (i, j) in d
        if i != 0 and x[i, j].value() > .5}
# Each arc out of the depot begins one route.
starts = [j for j in clinics if x[0, j].value() > .5]
for r, s in enumerate(starts, 1):
    route, k = [s], s
    while succ[k] != 0:
        k = succ[k]
        route.append(k)
    load = sum(q[c] for c in route)
    path = " -> ".join(map(str, route))
    print(f"  van {r}: 0 -> {path} -> 0   load {load}/{Q}")
