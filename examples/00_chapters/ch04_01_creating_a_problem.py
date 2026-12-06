"""
Chapter 4, section 4.1: Creating a problem
Chapter title: Problems: LpProblem
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch04_01_creating_a_problem.py
"""
import pulp

# A minimization problem.
cost_model = pulp.LpProblem("CostModel", pulp.LpMinimize)
# A maximization problem.
profit_model = pulp.LpProblem("Profit", pulp.LpMaximize)
# .name and .sense can be read back (1 = minimize).
print(cost_model.name, cost_model.sense)
# −1 = maximize.
print(profit_model.name, profit_model.sense)
# sense can also be changed after creation.
profit_model.sense = pulp.LpMinimize
print(profit_model.sense)
