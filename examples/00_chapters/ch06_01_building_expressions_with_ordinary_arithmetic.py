"""
Chapter 6, section 6.1: Building expressions with ordinary arithmetic
Chapter title: Expressions, Objectives and Constraints
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch06_01_building_expressions_with_ordinary_arithmetic.py
"""
import pulp

prob = pulp.LpProblem("expr", pulp.LpMinimize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)

# Numbers times variables, plus a constant.
e = 3*x + 2*y - 5
print(e, "|", type(e).__name__)
# Brackets and division by a number are fine; PuLP simplifies.
print(2 * (x + y) - x / 4)
# constant and items() (variable, coefficient) pairs.
print(e.constant, dict(e.items()))
# Expressions can be accumulated in a loop…
total = 0
for v, c in [(x, 1.5), (y, 2.5)]:
    total += c * v
# …but for many terms prefer lpSum (next section).
print(total)
