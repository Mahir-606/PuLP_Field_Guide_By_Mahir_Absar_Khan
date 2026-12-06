"""
Chapter 5, section 5.4: add_variable_dict, add_variable_matrix and comprehensions
Chapter title: Decision Variables
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch05_03_add_variable_dict_add_variable_matrix_and_compre.py
"""
import pulp

prob = pulp.LpProblem("forms", pulp.LpMinimize)
flat = prob.add_variable_dict("a", (["r1", "r2"], [1, 2]),
                              # Flat dict with
                              # every (row,
                              # col)
                              # combination as
                              # a key.
                              0)
print(flat)
mat = prob.add_variable_matrix("m", (range(2), range(3)),
                               # Lists of
                               # lists:
                               # mat[1][2].
                               0)
print(mat)
cap = {("Dhaka", "Khulna"): 300,
       ("Khulna", "Jessore"): 120}
# Comprehension: each variable gets its own upper bound and a clean name;
# only existing arcs get variables.
link = {(i, j): prob.add_variable(f"link_{i}_{j}", 0, c)
        for (i, j), c in cap.items()}
print(link, link[("Khulna", "Jessore")].upBound)
