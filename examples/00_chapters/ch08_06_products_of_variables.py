"""
Chapter 8, section 8.8: Products of variables
Chapter title: The Modelling Toolbox: Linearization Tricks
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch08_06_products_of_variables.py
"""
import pulp

U = 50
prob = pulp.LpProblem("mccormick", pulp.LpMaximize)
x = prob.add_variable("x", 0, U)
y = prob.add_variable("y", cat="Binary")
# Will equal y·x.
w = prob.add_variable("w", 0)
# Earn x if we open (y = 1), but opening costs 12.
prob += w - 12 * y
prob += w <= U * y
prob += w <= x
prob += w >= x - U * (1 - y)
# Only 20 can be sold.
prob += x <= 20, "market"
prob.solve(pulp.COIN_CMD(msg=False))
print("y =", y.value(), " x =", x.value(),
      " w =", w.value())
print("profit =", pulp.value(prob.objective))
