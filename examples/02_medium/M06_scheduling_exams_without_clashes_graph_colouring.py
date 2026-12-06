"""
M06 - Scheduling Exams Without Clashes: Graph Colouring
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A department must schedule eight final exams into as few time slots as
possible. Two exams that share at least one student cannot be in the same
slot. The clashing pairs are:

| | | | |
|---|---|---|---|
| OR – Stats | OR – ML | OR – SCM | Stats – ML |
| Stats – Econ | ML – DB | ML – Sim | SCM – Sim |
| SCM – Ergo | Econ – DB | DB – Sim | Sim – Ergo |

At most five slots are available. What is the minimum number of slots, and
which exam goes where?

Concepts: assignment with conflicts, "slot used" indicators, symmetry
breaking
PuLP syntax: binary two-index variables, implication constraints, upBound-
free binaries

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M06_scheduling_exams_without_clashes_graph_colouring.py
"""
import pulp

exams = ["OR", "Stats", "ML", "SCM", "Econ",
         "DB", "Sim", "Ergo"]
clash = [("OR", "Stats"), ("OR", "ML"), ("OR", "SCM"),
         ("Stats", "ML"), ("Stats", "Econ"), ("ML", "DB"),
         ("ML", "Sim"), ("SCM", "Sim"), ("SCM", "Ergo"),
         ("Econ", "DB"), ("DB", "Sim"), ("Sim", "Ergo")]
# Slots 1..5.
S = range(1, 6)

prob = pulp.LpProblem("Exams", pulp.LpMinimize)
# x[e][s]: nested dict, exam first.
x = prob.add_variable_dicts("x", (exams, S), cat="Binary")
u = prob.add_variable_dicts("used", S, cat="Binary")

prob += pulp.lpSum(u[s] for s in S)
for e in exams:
    prob += pulp.lpSum(x[e][s] for s in S) == 1, f"one_{e}"
for (e, f) in clash:
    for s in S:
        # One constraint does two jobs: two clashing exams can't
        # share slot s, and any exam in s forces used[s] = 1.
        prob += x[e][s] + x[f][s] <= u[s]
for e in exams:
    for s in S:
        # Needed for exams with no clashes (none here, but keeps the
        # model correct for any data).
        prob += x[e][s] <= u[s]
for s in S:
    if s + 1 in S:
        # Symmetry breaking: slot 2 can be used only if slot 1 is.
        # Without it, many equivalent solutions differ only by slot
        # labels, and the solver wastes time exploring them.
        prob += u[s] >= u[s + 1]

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| slots:", int(stats.objective))
for s in S:
    group = [e for e in exams if x[e][s].value() > .5]
    if group:
        print(f"  slot {s}: {', '.join(group)}")
