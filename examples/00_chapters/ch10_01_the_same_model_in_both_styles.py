"""
Chapter 10, section 10.3: The same model in both styles
Chapter title: Reading Older PuLP Code (2.x and 3.x)
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

NOTE: this listing shows OLD PuLP 2.x/3.x syntax for reference.
It runs only with an older PuLP:  pip install "pulp<4"
"""
# Star imports were common in old tutorials.
from pulp import *

prob = LpProblem("production", LpMaximize)
# Old: variables created by the class, not the problem.
make = LpVariable.dicts("make", ["A", "B"], lowBound=0,
                        cat=LpInteger)
prob += 3*make["A"] + 5*make["B"], "profit"
prob += 2*make["A"] + 4*make["B"] <= 40, "machine_hours"
prob += make["A"] + make["B"] <= 15, "labour"
# Old bundled CBC.
prob.solve(PULP_CBC_CMD(msg=0, timeLimit=30))
# Old: status code on the problem plus a lookup dict.
print(LpStatus[prob.status], value(prob.objective))
if prob.status == LpStatusOptimal:
    # Old: constraints stored in a dict.
    print(prob.constraints["labour"].slack)
