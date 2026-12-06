"""
H10 - Engineering a Large Model: p-Median on 120 Locations
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A national NGO wants to place 8 regional hubs among 120 village locations
(coordinates generated with a fixed random seed), so that the total demand-
weighted distance from every village to its nearest hub is minimized. This
is the p-median problem, the same model used by the hospital-location paper
in R01. With 120 × 120 assignment variables it is large enough that *how*
you build and solve it starts to matter.

Concepts: scale, sparse formulations, time limits and gaps, warm starts,
reading solver statistics, saving models
PuLP syntax: timeLimit, gapRel, LpSolveStats fields, setInitialValue,
writeLP, toJson

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H10_engineering_a_large_model_p_median_on_120_locati.py
"""
import math, random, time
import pulp

# Fixed seed: anyone re-running gets the same instance (essential for
# reproducible research).
random.seed(42)
n, P_HUBS, KNN = 120, 8, 25
pts = [(random.uniform(0, 100), random.uniform(0, 100))
       for _ in range(n)]
# Village demand weights.
w = [random.randint(1, 10) for _ in range(n)]
N = range(n)
d = [[math.dist(pts[i], pts[j]) for j in N] for i in N]
# For each village, keep only its 25 nearest candidate hubs (including
# itself).
cand = {i: sorted(N, key=lambda j: d[i][j])[:KNN]
        for i in N}
arcs = [(i, j) for i in N for j in cand[i]]

t0 = time.time()
m = pulp.LpProblem("pMedian", pulp.LpMinimize)
y = m.add_variable_dicts("hub", N, cat="Binary")
# Assignments can be continuous: with binary hubs, an optimal solution
# assigns each village wholly to its nearest open hub.
x = m.add_variable_dicts("asg", arcs, 0, 1)
m += pulp.lpSum(w[i] * d[i][j] * x[i, j] for i, j in arcs)
for i in N:
    m += pulp.lpSum(x[i, j] for j in cand[i]) == 1
for i, j in arcs:
    m += x[i, j] <= y[j]
m += pulp.lpSum(y.values()) == P_HUBS
# numVariables() and numConstraints() report model size.
nv, nc = m.numVariables(), m.numConstraints()
print(f"built {nv} variables, {nc} constraints"
      f" in {time.time() - t0:.1f}s")

# Weighted distance if hubs H are open.
def total(H):
    return sum(w[i] * min(d[i][h] for h in H) for i in N)
# Greedy warm start: begin with the heaviest village…
hubs = [max(N, key=lambda j: w[j])]
# …then repeatedly add the hub that most reduces total weighted distance.
while len(hubs) < P_HUBS:
    rest = [j for j in N if j not in hubs]
    hubs.append(min(rest, key=lambda j: total(hubs + [j])))
print(f"greedy heuristic: {total(hubs):,.1f}")
for j in N:
    y[j].setInitialValue(1 if j in hubs else 0)

# Stop after 60 s or when within 0.5% of optimal, whichever comes first.
solver = pulp.COIN_CMD(msg=False, timeLimit=60,
                       gapRel=0.005, warmStart=True)
stats = m.solve(solver)
print("status    :", stats.status_str,
      "| has solution:", stats.has_solution)
print(f"objective : {stats.objective:,.1f}")
# The solver's proven lower bound (minimization).
print(f"best bound: {stats.best_bound:,.1f}")
obj, bb = stats.objective, stats.best_bound
# Relative gap, computed by hand.
gap = (obj - bb) / obj
print(f"gap       : {gap:.3%} | time {stats.time:.1f}s")
open_ = sorted(j for j in N if y[j].value() > .5)
print("hubs      :", open_)
# Save the model in LP format (readable text) for inspection or for another
# solver.
m.writeLP("pmedian.lp")
# Save the full model as JSON; reload later with pulp.LpProblem.fromJson.
m.toJson("pmedian.json")
