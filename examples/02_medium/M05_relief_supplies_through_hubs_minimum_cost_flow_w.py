"""
M05 - Relief Supplies Through Hubs: Minimum-Cost Flow with Capacities
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
After a cyclone, an NGO must move food kits from two warehouses (Dhaka: 500
kits, Chattogram: 400 kits) through two staging hubs (Barishal, Khulna) to
three affected areas (Bhola: 350 kits, Patuakhali: 300, Satkhira: 200). Each
road link has a cost per kit and a maximum number of kits it can carry
today. Warehouses may ship less than they hold. Find the cheapest delivery
plan, or report if it is impossible.

| Link | Cost/kit | Capacity |
|---|---|---|
| Dhaka → Barishal | 4 | 400 |
| Dhaka → Khulna | 5 | 300 |
| Chattogram → Barishal | 6 | 300 |
| Chattogram → Khulna | 8 | 200 |
| Barishal → Bhola | 2 | 400 |
| Barishal → Patuakhali | 3 | 250 |
| Khulna → Patuakhali | 4 | 150 |
| Khulna → Satkhira | 2 | 250 |
| Barishal → Satkhira | 7 | 100 |

Concepts: transshipment, arc capacities, supply/demand balance,
infeasibility check
PuLP syntax: variables with per-key upper bounds, stats.has_solution

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M05_relief_supplies_through_hubs_minimum_cost_flow_w.py
"""
import pulp

# (from, to): (cost per kit, capacity).
links = {
    ("Dhaka", "Barishal"): (4, 400),
    ("Dhaka", "Khulna"): (5, 300),
    # "Ctg" is the common abbreviation for Chattogram.
    ("Ctg", "Barishal"): (6, 300),
    ("Ctg", "Khulna"): (8, 200),
    ("Barishal", "Bhola"): (2, 400),
    ("Barishal", "Patuakhali"): (3, 250),
    ("Khulna", "Patuakhali"): (4, 150),
    ("Khulna", "Satkhira"): (2, 250),
    ("Barishal", "Satkhira"): (7, 100),
}
supply = {"Dhaka": 500, "Ctg": 400}
hubs = ["Barishal", "Khulna"]
demand = {"Bhola": 350, "Patuakhali": 300, "Satkhira": 200}

prob = pulp.LpProblem("Relief", pulp.LpMinimize)
# A dict comprehension calling add_variable lets each variable have its own
# upper bound (the link capacity) and a clean name.
x = {a: prob.add_variable(f"x_{a[0]}_{a[1]}", 0, cap)
     for a, (cost, cap) in links.items()}
prob += pulp.lpSum(links[a][0] * x[a] for a in links)

# Helper: total flow out of node n.
def out_(n):
    return pulp.lpSum(x[a] for a in links if a[0] == n)
# Helper: total flow into node n.
def in_(n):
    return pulp.lpSum(x[a] for a in links if a[1] == n)

for n, s in supply.items():
    prob += out_(n) <= s, f"supply_{n}"
for h in hubs:
    prob += out_(h) - in_(h) == 0, f"hub_{h}"
for n, d in demand.items():
    prob += in_(n) == d, f"demand_{n}"

stats = prob.solve(pulp.COIN_CMD(msg=False))
# PuLP 4: has_solution is False when the solver found no feasible plan
# (infeasible, unbounded, or stopped early).
if not stats.has_solution:
    print("No feasible plan:", stats.status_str)
else:
    print(stats.status_str, "| cost:", stats.objective)
    for a, v in x.items():
        if v.value() > 1e-6:
            cap = links[a][1]
            # Flag links used at capacity: these are the
            # bottlenecks.
            full = v.value() >= cap - 1e-6
            tag = " (full)" if full else ""
            print(f"  {a[0]:9s}-> {a[1]:11s}"
                  f"{v.value():5.0f}{tag}")
