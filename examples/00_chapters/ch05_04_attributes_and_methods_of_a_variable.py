"""
Chapter 5, section 5.5: Attributes and methods of a variable
Chapter title: Decision Variables
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch05_04_attributes_and_methods_of_a_variable.py
"""
import pulp

prob = pulp.LpProblem("attrs", pulp.LpMaximize)
x = prob.add_variable("x", 0, 5, cat="Integer")
y = prob.add_variable("y", 0)
prob += 3*x + 2*y
prob += x + y <= 7.5, "limit"
# None: no solution yet.
print("before solve:", x.value())
prob.solve(pulp.COIN_CMD(msg=False))
print("after solve :", x.value(), x.varValue, y.value())
print("checks      :", x.isInteger(), x.isBinary(),
      y.isFree())

# Fix x at its solved value (5)…
x.fixValue()
# …tighten y's bound directly…
y.upBound = 1
# …and re-solve the restricted model.
prob.solve(pulp.COIN_CMD(msg=False))
print("x fixed     :", x.value(), y.value(), x.isFixed())
# Restore x's original bounds explicitly.
x.bounds(0, 5)
print("restored    :", x.lowBound, x.upBound)
