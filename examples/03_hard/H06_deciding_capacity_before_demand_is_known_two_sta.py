"""
H06 - Deciding Capacity Before Demand Is Known: Two-Stage Stochastic Programming
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A start-up must choose its production capacity K now, at $30 per unit of
capacity. Demand next season is uncertain:

| Scenario | Low | Medium | High | Boom |
|---|---|---|---|---|
| Demand | 400 | 700 | 1,000 | 1,300 |
| Probability | 0.25 | 0.40 | 0.25 | 0.10 |

Once demand is known, the firm produces in-house up to K at $20/unit, and
can outsource extra units at $75/unit. Every unit sold earns $90. Unmet
demand is simply lost. Choose K to maximize expected profit, and quantify
(a) how much it is worth to model uncertainty instead of planning for
average demand, and (b) how much perfect forecasts would be worth.

Concepts: scenarios, recourse, VSS and EVPI
PuLP syntax: a model-building function, fixing first-stage decisions,
comparing solutions

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H06_deciding_capacity_before_demand_is_known_two_sta.py
"""
import pulp

dem = [400, 700, 1000, 1300]
prob_s = [0.25, 0.40, 0.25, 0.10]
CAPC, MAKE, OUT, PRICE = 30, 20, 75, 90

# One function builds and solves the model for any scenario set, optionally
# with capacity fixed.
def solve(dem, prob_s, fix_K=None):
    m = pulp.LpProblem("Capacity", pulp.LpMaximize)
    S = range(len(dem))
    K = m.add_variable("K", lowBound=0)
    y = m.add_variable_dicts("inhouse", S, 0)
    o = m.add_variable_dicts("outsrc", S, 0)
    # Unit margins: in-house and outsourced.
    m1, m2 = PRICE - MAKE, PRICE - OUT
    # Probability-weighted second-stage profit.
    second = pulp.lpSum(prob_s[s] * (m1 * y[s] + m2 * o[s])
                        for s in S)
    # Expected profit = first-stage cost + expected recourse profit.
    m += -CAPC * K + second
    for s in S:
        m += y[s] <= K
        m += y[s] + o[s] <= dem[s]
    if fix_K is not None:
        # Evaluate a *given* first-stage decision.
        m += K == fix_K, "fixed_capacity"
    m.solve(pulp.COIN_CMD(msg=False))
    return K.value(), pulp.value(m.objective)

# The stochastic (recourse) solution.
K_rp, RP = solve(dem, prob_s)
mean = sum(p * d for p, d in zip(prob_s, dem))
# Plan for the average demand only.
K_ev, _ = solve([mean], [1.0])
# …then evaluate that plan against all scenarios.
_, EEV = solve(dem, prob_s, fix_K=K_ev)
# Perfect information: best profit in each scenario separately, averaged.
WS = sum(p * solve([d], [1.0])[1]
         for p, d in zip(prob_s, dem))

print(f"RP : K = {K_rp:6.0f}  expected profit {RP:9,.0f}")
print(f"EV : K = {K_ev:6.0f}  (mean demand {mean:.0f})")
print(f"EEV: expected profit of EV plan    {EEV:9,.0f}")
print(f"VSS = RP - EEV = {RP - EEV:,.0f}")
print(f"WS = {WS:,.0f}   EVPI = WS - RP = {WS - RP:,.0f}")
