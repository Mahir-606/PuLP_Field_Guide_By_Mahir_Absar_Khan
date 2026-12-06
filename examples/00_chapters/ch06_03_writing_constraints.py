"""
Chapter 6, section 6.4: Writing constraints
Chapter title: Expressions, Objectives and Constraints
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch06_03_writing_constraints.py
"""
import pulp

prob = pulp.LpProblem("cons", pulp.LpMaximize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += x + y
# Less-than-or-equal.
prob += 2*x + y <= 10, "capacity"
# Variables on both sides: becomes x - 0.5y >= 0.
prob += x >= 0.5 * y, "ratio"
# Equality.
prob += y == 4, "fixed_y"
# A number on the left is fine too.
prob += 10 >= x
for c in prob.constraints():
    # Note the automatic name _C1 for the unnamed constraint.
    print(f"{c.name:9s} {c}")
