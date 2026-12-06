"""
H03 - Job-Shop Scheduling: Disjunctive Constraints and Makespan
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A machine shop has three jobs, each consisting of three operations that must
be done in a fixed order on specific machines. Processing times (hours):

| Job | 1st operation | 2nd operation | 3rd operation |
|---|---|---|---|
| J1 | M1, 3 h | M2, 2 h | M3, 2 h |
| J2 | M1, 2 h | M3, 1 h | M2, 4 h |
| J3 | M2, 4 h | M3, 3 h | M1, 1 h |

A machine processes one operation at a time, without interruption. Minimize
the makespan: the time at which the last operation finishes.

Concepts: sequencing, either–or with big-M, makespan minimization
PuLP syntax: continuous start times, binary ordering variables, choosing a
good big-M

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H03_job_shop_scheduling_disjunctive_constraints_and_.py
"""
import itertools
import pulp

# Each job: ordered list of (machine, hours).
jobs = {"J1": [("M1", 3), ("M2", 2), ("M3", 2)],
        "J2": [("M1", 2), ("M3", 1), ("M2", 4)],
        "J3": [("M2", 4), ("M3", 3), ("M1", 1)]}
# Operation (job, position) → (machine, hours).
ops = {(j, k): jobs[j][k]
       for j in jobs for k in range(len(jobs[j]))}
# Big-M = total work (22 h).
M = sum(p for (_, p) in ops.values())

prob = pulp.LpProblem("JobShop", pulp.LpMinimize)
s = prob.add_variable_dicts("s", ops, lowBound=0)
cmax = prob.add_variable("Cmax", lowBound=0)
prob += cmax

for j in jobs:
    # Precedence inside each job.
    for k in range(len(jobs[j]) - 1):
        prob += s[j, k + 1] >= s[j, k] + ops[j, k][1]
    last = len(jobs[j]) - 1
    prob += cmax >= s[j, last] + ops[j, last][1]

# Every unordered pair of operations…
for a, b in itertools.combinations(ops, 2):
    # …that share a machine and belong to different jobs.
    if ops[a][0] != ops[b][0] or a[0] == b[0]:
        continue
    z = prob.add_variable(f"z_{a[0]}{a[1]}_{b[0]}{b[1]}",
                          cat="Binary")
    pa, pb = ops[a][1], ops[b][1]
    # If z = 1, a before b.
    prob += s[b] >= s[a] + pa - M * (1 - z)
    # If z = 0, b before a.
    prob += s[a] >= s[b] + pb - M * z

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| makespan", stats.objective)
for m in ["M1", "M2", "M3"]:
    seq = sorted((s[o].value(), o) for o in ops
                 if ops[o][0] == m)
    # Text Gantt bar: job[start-end].
    bars = [f"{o[0]}[{t:.0f}-{t + ops[o][1]:.0f}]"
            for t, o in seq]
    print(f"  {m}: " + "  ".join(bars))
