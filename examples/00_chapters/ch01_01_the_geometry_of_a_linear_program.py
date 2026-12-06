"""
Chapter 1, section 1.5: The geometry of a linear program
Chapter title: Optimization in Plain Language
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch01_01_the_geometry_of_a_linear_program.py
"""
import pulp

# Build a tiny model with the given function and report the solver status.
def status_of(build):
    m = pulp.LpProblem("demo", pulp.LpMaximize)
    x = m.add_variable("x", lowBound=0)
    build(m, x)
    return m.solve(pulp.COIN_CMD(msg=False)).status_str

def ok(m, x):
    # Two statements on one line, separated by ;, just to keep the demo
    # short.
    m += x; m += x <= 4
def infeasible(m, x):
    m += x; m += x >= 5; m += x <= 3
def unbounded(m, x):
    # Nothing stops x from growing.
    m += x; m += x >= 1

for f in (ok, infeasible, unbounded):
    print(f"{f.__name__:10s} -> {status_of(f)}")
