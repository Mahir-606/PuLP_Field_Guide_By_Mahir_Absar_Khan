"""
M01 - Six Months in a Garment Factory: Production and Inventory Over Time
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A garment factory in Gazipur plans production of one shirt style for the
next six months. Demand (units) is:

| Month | Jan | Feb | Mar | Apr | May | Jun |
|---|---|---|---|---|---|---|
| Demand | 1,800 | 2,200 | 2,600 | 3,200 | 2,400 | 2,000 |

Regular-time production can make up to 2,400 units a month at $12 each.
Overtime can add up to 600 units a month at $16 each. Shirts made in one
month can be stored and sold later at a holding cost of $1.50 per unit per
month (charged on end-of-month stock). The factory starts January with 200
units in stock and must finish June with at least 300 units. Demand must
always be met on time. Find the cheapest plan.

Concepts: multi-period planning, inventory balance, overtime
PuLP syntax: time-indexed variable dicts, linking constraints across periods

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M01_six_months_in_a_garment_factory_production_and_i.py
"""
import pulp

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
# zip pairs each month with its demand; dict turns the pairs into a lookup
# table.
demand = dict(zip(months, [1800, 2200, 2600,
                           3200, 2400, 2000]))
REG_CAP, OT_CAP = 2400, 600
REG_C, OT_C, HOLD_C = 12, 16, 1.5
START, END_MIN = 200, 300

prob = pulp.LpProblem("Garments", pulp.LpMinimize)
# Positional arguments: name, indices, lowBound, upBound. Capacities become
# variable bounds, which solvers handle more efficiently than constraints.
R = prob.add_variable_dicts("reg", months, 0, REG_CAP)
O = prob.add_variable_dicts("ot", months, 0, OT_CAP)
# End-of-month inventory; never negative, so demand is always met.
I = prob.add_variable_dicts("inv", months, 0)

prob += pulp.lpSum(REG_C*R[t] + OT_C*O[t] + HOLD_C*I[t]
                   for t in months)
# enumerate gives the position k, so we can find the previous month.
for k, t in enumerate(months):
    # January starts from the fixed opening stock (a number); later
    # months start from last month's inventory variable.
    before = START if k == 0 else I[months[k-1]]
    prob += (before + R[t] + O[t] - demand[t] == I[t],
             f"balance_{t}")
prob += I["Jun"] >= END_MIN, "closing_stock"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, f"| cost ${stats.objective:,.0f}")
print("month  regular  overtime  stock")
for t in months:
    print(f"{t:5s} {R[t].value():8.0f} {O[t].value():9.0f}"
          f" {I[t].value():6.0f}")
