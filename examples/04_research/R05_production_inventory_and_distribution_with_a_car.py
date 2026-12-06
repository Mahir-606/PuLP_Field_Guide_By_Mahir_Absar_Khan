"""
R05 - Production, Inventory and Distribution with a Carbon Price
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
N. Jemal, I. Raies, A. Sellami, Z. Hajej and K. Diaz (2026). "A Hybrid
Genetic Algorithm for Sustainable Multi-Site Logistics: Integrating
Production, Inventory, and Distribution Planning with Proactive CO₂ Emission
Forecasting." *Sustainability*, 18(2), 671. doi:10.3390/su18020671.

Problem
-------
A manufacturer with several production sites must plan, period by period,
how much to produce, how much to store, and how to deliver to customers with
a limited vehicle fleet, while accounting for the monetary cost of CO₂
emissions. How should the plan look, and how sensitive are cost, service
level and emissions to vehicle capacity?

Concepts: multi-site, multi-period MILP; integer vehicles; service level via
safety stock; CO₂ cost; sensitivity analysis
PuLP syntax: integer and binary variables together, z-scores with
statistics.NormalDist, a sensitivity loop

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R05_production_inventory_and_distribution_with_a_car.py
"""
import math
from statistics import NormalDist
import numpy as np
import pulp

# Seed 42, as in the paper.
rng = np.random.default_rng(42)
S, C, T = ["S1", "S2"], range(8), range(6)
site_xy = {"S1": (20, 30), "S2": (75, 60)}
cust_xy = rng.uniform(0, 100, (8, 2))
# Mean demand per customer and period.
mu = rng.integers(300, 420, 8)
sigma = 0.15 * mu
# Demand realisations, period × customer.
dem = np.maximum(0, rng.normal(mu, sigma, (6, 8))).round()
# z-score for a 90% service level (≈ 1.28).
z = NormalDist().inv_cdf(0.90)
# Safety stock each customer's supply must cover on top of demand.
safety = {c: z * sigma[c] for c in C}
dist = {(s, c): math.dist(site_xy[s], cust_xy[c])
        for s in S for c in C}
PMIN, PMAX = 300, 2000
# $ per unit produced, held, short.
PROD_C, HOLD_C, SHORT_C = 5, 0.5, 40
# $ per vehicle used; $ per unit-km.
VEH_C, KM_C = 150, 0.02
# t CO₂ per unit-km and $ per t CO₂ (illustrative values).
EF, CO2_PRICE = 0.00009, 85

def solve(vcap):
    m = pulp.LpProblem("SustainableSC", pulp.LpMinimize)
    P = m.add_variable_dicts("prod", (S, T), PMIN, PMAX)
    I = m.add_variable_dicts("stock", (S, T), 0)
    D = m.add_variable_dicts("deliv", (S, C, T), 0)
    U = m.add_variable_dicts("short", (C, T), 0)
    V = m.add_variable_dicts("veh", (S, T), 0, 2,
                             # Number of
                             # vehicles per site
                             # and period:
                             # integer, at most
                             # 2.
                             cat="Integer")
    cost = pulp.lpSum(PROD_C * P[s][t] + HOLD_C * I[s][t]
                      + VEH_C * V[s][t]
                      for s in S for t in T)
    # Transport cost and carbon cost both scale with unit-km.
    rate = KM_C + EF * CO2_PRICE
    ship = pulp.lpSum(rate * dist[s, c] * D[s][c][t]
                      for s in S for c in C for t in T)
    # Total shortage over all customers and periods.
    short = pulp.lpSum(U[c][t] for c in C for t in T)
    m += cost + ship + SHORT_C * short
    for s in S:
        for t in T:
            prev = I[s][t - 1] if t > 0 else 0
            out = pulp.lpSum(D[s][c][t] for c in C)
            m += prev + P[s][t] - out == I[s][t]
            # Deliveries limited by vehicle capacity × vehicles
            # used.
            m += out <= vcap * V[s][t]
    for c in C:
        for t in T:
            got = pulp.lpSum(D[s][c][t] for s in S)
            # Demand plus safety stock, or record a shortage.
            m += got + U[c][t] >= dem[t, c] + safety[c]
    st = m.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
    need = sum(dem[t, c] + safety[c] for c in C for t in T)
    short_qty = sum(U[c][t].value() for c in C for t in T)
    service = 1 - short_qty / need
    co2 = sum(EF * dist[s, c] * D[s][c][t].value()
              for s in S for c in C for t in T)
    return st.objective, service, co2

for vcap in (700, 800, 1200):
    obj, srv, co2 = solve(vcap)
    print(f"vehicle capacity {vcap:5d}: cost ${obj:9,.0f}"
          f"  service {srv:6.2%}  CO2 {co2:6.1f} t")
