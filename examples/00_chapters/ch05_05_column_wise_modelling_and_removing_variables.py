"""
Chapter 5, section 5.6: Column-wise modelling and removing variables
Chapter title: Decision Variables
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch05_05_column_wise_modelling_and_removing_variables.py
"""
import pulp

prob = pulp.LpProblem("columns", pulp.LpMinimize)
a = prob.add_variable("a", 0)
prob += 2*a
# Keep handles to the constraints…
need1 = prob.addConstraint(a >= 4, "need1")
# (0*a makes an expression with no real terms yet.)
need2 = prob.addConstraint(0*a >= 3, "need2")
# …then add a new variable that appears in both.
b = prob.add_column("b", lowBound=0, obj=1.5,
                    coefficients={need1: 1, need2: 1})
print(prob.get_constraint_by_name("need2"))
prob.solve(pulp.COIN_CMD(msg=False))
print(a.value(), b.value(), pulp.value(prob.objective))
