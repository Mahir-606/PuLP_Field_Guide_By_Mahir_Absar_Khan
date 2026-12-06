"""
Chapter 7, section 7.5: Reading results
Chapter title: Solving and Reading Results
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch07_03_reading_results.py
"""
import pandas as pd
import pulp

cost = {("P1", "A"): 4, ("P1", "B"): 6, ("P2", "A"): 5,
        ("P2", "B"): 3}
prob = pulp.LpProblem("toDF", pulp.LpMinimize)
x = prob.add_variable_dicts("x", cost, 0)
prob += pulp.lpSum(cost[k] * x[k] for k in cost)
prob += x["P1", "A"] + x["P2", "A"] >= 30
prob += x["P1", "B"] + x["P2", "B"] >= 20
prob += x["P1", "A"] + x["P1", "B"] <= 35
prob.solve(pulp.COIN_CMD(msg=False))

# One row per variable: index values, solution value and cost.
rows = [{"plant": p, "city": c, "qty": v.value(),
         "unit_cost": cost[p, c]}
        for (p, c), v in x.items()]
df = pd.DataFrame(rows)
df["cost"] = df["qty"] * df["unit_cost"]
# Keep only routes that are used.
print(df[df["qty"] > 0])
table = df.pivot(index="plant", columns="city",
                 values="qty")
# A plant × city table for a report.
print(table)
