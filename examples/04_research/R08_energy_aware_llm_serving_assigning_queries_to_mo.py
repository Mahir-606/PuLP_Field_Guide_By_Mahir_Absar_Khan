"""
R08 - Energy-Aware LLM Serving: Assigning Queries to Models
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
G. Wilkins, S. Keshav and R. Mortier (2024). "Offline Energy-Optimal LLM
Serving: Workload-Based Energy Models for LLM Inference on Heterogeneous
Systems." arXiv:2407.04014.

Problem
-------
Large language models of different sizes differ in both energy use and
output quality. Given a workload of queries, each with known input and
output token counts, which model should serve each query to balance energy
consumption against accuracy?

Concepts: fitting energy models with least squares, normalised multi-
objective, binary assignment, trade-off sweep
PuLP syntax: numpy.linalg.lstsq, R², binary assignment with coverage
constraints, sweeping a weight

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R08_energy_aware_llm_serving_assigning_queries_to_mo.py
"""
import numpy as np
import pulp

rng = np.random.default_rng(5)
# True (synthetic) energy coefficients α0, α1, α2 and an accuracy score per
# model.
models = {"small-7B": (0.02, 0.30, 4e-5, 0.52),
          "mid-13B": (0.04, 0.55, 7e-5, 0.58),
          "large-70B": (0.18, 2.40, 30e-5, 0.67)}

fit = {}
# Step 1: simulate 200 profiling runs per model and fit the energy model.
for k, (a0, a1, a2, _) in models.items():
    tin = rng.integers(20, 1000, 200)
    tout = rng.integers(20, 600, 200)
    # Design matrix with the paper's three terms (no intercept).
    X = np.c_[tin, tout, tin * tout]
    # "Measured" energy (J) with 5% noise.
    e = X @ [a0, a1, a2] * rng.normal(1, 0.05, 200)
    # Ordinary least squares.
    coef, *_ = np.linalg.lstsq(X, e, rcond=None)
    # R² = 1 − residual / total sum of squares.
    ss_res = ((e - X @ coef) ** 2).sum()
    r2 = 1 - ss_res / ((e - e.mean()) ** 2).sum()
    fit[k] = coef
    print(f"{k:9s} R^2 = {r2:.3f}")

# Step 2: a workload of 300 queries.
Q = range(300)
tin = rng.integers(20, 1000, 300)
tout = rng.integers(20, 600, 300)
feat = {q: [tin[q], tout[q], tin[q] * tout[q]] for q in Q}
# Predicted energy of query q on model k (as a Python float).
E = {(q, k): float(fit[k] @ feat[q])
     for q in Q for k in models}
# The paper's accuracy term: score × tokens.
Acc = {(q, k): models[k][3] * (tin[q] + tout[q])
       for q in Q for k in models}
# Normalise both terms to [0, 1], as in the paper.
eh = {key: v / max(E.values()) for key, v in E.items()}
ah = {key: v / max(Acc.values()) for key, v in Acc.items()}

def assign(zeta):
    m = pulp.LpProblem("LLMServing", pulp.LpMinimize)
    # x[q, k] = 1 if model k serves query q.
    x = m.add_variable_dicts("x", E, cat="Binary")
    m += pulp.lpSum((zeta * eh[key] - (1 - zeta) * ah[key])
                    * x[key] for key in E)
    for q in Q:
        # Every query served exactly once.
        m += pulp.lpSum(x[q, k] for k in models) == 1
    for k in models:
        # Every model gets some queries (the paper's Eq. 3).
        m += pulp.lpSum(x[q, k] for q in Q) >= 1
    m.solve(pulp.COIN_CMD(msg=False))
    # Read all values once.
    xv = {key: x[key].value() for key in E}
    used = {k: sum(xv[q, k] for q in Q) for k in models}
    energy = sum(E[key] * xv[key] for key in E) / 1000
    tokens = sum(tin[q] + tout[q] for q in Q)
    acc = sum(Acc[key] * xv[key] for key in E) / tokens
    return used, energy, acc

print(" zeta  energy(kJ)  accuracy  queries per model")
# Step 3: sweep the trade-off parameter.
for zeta in [0.0, 0.25, 0.5, 0.75, 1.0]:
    used, energy, acc = assign(zeta)
    split = "/".join(f"{used[k]:.0f}" for k in models)
    print(f" {zeta:4.2f} {energy:10.1f} {acc:9.3f}"
          f"   {split}")
