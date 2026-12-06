"""
R03 - Rationing Vaccines Fairly Over Time: A Dynamic Allocation LP
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
A. Ganesh, P. Nimbhorkar, P. Ghosal and V. Prakash HV (2023). "Fair
Healthcare Rationing to Maximize Dynamic Utilities." arXiv:2303.11053.

Problem
-------
Scarce healthcare resources such as vaccines arrive day by day and are
reserved for categories (for example, hospitals or priority groups) with
daily quotas. People belong to one or more categories, have different
priorities, and are not available every day. Vaccinating someone earlier is
worth more than vaccinating them later. How should doses be allocated to
maximize total (time-discounted, priority-weighted) utility while respecting
supply, quotas and availability?

Concepts: time-discounted utility, category quotas, daily supply, network-
flow structure
PuLP syntax: sparse variables over feasible (agent, category, day) triples,
integrality of the LP

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R03_rationing_vaccines_fairly_over_time_a_dynamic_al.py
"""
import collections
import numpy as np
import pulp

rng = np.random.default_rng(1)
# Agents, categories (hospital clusters), days.
A, J, K = 600, 5, 14
alpha_by_age = {"18-45": 0.1, "45-60": 0.5, "60+": 0.9}
age = rng.choice(list(alpha_by_age), A, p=[.5, .3, .2])
# A plain list of floats.
alpha = [alpha_by_age[a] for a in age]
DELTA = 0.95
# Each agent picks a hospital…
home = rng.integers(0, J, A)
# …and is eligible for its cluster (here: that hospital and a neighbour).
elig = {i: {home[i], (home[i] + 1) % J} for i in range(A)}
# Each agent is available on about 60% of days.
avail = rng.random((A, K)) < 0.6
# Doses arriving each day. .tolist() converts NumPy integers to Python ints,
# which PuLP 4 requires on a constraint's right-hand side.
supply = rng.integers(25, 45, K).tolist()
# Each category may use at most 10 doses a day.
QUOTA = 10

# Feasible triples only.
F = [(i, j, k) for i in range(A) for j in elig[i]
     for k in range(K) if avail[i, k]]
m = pulp.LpProblem("Rationing", pulp.LpMaximize)
# Continuous between 0 and 1, as in the paper's LP.
x = m.add_variable_dicts("x", F, 0, 1)
# DELTA  k with days counted from 0 equals the paper's delta^k-1 with days
# from 1.
m += pulp.lpSum(alpha[i] * DELTA ** k * x[i, j, k]
                for i, j, k in F)
# Group variables once, instead of scanning F inside every constraint.
by_day = collections.defaultdict(list)
by_cat_day = collections.defaultdict(list)
by_agent = collections.defaultdict(list)
for t in F:
    i, j, k = t
    by_day[k].append(x[t])
    by_cat_day[j, k].append(x[t])
    by_agent[i].append(x[t])
for k in range(K):
    m += pulp.lpSum(by_day[k]) <= supply[k], f"supply_{k}"
for (j, k), vs in by_cat_day.items():
    m += pulp.lpSum(vs) <= QUOTA, f"quota_{j}_{k}"
for i, vs in by_agent.items():
    m += pulp.lpSum(vs) <= 1, f"once_{i}"

s = m.solve(pulp.COIN_CMD(msg=False))
vals = np.array([x[t].value() for t in F])
print(s.status_str, f"| {len(F)} variables",
      f"| utility {s.objective:.2f}")
# Which LP values are strictly between 0 and 1?
frac = (vals > 1e-6) & (vals < 1 - 1e-6)
print("fractional values:", int(frac.sum()))
day_of = {i: k for (i, j, k), v in zip(F, vals) if v > .5}
for g in alpha_by_age:
    members = [i for i in range(A) if age[i] == g]
    done = [day_of[i] for i in members if i in day_of]
    share = len(done) / len(members)
    print(f"  {g:6s} vaccinated {share:6.1%}"
          f"  mean day {np.mean(done):4.1f}")
