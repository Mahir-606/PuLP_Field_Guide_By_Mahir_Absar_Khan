"""
Chapter 8, section 8.6: Fixed costs, minimum batches and semi-continuous variables
Chapter title: The Modelling Toolbox: Linearization Tricks
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch08_05_fixed_costs_minimum_batches_and_semi_continuous_.py
"""
import pulp

prob = pulp.LpProblem("batches", pulp.LpMinimize)
# line: (fixed setup cost, unit cost, minimum batch, capacity).
lines = {"L1": (500, 4.0, 200, 900),
         "L2": (300, 5.0, 150, 600),
         "L3": (100, 7.0, 50, 400)}
x = prob.add_variable_dicts("make", lines, 0)
y = prob.add_variable_dicts("run", lines, cat="Binary")
prob += pulp.lpSum(F * y[l] + c * x[l]
                   for l, (F, c, L, U) in lines.items())
for l, (F, c, L, U) in lines.items():
    # Produce only if the line runs (and at most its capacity)…
    prob += x[l] <= U * y[l]
    # …and if it runs, at least its minimum batch.
    prob += x[l] >= L * y[l]
prob += pulp.lpSum(x.values()) == 1000, "demand"
prob.solve(pulp.COIN_CMD(msg=False))
for l in lines:
    print(l, "runs" if y[l].value() > .5 else "idle",
          x[l].value())
print("cost:", pulp.value(prob.objective))
