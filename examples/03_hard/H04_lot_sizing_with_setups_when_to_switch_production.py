"""
H04 - Lot Sizing with Setups: When to Switch Production Lines
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A food-processing line makes three products over six weeks. Each week the
line has 160 hours. Producing a product in a week requires a setup (cleaning
and changeover) that costs money and consumes line hours, whether you make 1
unit or 1,000. Unsold units can be stored at a holding cost per unit per
week. Demand must be met on time; no starting stock.

| Product | Hours/unit | Setup cost () | Setup time (h) | Holding (/unit/week) |
|---|---|---|---|---|
| Juice | 0.10 | 600 | 10 | 0.40 |
| Jam | 0.15 | 450 | 8 | 0.25 |
| Sauce | 0.12 | 500 | 12 | 0.30 |

Weekly demand is in the code. When should each product be set up, and how
much should be made each time?

Concepts: capacitated multi-item lot sizing (CLSP), setup costs and times,
big-M from capacity
PuLP syntax: three families of variables over (item, period), tight big-M
per item and period

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H04_lot_sizing_with_setups_when_to_switch_production.py
"""
import pulp

# product: (hours/unit, setup $, setup hours, holding $).
items = {"Juice": (0.10, 600, 10, 0.40),
         "Jam": (0.15, 450, 8, 0.25),
         "Sauce": (0.12, 500, 12, 0.30)}
dem = {"Juice": [300, 450, 200, 500, 350, 400],
       "Jam": [200, 150, 300, 250, 100, 300],
       "Sauce": [250, 300, 300, 200, 400, 250]}
T = range(6)
CAP = 160

prob = pulp.LpProblem("CLSP", pulp.LpMinimize)
x = prob.add_variable_dicts("make", (items, T), 0)
I = prob.add_variable_dicts("inv", (items, T), 0)
y = prob.add_variable_dicts("setup", (items, T),
                            cat="Binary")

# Setup costs plus holding costs.
prob += pulp.lpSum(items[i][1] * y[i][t]
                   + items[i][3] * I[i][t]
                   for i in items for t in T)
for t in T:
    # Run time plus setup time.
    hours = pulp.lpSum(items[i][0] * x[i][t]
                       + items[i][2] * y[i][t]
                       for i in items)
    prob += hours <= CAP, f"hours_{t}"
for i in items:
    a = items[i][0]
    for t in T:
        prev = I[i][t - 1] if t > 0 else 0
        prob += prev + x[i][t] - dem[i][t] == I[i][t]
        # Tight big-M: remaining demand, or one week's maximum
        # output.
        M = min(sum(dem[i][t:]), (CAP - items[i][2]) / a)
        prob += x[i][t] <= M * y[i][t], f"link_{i}_{t}"

# gapRel=0 asks CBC to prove optimality exactly (its default tolerance is
# small but non-zero).
stats = prob.solve(pulp.COIN_CMD(msg=False, gapRel=0))
print(stats.status_str, f"| cost ${stats.objective:,.0f}")
for i in items:
    row = "".join(f"{x[i][t].value():6.0f}" for t in T)
    print(f"  {i:6s}{row}")
used = [sum(items[i][0] * x[i][t].value() + items[i][2]
            * y[i][t].value() for i in items) for t in T]
print("  hours " + "".join(f"{u:6.0f}" for u in used))
