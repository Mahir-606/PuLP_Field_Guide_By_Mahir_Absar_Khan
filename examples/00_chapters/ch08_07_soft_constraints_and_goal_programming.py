"""
Chapter 8, section 8.11: Soft constraints and goal programming
Chapter title: The Modelling Toolbox: Linearization Tricks
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch08_07_soft_constraints_and_goal_programming.py
"""
import pulp

prob = pulp.LpProblem("goals", pulp.LpMinimize)
x = prob.add_variable("product_A", 0)
y = prob.add_variable("product_B", 0)
# Shortfall below the profit and jobs targets.
under = prob.add_variable_dicts("under",
                                ["profit", "jobs"], 0)
over = prob.add_variable_dicts("over", ["hours"], 0)
prob += (3*under["profit"] + 1*under["jobs"]
         # Weighted deviations: missing the profit goal hurts most.
         + 2*over["hours"])
# Profit target 2,400 (shortfall allowed, penalized).
prob += 40*x + 30*y + under["profit"] >= 2400, "profit"
# Employment target 120 jobs.
prob += 2*x + 4*y + under["jobs"] >= 120, "jobs"
# Machine hours target 280 (overtime allowed, penalized).
prob += 5*x + 4*y - over["hours"] <= 280, "hours"
prob += x <= 50; prob += y <= 50
prob.solve(pulp.COIN_CMD(msg=False))
print("A =", x.value(), " B =", y.value())
print({k: v.value() for k, v in {**under, **over}.items()})
