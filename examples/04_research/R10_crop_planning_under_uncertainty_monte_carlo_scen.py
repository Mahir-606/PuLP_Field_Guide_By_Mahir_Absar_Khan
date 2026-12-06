"""
R10 - Crop Planning Under Uncertainty: Monte Carlo Scenarios and a Risk-Averse Objective
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
R. Liu, Y. Li, Z. Cheng and P. Zhang (2025). "Robust Crop Planning under
Uncertainty: Aligning Economic Optimality with Agronomic Sustainability."
arXiv:2512.10396.

Problem
-------
Farmers decide what to plant on each plot for several years ahead, while
prices and yields are uncertain. Planting the same crop repeatedly degrades
soil, while legumes restore it. How can a plan be economically good on
average, robust to bad years, and agronomically sustainable?

Concepts: crop rotation rules, Monte Carlo scenarios, expected value vs
CVaR, out-of-sample evaluation
PuLP syntax: binary planting decisions, scenario profit expressions, CVaR
linearization

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R10_crop_planning_under_uncertainty_monte_carlo_scen.py
"""
import numpy as np
import pulp

rng = np.random.default_rng(2025)
crops = ["wheat", "maize", "soy", "veg"]
# Expected revenue per plot per year (price × yield, $).
mean_rev = np.array([900, 1000, 700, 1500])
cost = np.array([400, 450, 300, 800])
# Vegetables: profitable but very volatile.
vol = np.array([0.10, 0.15, 0.10, 0.45])
# Correlation of revenue shocks between crops.
corr = np.array([[1, .6, .3, 0], [.6, 1, .3, 0],
                 [.3, .3, 1, 0], [0, 0, 0, 1]])
# Cholesky factor turns independent normals into correlated ones.
L = np.linalg.cholesky(corr)

# Monte Carlo: revenue[s, year, crop] for n scenarios.
def scenarios(n):
    z = rng.standard_normal((n, 3, 4)) @ L.T
    # Lognormal shocks with the right mean.
    return mean_rev * np.exp(vol * z - vol ** 2 / 2)

PLOTS, YEARS, C = range(8), range(3), range(4)
SOY = crops.index("soy")
# Optimize on 300 scenarios; evaluate on 2,000 new ones.
train, test = scenarios(300), scenarios(2000)

def plan(objective, alpha=0.10):
    m = pulp.LpProblem("Crops", pulp.LpMaximize)
    x = m.add_variable_dicts("x", (PLOTS, C, YEARS),
                             cat="Binary")
    S = range(len(train))
    # Number of plots planted with crop c in year t.
    area = {(c, t): pulp.lpSum(x[p][c][t] for p in PLOTS)
            for c in C for t in YEARS}
    # Scenario margins, shape (S, years, crops).
    margin = train - cost
    # One profit expression per scenario.
    profit = [pulp.lpSum(float(margin[s, t, c])
                         * area[c, t]
                         for c in C for t in YEARS)
              for s in S]
    if objective == "mean":
        m += pulp.lpSum(profit) / len(train)
    else:
        # Free variable (no bounds).
        eta = m.add_variable("VaR")
        u = m.add_variable_dicts("u", S, lowBound=0)
        # Number of scenarios in the worst α tail.
        n_tail = alpha * len(train)
        tail = pulp.lpSum(u.values()) / n_tail
        m += eta - tail
        for s in S:
            m += u[s] >= eta - profit[s]
    for p in PLOTS:
        for t in YEARS:
            m += pulp.lpSum(x[p][c][t] for c in C) == 1
            for c in C:
                if t + 1 in YEARS:
                    # Rotation: no repeat on the same
                    # plot next year.
                    m += x[p][c][t] + x[p][c][t + 1] <= 1
        # Legume (soy) at least once per plot.
        m += pulp.lpSum(x[p][SOY][t] for t in YEARS) >= 1
    m.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
    # Plots per crop and year, as a (years × crops) array.
    return np.array([[sum(x[p][c][t].value()
                          for p in PLOTS)
                      for c in C] for t in YEARS])

# Out-of-sample profit distribution of a plan.
def evaluate(a, alpha=0.10):
    prof = ((test - cost) * a).sum(axis=(1, 2))
    worst = np.sort(prof)[: int(alpha * len(prof))]
    p5 = np.percentile(prof, 5)
    return prof.mean(), worst.mean(), p5

for name in ["mean", "cvar"]:
    a = plan(name)
    mean, cvar, p5 = evaluate(a)
    vegs = int(a[:, crops.index("veg")].sum())
    print(f"{name:4s} plan: E[profit] {mean:7,.0f}"
          f"  CVaR10% {cvar:7,.0f}  P5 {p5:7,.0f}"
          f"  veg {vegs}")
