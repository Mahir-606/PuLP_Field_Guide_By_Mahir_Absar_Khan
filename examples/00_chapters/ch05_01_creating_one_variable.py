"""
Chapter 5, section 5.1: Creating one variable
Chapter title: Decision Variables
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch05_01_creating_one_variable.py
"""
import pulp

prob = pulp.LpProblem("vars", pulp.LpMinimize)
# Continuous, x ≥ 0: the most common case.
x = prob.add_variable("x", lowBound=0)
# Arguments can also be given by position: name, lowBound, upBound, cat.
n = prob.add_variable("n", 0, 10, cat="Integer")
# Binary: bounds 0 and 1 are set automatically.
b = prob.add_variable("open", cat=pulp.LpBinary)
# No bounds at all: a free variable (can be negative).
f = prob.add_variable("free")
for v in (x, n, b, f):
    print(f"{v.name:5s} cat={v.cat:10s} "
          f"bounds=[{v.lowBound}, {v.upBound}]")
