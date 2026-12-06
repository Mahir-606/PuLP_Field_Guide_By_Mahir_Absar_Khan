"""
Chapter 6, section 6.6: Objectives
Chapter title: Expressions, Objectives and Constraints
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch06_05_objectives.py
"""
import pulp

# No objective will be set.
prob = pulp.LpProblem("feasibility", pulp.LpMinimize)
x = prob.add_variable_dicts("x", range(3), 0, 10,
                            cat="Integer")
prob += x[0] + x[1] + x[2] == 17
prob += x[0] - x[1] >= 3
prob += x[2] >= 2 * x[1]
stats = prob.solve(pulp.COIN_CMD(msg=False))
# Some feasible point; with no objective, any one will do. (CBC labels this
# run GapLimit, see Section 7.4, so we print has_solution instead.)
print(stats.has_solution, [x[i].value() for i in range(3)])
