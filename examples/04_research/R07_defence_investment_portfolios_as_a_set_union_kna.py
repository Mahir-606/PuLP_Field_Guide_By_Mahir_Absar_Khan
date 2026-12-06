"""
R07 - Defence Investment Portfolios as a Set-Union Knapsack
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
C. C. N. Kuhn, G. Calbert, I. Garanovich and T. Weir (2023). "Integer linear
programming supporting portfolio design." arXiv:2303.14364.

Problem
-------
Australia's Department of Defence must choose an investment portfolio.
Capabilities are delivered by options, and each option needs a set of
projects. Projects are shared between options, so a project's cost is paid
once even if several chosen options use it. Budgets apply year by year, and
some baseline projects are mandatory. Which options and projects should be
funded?

Concepts: set-union knapsack, options that require all their projects,
multi-year budgets, solver comparison
PuLP syntax: linking constraints with len(...), mandatory items, timing CBC
vs HiGHS

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R07_defence_investment_portfolios_as_a_set_union_kna.py
"""
import numpy as np
import pulp

rng = np.random.default_rng(11)
NP, NO, YEARS = 40, 30, range(4)
# Cost of each project in each of 4 years ($M).
cost = rng.integers(5, 40, (NP, 4)).tolist()
# The set S_o of projects option o requires.
needs = {o: sorted(rng.choice(NP, rng.integers(2, 6),
                              replace=False).tolist())
         for o in range(NO)}
value = rng.integers(10, 100, NO).tolist()
budget = [250, 250, 230, 230]
baseline = [0, 1, 2]

def solve(solver):
    m = pulp.LpProblem("SUKP", pulp.LpMaximize)
    y = m.add_variable_dicts("proj", range(NP),
                             cat="Binary")
    z = m.add_variable_dicts("opt", range(NO),
                             cat="Binary")
    m += pulp.lpSum(value[o] * z[o] for o in range(NO))
    for o, S in needs.items():
        # The paper's linking constraint.
        m += pulp.lpSum(y[p] for p in S) >= len(S) * z[o]
    for t in YEARS:
        m += pulp.lpSum(cost[p][t] * y[p]
                        for p in range(NP)) <= budget[t]
    for p in baseline:
        m += y[p] == 1, f"baseline_{p}"
    st = m.solve(solver)
    opts = [o for o in range(NO) if z[o].value() > .5]
    projs = [p for p in range(NP) if y[p].value() > .5]
    return st, opts, projs

for name, solver in [("CBC", pulp.COIN_CMD(msg=False)),
                     ("HiGHS", pulp.HiGHS(msg=False))]:
    st, opts, projs = solve(solver)
    print(f"{name:5s}: value {st.objective:5.0f}  options "
          f"{len(opts):2d}  projects {len(projs):2d}"
          f"  time {st.time:.2f}s")
shared = sum(1 for p in projs
             # How many funded projects serve more than one
             # option.
             if sum(p in needs[o] for o in opts) > 1)
print("projects shared by several chosen options:", shared)
