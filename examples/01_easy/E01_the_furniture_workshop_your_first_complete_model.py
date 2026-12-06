"""
E01 - The Furniture Workshop: Your First Complete Model
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A small workshop makes tables and chairs. Every table needs 4 hours of
carpentry and 2 hours of painting. Every chair needs 3 hours of carpentry
and 1 hour of painting. This week the workshop has at most 240 carpentry
hours and 100 painting hours. A table earns a profit of $70 and a chair
earns $50. Everything that is made can be sold.

How many tables and how many chairs should the workshop make this week to
earn the largest possible profit, and what is that profit?

Concepts: linear program, feasible region, corner-point optimum
PuLP syntax: LpProblem, LpMaximize, add_variable, +=, COIN_CMD, value

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E01_the_furniture_workshop_your_first_complete_model.py
"""
# Load the PuLP library so we can use its names as pulp.something.
import pulp

# Create an empty problem named "Furniture". LpMaximize says we want the
# objective as large as possible.
prob = pulp.LpProblem("Furniture", pulp.LpMaximize)

# Decision variable x_1. The problem creates it; lowBound=0 forbids negative
# tables. No upper bound is needed.
tables = prob.add_variable("tables", lowBound=0)
# Decision variable x_2, the number of chairs.
chairs = prob.add_variable("chairs", lowBound=0)

# The first expression added without a comparison sign becomes the objective.
# The string after the comma is its name.
prob += 70*tables + 50*chairs, "profit"

# An expression with <= is a constraint. Name every constraint: names appear
# in output and make debugging easier.
prob += 4*tables + 3*chairs <= 240, "carpentry"
# Painting hours used must not exceed 100.
prob += 2*tables + 1*chairs <= 100, "painting"

# Send the model to the CBC solver. msg=False hides the solver's log. In PuLP
# 4, solve() returns a statistics object.
stats = prob.solve(pulp.COIN_CMD(msg=False))

# status_str is a readable status: here Optimal.
print("Status :", stats.status_str)
# .value() gives the value the solver chose for a variable.
print("Tables :", tables.value())
print("Chairs :", chairs.value())
# pulp.value() evaluates any expression, here the objective, at the solution.
print("Profit :", pulp.value(prob.objective))
