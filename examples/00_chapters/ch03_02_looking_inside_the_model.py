"""
Chapter 3, section 3.3: Looking inside the model
Chapter title: The Anatomy of a PuLP Model
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch03_02_looking_inside_the_model.py
"""
import pulp

prob = pulp.LpProblem("Bakery", pulp.LpMaximize)
b = prob.add_variable("bread", 0, cat="Integer")
c = prob.add_variable("cake", 0, cat="Integer")
prob += 30*b + 40*c, "profit"
prob += 2*b + c <= 10, "flour"
prob += b + 2*c <= 12, "oven"

# print(prob) shows the objective, every constraint and every variable in
# readable form.
print(prob)
# Writes the same model as a standard LP file you can open in any text editor
# or give to another solver.
prob.writeLP("bakery.lp")
# Show the file's contents.
print(open("bakery.lp").read())
