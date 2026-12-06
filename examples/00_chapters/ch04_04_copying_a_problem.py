"""
Chapter 4, section 4.4: Copying a problem
Chapter title: Problems: LpProblem
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch04_04_copying_a_problem.py
"""
import pulp

base = pulp.LpProblem("base", pulp.LpMaximize)
x = base.add_variable("x", 0, 10)
base += x
# An independent copy with its own variables.
variant = base.copy()
# Fetch the copy's own x by name.
xv = variant.variablesDict()["x"]
variant += xv <= 4, "extra_limit"
base.solve(pulp.COIN_CMD(msg=False))
variant.solve(pulp.COIN_CMD(msg=False))
print("base:", x.value(), "| variant:", xv.value())
