"""
Chapter 4, section 4.3: Inspecting a problem
Chapter title: Problems: LpProblem
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch04_03_inspecting_a_problem.py
"""
import pulp

prob = pulp.LpProblem("inspect", pulp.LpMinimize)
x = prob.add_variable_dicts("x", ["a", "b", "c"], 0)
prob += x["a"] + 2*x["b"] + 3*x["c"]
prob += x["a"] + x["b"] >= 2, "ab"
prob += x["b"] + x["c"] >= 3, "bc"

# Variable names, sorted.
print([v.name for v in prob.variables()])
# Constraint names, in the order they were added.
print([c.name for c in prob.constraints()])
# A constraint prints as readable algebra.
print(prob.get_constraint_by_name("bc"))
# Sizes, and whether any variable is integer (0 = no).
print(prob.numVariables(), prob.numConstraints(),
      prob.isMIP())
# For many lookups, build a dict once.
by_name = {c.name: c for c in prob.constraints()}
# −1 means =, 0 means ==.
print(by_name["ab"].sense)
