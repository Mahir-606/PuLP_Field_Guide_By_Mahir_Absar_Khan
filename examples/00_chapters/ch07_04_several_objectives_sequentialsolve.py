"""
Chapter 7, section 7.6: Several objectives: sequentialSolve
Chapter title: Solving and Reading Results
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch07_04_several_objectives_sequentialsolve.py
"""
import pulp

prob = pulp.LpProblem("lexi", pulp.LpMinimize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += x + y >= 4, "demand"
prob += x <= 3, "x_cap"
# Priority 1: total quantity (cost); many optimal solutions tie.
cost = x + y
# Priority 2: among the cheapest, prefer as much x as possible (negated
# because we minimize).
pref = -x
cbc = pulp.COIN_CMD(msg=False)
results = prob.sequentialSolve([cost, pref], solver=cbc)
print([r.status_str for r in results],
      x.value(), y.value())
# sequentialSolve adds constraints that hold earlier objectives at their
# optima; they stay in the problem.
print("constraints now:", prob.numConstraints())
