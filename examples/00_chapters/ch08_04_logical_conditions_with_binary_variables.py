"""
Chapter 8, section 8.4: Logical conditions with binary variables
Chapter title: The Modelling Toolbox: Linearization Tricks
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch08_04_logical_conditions_with_binary_variables.py
"""
import pulp

for A in (0, 1):
    for B in (0, 1):
        prob = pulp.LpProblem("logic", pulp.LpMinimize)
        a = prob.add_variable("a", cat="Binary")
        b = prob.add_variable("b", cat="Binary")
        z_and = prob.add_variable("z_and", cat="Binary")
        z_or = prob.add_variable("z_or", cat="Binary")
        # Fix the inputs.
        prob += a == A; prob += b == B
        # AND
        prob += z_and <= a; prob += z_and <= b
        prob += z_and >= a + b - 1
        # OR
        prob += z_or >= a; prob += z_or >= b
        prob += z_or <= a + b
        prob.solve(pulp.COIN_CMD(msg=False))
        print(f"a={A} b={B}  AND={z_and.value():.0f}"
              f"  OR={z_or.value():.0f}")
