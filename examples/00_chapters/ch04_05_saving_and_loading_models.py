"""
Chapter 4, section 4.5: Saving and loading models
Chapter title: Problems: LpProblem
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch04_05_saving_and_loading_models.py
"""
import pulp

prob = pulp.LpProblem("save_me", pulp.LpMinimize)
x = prob.add_variable("x", 0)
y = prob.add_variable("y", 0)
prob += x + 2*y
prob += x + y >= 3, "need"
# Save the whole model.
prob.toJson("save_me.json")

# Load it back: a dict of variables and the problem.
var, loaded = pulp.LpProblem.fromJson("save_me.json")
loaded.solve(pulp.COIN_CMD(msg=False))
print(loaded.name, {n: v.value() for n, v in var.items()})
