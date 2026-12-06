"""
Chapter 4, section 4.2: Adding things with +=
Chapter title: Problems: LpProblem
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch04_02_adding_things_with.py
"""
import pulp

prob = pulp.LpProblem("demo", pulp.LpMaximize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
# Set the objective explicitly.
prob.setObjective(2*x + 3*y)
# Keep the returned constraint object…
cap = prob.addConstraint(x + y <= 4, "cap")
# …or add with += when you don't need a handle.
prob += x <= 3, "x_limit"
prob.solve(pulp.COIN_CMD(msg=False))
print("before:", pulp.value(prob.objective))
# …then edit it later through the handle (Section 6.5).
cap.changeRHS(6)
prob.solve(pulp.COIN_CMD(msg=False))
print("after :", pulp.value(prob.objective))
