"""
Chapter 8, section 8.2: Absolute values
Chapter title: The Modelling Toolbox: Linearization Tricks
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch08_02_absolute_values.py
"""
import pulp

xs = [1, 2, 3, 4, 5, 6, 7, 8]
# One gross outlier at x = 6.
ys = [2.1, 3.9, 6.2, 7.8, 10.1, 30.0, 14.2, 15.8]
prob = pulp.LpProblem("L1fit", pulp.LpMinimize)
# Intercept and slope are free (no bounds).
a = prob.add_variable("a")
b = prob.add_variable("b")
# One absolute-error variable per point.
d = prob.add_variable_dicts("d", range(len(xs)), 0)
prob += pulp.lpSum(d.values())
for i, (x, y) in enumerate(zip(xs, ys)):
    # d ≥ residual…
    prob += d[i] >= y - (a + b * x)
    # …and d ≥ −residual, so d ≥ |residual|.
    prob += d[i] >= (a + b * x) - y
prob.solve(pulp.COIN_CMD(msg=False))
print(f"L1 fit: y = {a.value():.2f} + {b.value():.2f} x")

# Compare with ordinary least squares, computed by hand.
n = len(xs)
mx, my = sum(xs) / n, sum(ys) / n
bo = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) \
    / sum((x - mx) ** 2 for x in xs)
print(f"OLS fit: y = {my - bo * mx:.2f} + {bo:.2f} x")
