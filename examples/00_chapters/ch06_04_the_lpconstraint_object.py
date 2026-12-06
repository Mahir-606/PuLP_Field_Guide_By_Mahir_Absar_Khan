"""
Chapter 6, section 6.5: The LpConstraint object
Chapter title: Expressions, Objectives and Constraints
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch06_04_the_lpconstraint_object.py
"""
import pulp

prob = pulp.LpProblem("edit", pulp.LpMaximize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += 3*x + 2*y
# Keep the handle returned by addConstraint.
c = prob.addConstraint(x + y <= 4, "cap")
print(c, "| sense", c.sense, "| constant", c.constant)
# Right-hand side becomes 6.
c.changeRHS(6)
# Coefficient of x becomes 2.
c[x] = 2
print(c)
prob.solve(pulp.COIN_CMD(msg=False))
# CBC reports the shadow price of a maximization problem with a minus sign
# (Example E10).
print("value", c.value(), "| slack", c.slack, "| pi", c.pi)
