"""
H09 - Cutting Paper Rolls: Column Generation
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A paper mill cuts large rolls 100 cm wide into narrower rolls to satisfy
orders:

| Width (cm) | 45 | 36 | 31 | 14 |
|---|---|---|---|---|
| Rolls ordered | 97 | 610 | 395 | 211 |

A cutting pattern says how many rolls of each width are cut from one big
roll (e.g. two 36 cm and one 14 cm, wasting 14 cm). Minimize the number of
big rolls used.

Concepts: cutting stock, master problem and pricing problem, using duals to
generate columns
PuLP syntax: add_column with constraint coefficients, .pi, iterative LP
solves, final integer solve

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H09_cutting_paper_rolls_column_generation.py
"""
import math
import pulp

W = 100
width = [45, 36, 31, 14]
dem = [97, 610, 395, 211]
I = range(len(width))

master = pulp.LpProblem("CuttingStock", pulp.LpMinimize)
cols, patterns = [], []
# Initial patterns: only one width per roll, as many as fit (// is integer
# division).
start = [[W // width[i] if k == i else 0 for k in I]
         for i in I]
for j, pat in enumerate(start):
    x = master.add_variable(f"pat{j}", lowBound=0)
    cols.append(x)
    patterns.append(pat)
master += pulp.lpSum(cols)
# Keep the demand constraint objects: we need their duals and we attach new
# columns to them.
dcon = []
for i in I:
    rolls = pulp.lpSum(pat[i] * x
                       for pat, x in zip(patterns, cols))
    dcon.append(master.addConstraint(rolls >= dem[i],
                                     f"dem_{i}"))

while True:
    # Solve the restricted master LP.
    master.solve(pulp.COIN_CMD(msg=False))
    # Shadow prices: value of one more roll of each width.
    pi = [c.pi for c in dcon]
    price = pulp.LpProblem("Pricing", pulp.LpMaximize)
    a = price.add_variable_dicts("a", I, 0, cat="Integer")
    price += pulp.lpSum(pi[i] * a[i] for i in I)
    price += pulp.lpSum(width[i] * a[i] for i in I) <= W
    price.solve(pulp.COIN_CMD(msg=False))
    # No pattern has negative reduced cost: the LP is optimal.
    if pulp.value(price.objective) <= 1 + 1e-9:
        break
    new = [round(a[i].value()) for i in I]
    # The new column's entries: constraint object → coefficient.
    coef = {dcon[i]: new[i] for i in I if new[i]}
    # Add the pattern as a column with objective coefficient 1.
    x = master.add_column(f"pat{len(cols)}", lowBound=0,
                          obj=1.0, coefficients=coef)
    cols.append(x)
    patterns.append(new)

lp_bound = pulp.value(master.objective)
# Rolls are whole, so round the LP bound up.
lb = math.ceil(lp_bound)
print(f"patterns: {len(cols)} | LP bound {lp_bound:.2f}"
      f" -> at least {lb} rolls")
for x in cols:
    # Turn the final master into an integer program over the generated
    # patterns.
    x.cat = "Integer"
master.solve(pulp.COIN_CMD(msg=False))
best = round(pulp.value(master.objective))
print("integer solution:", best, "rolls")
for x, pat in zip(cols, patterns):
    if x.value() > .5:
        cut = " + ".join(f"{n}x{width[i]}"
                         for i, n in enumerate(pat) if n)
        print(f"  {x.value():4.0f} rolls cut as {cut}")
