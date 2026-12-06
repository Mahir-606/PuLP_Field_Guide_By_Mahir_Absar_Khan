"""
Chapter 5, section 5.3: Families of variables: add_variable_dicts
Chapter title: Decision Variables
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch05_02_families_of_variables_add_variable_dicts.py
"""
import pulp

prob = pulp.LpProblem("families", pulp.LpMinimize)
foods = ["rice", "lentils", "milk"]
# One index list → flat dict x["rice"].
x = prob.add_variable_dicts("x", foods, lowBound=0)
print(x)
plants, cities = ["P1", "P2"], ["A", "B", "C"]
# A tuple of two lists → nested dict ship["P1"]["B"].
ship = prob.add_variable_dicts("ship", (plants, cities), 0)
print(ship["P1"])
days = prob.add_variable_dicts("on", range(3),
                               # range works
                               # as an index
                               # list.
                               cat="Binary")
print(days)
arcs = [("A", "B"), ("B", "C")]
# A list of tuples gives tuple keys (with uglier names).
y = prob.add_variable_dicts("y", arcs, 0)
print(y)
