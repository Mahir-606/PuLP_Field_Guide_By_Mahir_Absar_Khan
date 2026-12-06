"""
R06 - Planning Biscuit Production in Nepal: Reproducing a Factory ILP
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
S. Chaudhary and S. R. Giri (2024). "Enhancing production efficiency through
integer linear programming-based production planning." *Journal of
Engineering Issues and Solutions*, 3(1), 63–75.
doi:10.3126/joeis.v3i1.63469.

Problem
-------
Shree Pashupati Biscuit Industries, a biscuit manufacturer in Nepal,
produces five biscuits in whole batches of 350 kg of dough. Baking and
handling losses mean that each batch yields a different final weight per
product. How many batches of each product should be made each month to meet
demand at minimum cost, within machine and labour time?

Concepts: batch-integer production planning, yields, demand in kg, LP
relaxation vs ILP
PuLP syntax: exact published coefficients, comparing relaxed and integer
solutions

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R06_planning_biscuit_production_in_nepal_reproducing.py
"""
import pulp

products = ["MilkPuff", "CheeseCracker", "Marie",
            "Twist", "Soaltee"]
# Rs per batch (paper's objective coefficients).
cost = [41557.69, 40458.99, 35380.22, 40936.47, 37024.96]
# Final baked weight per 350 kg batch.
yield_kg = [296.84, 299.70, 276.41, 310.12, 330.58]
# Monthly demand in kg.
demand = [1368, 17280, 5400, 6480, 30240]
# Machine minutes per batch.
minutes = [40, 50, 45, 39.29, 37.14]
# 16 h/day × 26 days × 60 min.
MACHINE = 24960
R = range(len(products))

def plan(cat):
    m = pulp.LpProblem("Biscuits", pulp.LpMinimize)
    x = m.add_variable_dicts("batches", R, 0, cat=cat)
    m += pulp.lpSum(cost[r] * x[r] for r in R)
    for r in R:
        # Output in kg must cover demand.
        m += yield_kg[r] * x[r] >= demand[r], f"demand_{r}"
    m += (pulp.lpSum(minutes[r] * x[r] for r in R)
          <= MACHINE, "machine")
    m.solve(pulp.COIN_CMD(msg=False))
    xs = [x[r].value() for r in R]
    return xs, pulp.value(m.objective)

xi, zi = plan("Integer")
xl, zl = plan("Continuous")
for r in R:
    print(f"{products[r]:14s} ILP {xi[r]:4.0f}"
          f"   LP {xl[r]:7.2f}")
print(f"ILP cost  Rs {zi:,.2f}")
print(f"LP cost   Rs {zl:,.2f}")
print(f"integer premium Rs {zi - zl:,.0f}")
used = sum(minutes[r] * xi[r] for r in R)
print(f"machine time {used:,.0f} of {MACHINE:,} minutes")
