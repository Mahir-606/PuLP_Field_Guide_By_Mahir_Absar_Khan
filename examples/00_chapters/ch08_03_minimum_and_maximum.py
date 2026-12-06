"""
Chapter 8, section 8.3: Minimum and maximum
Chapter title: The Modelling Toolbox: Linearization Tricks
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch08_03_minimum_and_maximum.py
"""
import pulp

xs = [0, 1, 2, 3, 4]
ys = [1.0, 2.6, 4.9, 7.2, 9.1]
prob = pulp.LpProblem("Chebyshev", pulp.LpMinimize)
a, b = prob.add_variable("a"), prob.add_variable("b")
# The largest absolute error.
z = prob.add_variable("max_err", 0)
prob += z
for x, y in zip(xs, ys):
    # Every error, in both directions, is at most z.
    prob += y - (a + b * x) <= z
    prob += (a + b * x) - y <= z
prob.solve(pulp.COIN_CMD(msg=False))
print(f"y = {a.value():.3f} + {b.value():.3f} x,"
      f" max error {z.value():.3f}")
