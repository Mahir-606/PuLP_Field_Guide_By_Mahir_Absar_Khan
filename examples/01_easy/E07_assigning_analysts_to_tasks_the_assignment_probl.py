"""
E07 - Assigning Analysts to Tasks: The Assignment Problem
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A lab manager must give four data-analysis tasks to four research
assistants, one task each. The table shows how many hours each person would
need for each task. Which assignment minimizes total hours?

| Hours | Cleaning | Modelling | Visualising | Reporting |
|---|---|---|---|---|
| Ayesha | 9 | 12 | 7 | 10 |
| Rafi | 6 | 14 | 9 | 8 |
| Nusrat | 11 | 8 | 10 | 12 |
| Tanvir | 7 | 10 | 6 | 9 |

Concepts: one-to-one matching, binary two-index variables
PuLP syntax: add_variable_dict (tuple keys), lpSum, == constraints

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E07_assigning_analysts_to_tasks_the_assignment_probl.py
"""
import pulp

people = ["Ayesha", "Rafi", "Nusrat", "Tanvir"]
tasks = ["Cleaning", "Modelling", "Visualising",
         "Reporting"]
H = [[9, 12, 7, 10], [6, 14, 9, 8],
     [11, 8, 10, 12], [7, 10, 6, 9]]
hours = {(p, t): H[i][j] for i, p in enumerate(people)
         for j, t in enumerate(tasks)}

prob = pulp.LpProblem("Assign", pulp.LpMinimize)
# Flat dict with keys (person, task) covering every combination.
y = prob.add_variable_dict("y", (people, tasks),
                           cat=pulp.LpBinary)

# Iterating over a dict gives its keys, here every (p, t) pair.
prob += pulp.lpSum(hours[k] * y[k] for k in y)
for p in people:
    # y[p, t] is shorthand for y[(p, t)].
    prob += (pulp.lpSum(y[p, t] for t in tasks)
             == 1, f"one_task_{p}")
for t in tasks:
    prob += (pulp.lpSum(y[p, t] for p in people)
             == 1, f"one_person_{t}")

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| hours:", stats.objective)
# .items() yields (key, variable) pairs; unpack the key directly.
for (p, t), var in y.items():
    if var.value() > 0.5:
        print(f"  {p:7s} -> {t}")
