"""
R02 - Rostering an Emergency Unit: Reproducing a Published Nurse-Scheduling ILP
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
Y. Tohu, F. Tahir, A. Saidi, I. Dau, A. S. Ekshan, F. Elliyin and D.
Wungguli (2026). "Nurse Scheduling Model Strategy in Emergency Unit Using
Integer Linear Programming." *Journal of Innovative and Creativity (JOECY)*,
6(2), 35217–35220.

Problem
-------
Toto Hospital in Gorontalo, Indonesia, schedules 25 emergency-unit nurses
over 30 days. Every day must have at least 8 nurses on the morning shift, 6
on the afternoon shift and 4 on the night shift, and a nurse who works a
night shift must not work the next day's morning or afternoon shift. Can an
integer program produce a valid roster that also gives nurses as many days
off as possible?

Concepts: exact reproduction from published data, model statistics,
extension with fairness
PuLP syntax: three-index binaries, numVariables, numConstraints, adding an
extension and comparing

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R02_rostering_an_emergency_unit_reproducing_a_publis.py
"""
import pulp

NURSES, DAYS = range(25), range(30)
# 0 morning, 1 afternoon, 2 night, 3 off: the paper's coding.
SHIFTS = range(4)
COST = [1, 1, 1, 0]
NEED = {0: 8, 1: 6, 2: 4}

# Builds the paper's model; balance=(lo, hi) adds the workload extension.
def build(balance=None):
    m = pulp.LpProblem("NurseER", pulp.LpMinimize)
    X = m.add_variable_dicts("X", (NURSES, DAYS, SHIFTS),
                             cat="Binary")
    m += pulp.lpSum(COST[k] * X[i][j][k] for i in NURSES
                    for j in DAYS for k in SHIFTS)
    for i in NURSES:
        for j in DAYS:
            # One assignment (possibly "off") per nurse per day.
            m += pulp.lpSum(X[i][j].values()) == 1
            # Rest rule: no morning or afternoon after a night.
            if j > 0:
                m += X[i][j - 1][2] + X[i][j][0] <= 1
                m += X[i][j - 1][2] + X[i][j][1] <= 1
    for j in DAYS:
        for k, req in NEED.items():
            m += (pulp.lpSum(X[i][j][k] for i in NURSES)
                  >= req)
    if balance:
        lo, hi = balance
        for i in NURSES:
            work = pulp.lpSum(X[i][j][k] for j in DAYS
                              for k in range(3))
            m += work >= lo
            m += work <= hi
    return m, X

m, X = build()
s = m.solve(pulp.COIN_CMD(msg=False))
print(f"variables {m.numVariables()}, constraints "
      f"{m.numConstraints()}")
print("paper model:", s.status_str, "| shifts:",
      s.objective, f"| {s.time:.2f}s")
# Days nurse i works (shifts 0–2).
def workdays(X, i):
    return sum(X[i][j][k].value() for j in DAYS
               for k in range(3))
work = [workdays(X, i) for i in NURSES]
print("  days per nurse: min", min(work), "max", max(work))

# 540 shifts / 25 nurses = 21.6, so 21 or 22 each is the fairest possible.
m2, X2 = build(balance=(21, 22))
s2 = m2.solve(pulp.COIN_CMD(msg=False))
work2 = [workdays(X2, i) for i in NURSES]
print("balanced   :", s2.status_str, "| shifts:",
      s2.objective, "| min", min(work2), "max", max(work2))
