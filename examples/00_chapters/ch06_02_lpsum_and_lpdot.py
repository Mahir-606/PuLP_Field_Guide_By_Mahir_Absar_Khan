"""
Chapter 6, section 6.2: lpSum and lpDot
Chapter title: Expressions, Objectives and Constraints
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch06_02_lpsum_and_lpdot.py
"""
import pulp

prob = pulp.LpProblem("sums", pulp.LpMinimize)
items = ["a", "b", "c"]
w = {"a": 2, "b": 5, "c": 1}
x = prob.add_variable_dicts("x", items, 0)

# Sum of all variables in a dict.
print(pulp.lpSum(x.values()))
# Weighted sum with a generator: the usual pattern.
print(pulp.lpSum(w[i] * x[i] for i in items))
# Filtering inside the generator: sum over a subset.
print(pulp.lpSum(x[i] for i in items if w[i] > 1))
# Dot product of a coefficient list and a variable list.
print(pulp.lpDot([w[i] for i in items],
                 [x[i] for i in items]))
# An empty sum is the number 0: no error, which is convenient for empty
# subsets.
print(pulp.lpSum([]))
