"""
H08 - Keeping the Lights On: A Small Unit-Commitment Model
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A small grid operator must decide, hour by hour for the next 12 hours, which
of three generators to run and at what output, to meet demand at minimum
cost.

| Unit | Min (MW) | Max (MW) | Fuel (/MWh) | No-load (/h) | Start-up ($) | Ramp (MW/h) | Min up (h) | Initially |
|---|---|---|---|---|---|---|---|---|
| Coal | 100 | 300 | 20 | 500 | 3,000 | 100 | 4 | on, 200 MW |
| Gas | 50 | 200 | 35 | 200 | 800 | 150 | 3 | off |
| Peaker | 10 | 100 | 70 | 50 | 100 | 100 | 1 | off |

Hourly demand (MW) is in the code. Online units must also provide a spinning
reserve: the total maximum capacity of units that are on must be at least
110% of demand.

Concepts: on/off decisions over time, start-up costs, ramping, minimum up-
time, reserve
PuLP syntax: time-indexed binaries, start-up indicators, rolling-window
constraints

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H08_keeping_the_lights_on_a_small_unit_commitment_mo.py
"""
import pulp

D = [220, 200, 190, 210, 280, 350,
     420, 460, 440, 380, 300, 250]
T = range(len(D))
# unit: (Pmin, Pmax, fuel, no-load, start-up, ramp, min-up, on0, p0).
G = {
    "coal":   (100, 300, 20, 500, 3000, 100, 4, 1, 200),
    "gas":    (50, 200, 35, 200, 800, 150, 3, 0, 0),
    "peaker": (10, 100, 70, 50, 100, 100, 1, 0, 0),
}
m = pulp.LpProblem("UnitCommitment", pulp.LpMinimize)
u = m.add_variable_dicts("on", (G, T), cat="Binary")
v = m.add_variable_dicts("start", (G, T), cat="Binary")
p = m.add_variable_dicts("p", (G, T), lowBound=0)

m += pulp.lpSum(G[g][2] * p[g][t] + G[g][3] * u[g][t]
                + G[g][4] * v[g][t] for g in G for t in T)
for t in T:
    m += (pulp.lpSum(p[g][t] for g in G) == D[t],
          f"demand_{t}")
    m += (pulp.lpSum(G[g][1] * u[g][t] for g in G)
          >= 1.1 * D[t], f"reserve_{t}")
# Unpack the unit's data tuple directly in the loop header (underscores
# ignore unused fields).
for g, (pmin, pmax, _, _, _, R, L, on0, p0) in G.items():
    for t in T:
        # Hour 0 compares with the initial state (a number).
        u_prev = u[g][t - 1] if t > 0 else on0
        p_prev = p[g][t - 1] if t > 0 else p0
        m += p[g][t] <= pmax * u[g][t]
        m += p[g][t] >= pmin * u[g][t]
        m += v[g][t] >= u[g][t] - u_prev
        # Ramp-up limit, relaxed in the start-up hour.
        m += p[g][t] - p_prev <= R + pmax * v[g][t]
        # Ramp-down limit, relaxed when switching off.
        m += p_prev - p[g][t] <= R + pmax * (1 - u[g][t])
        end = min(t + L, len(D))
        window = [u[g][k] for k in range(t, end)]
        # If started at t, stay on for L hours (or until the horizon
        # ends).
        m += pulp.lpSum(window) >= len(window) * v[g][t]

# gapRel=0: don't stop early at a gap tolerance; prove optimality.
stats = m.solve(pulp.COIN_CMD(msg=False, gapRel=0))
# gap_rel is the relative optimality gap at the end of the solve.
print(stats.status_str, f"| gap {stats.gap_rel:.2%}"
      f" | cost ${stats.objective:,.0f}")
print("hour  " + " ".join(f"{t:4d}" for t in T))
print("demand" + " ".join(f"{d:4d}" for d in D))
for g in G:
    row = " ".join(f"{p[g][t].value():4.0f}" for t in T)
    print(f"{g:6s}{row}")
