"""
R01 - Where Should Children's Hospitals Be? A p-Median Study of Travel Times
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
D. Lesniowski and N. Terliesner (2026). "Impact of linear programming-based
optimization of pediatric hospital location and quantity on patient travel
time in Germany." *BMC Health Services Research*, 26, 150.
doi:10.1186/s12913-026-14042-y.

Problem
-------
Can reallocating paediatric emergency and inpatient services among existing
hospital sites shorten children's car travel times, and increase the share
of the population within a 40-minute threshold, without changing the number
of paediatric hospitals?

Concepts: p-median location, population-weighted travel time, threshold
analysis, comparison with k-means
PuLP syntax: sparse assignment variables, numpy, scikit-learn, post-
optimization statistics

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R01_where_should_children_s_hospitals_be_a_p_median_.py
"""
import numpy as np
import pulp
from sklearn.cluster import KMeans

# NumPy's modern random generator with a fixed seed.
rng = np.random.default_rng(7)
# A 30 × 20 grid of cells, 7 km apart.
gx, gy = np.meshgrid(np.arange(30), np.arange(20))
# Cell centroids in km (600 rows × 2 columns).
cells = np.c_[gx.ravel(), gy.ravel()] * 7.0
# Four city centres (km).
cities = np.array([[40, 30], [150, 100],
                   [170, 25], [60, 115]])
dmin = np.min(np.linalg.norm(cells[:, None] - cities[None],
                             # Distance from
                             # each cell to its
                             # nearest city
                             # (broadcasting).
                             axis=2), axis=1)
# Dense near cities, sparse in rural areas.
pop = 200 + 9000 * np.exp(-dmin / 18)

near_city = rng.choice(len(cities), 48)
# 60 existing hospitals: 48 clustered near cities…
urban = cities[near_city] + rng.normal(0, 12, (48, 2))
# …and 12 scattered in rural areas.
rural = rng.uniform([0, 0], [203, 133], (12, 2))
hosp = np.vstack([urban, rural])
H, C = range(len(hosp)), range(len(cells))
# Pairwise differences, shape (600, 60, 2).
diff = cells[:, None] - hosp[None]
gap_km = np.linalg.norm(diff, axis=2)
# Travel time (min) = road distance at 60 km/h = 1.3 × straight-line km.
tt = 1.3 * gap_km
# Today's 15 paediatric hospitals: all in cities.
current = list(rng.choice(48, 15, replace=False))

# The paper's metrics for a given set of sites.
def report(name, sites):
    # Each cell uses its nearest paediatric hospital.
    t = tt[:, sites].min(axis=1)
    order = np.argsort(t)
    cum = np.cumsum(pop[order]) / pop.sum()
    # Population-weighted median travel time.
    median = t[order][np.searchsorted(cum, 0.5)]
    mean = np.average(t, weights=pop)
    over = pop[t > 40].sum() / pop.sum()
    print(f"{name:9s} mean {mean:5.1f}  median"
          f" {median:5.1f}  >40 min {over:6.2%}")

P, KNN = 15, 20
# Prune: each cell may only use its 20 nearest hospitals.
cand = {i: list(np.argsort(tt[i])[:KNN]) for i in C}
m = pulp.LpProblem("pMedian", pulp.LpMinimize)
y = m.add_variable_dicts("ped", H, cat="Binary")
arcs = [(i, int(j)) for i in C for j in cand[i]]
x = m.add_variable_dicts("x", arcs, 0, 1)
m += pulp.lpSum(pop[i] * tt[i, j] * x[i, j]
                for i, j in arcs)
for i in C:
    m += pulp.lpSum(x[i, int(j)] for j in cand[i]) == 1
for i, j in arcs:
    m += x[i, j] <= y[j]
m += pulp.lpSum(y.values()) == P
stats = m.solve(pulp.COIN_CMD(msg=False, timeLimit=120))
lp_sites = [j for j in H if y[j].value() > .5]

# The paper's comparison method: population-weighted k-means…
km = KMeans(P, n_init=10, random_state=0).fit(
    cells, sample_weight=pop)
# …with each centre snapped to the nearest hospital.
km_sites = sorted({
    int(np.argmin(np.linalg.norm(hosp - c, axis=1)))
    for c in km.cluster_centers_})

print("solver:", stats.status_str,
      f"gap {stats.gap_rel:.2%}")
report("current", current)
report("p-median", lp_sites)
report("k-means", km_sites)
