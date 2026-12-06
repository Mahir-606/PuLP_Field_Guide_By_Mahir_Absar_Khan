"""
Chapter 10, section 10.3: The same model in both styles
Chapter title: Reading Older PuLP Code (2.x and 3.x)
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch10_02_the_same_model_in_both_styles.py
"""
import pulp

prob = pulp.LpProblem("production", pulp.LpMaximize)
# New: the problem creates its variables.
make = prob.add_variable_dicts(
    "make", ["A", "B"], lowBound=0, cat=pulp.LpInteger)
prob += 3*make["A"] + 5*make["B"], "profit"
prob += 2*make["A"] + 4*make["B"] <= 40, "machine_hours"
prob += make["A"] + make["B"] <= 15, "labour"
# New: CBC through COIN_CMD.
solver = pulp.COIN_CMD(msg=False, timeLimit=30)
stats = prob.solve(solver)
# New: status and objective from the returned statistics.
print(stats.status_str, stats.objective)
if stats.has_solution:
    # New: look constraints up by name.
    print(prob.get_constraint_by_name("labour").slack)
