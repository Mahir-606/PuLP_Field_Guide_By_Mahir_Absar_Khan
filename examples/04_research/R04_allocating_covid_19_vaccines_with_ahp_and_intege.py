"""
R04 - Allocating COVID-19 Vaccines with AHP and Integer Programming
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
H. F. C. Culaste, N. J. D. Torres, Z. P. T. Lachica, H. G. P. Lorono, R. F.
Inguillo, M. A. E. Mata and R. A. Namoco (2023). "A decision support system
for the optimal allocation and distribution of COVID-19 vaccines using
analytic hierarchy process (AHP) and integer programming (IP) model."
*Frontiers in Applied Mathematics and Statistics*, 9, 1140434.
doi:10.3389/fams.2023.1140434.

Problem
-------
During a vaccination rollout in the Philippines, local governments had to
decide how many residents of each community (barangay) to schedule at each
vaccination station on each day, with limited station capacity and vaccine
supply. Communities should be prioritised by active cases, population
density and distance to stations. How can such priorities be combined and
turned into an optimal daily schedule?

Concepts: multi-criteria weights from pairwise comparisons, priority-
weighted IP, day-by-day rolling solves
PuLP syntax: numpy eigenvectors, AHP consistency ratio, re-solving with
updated data

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R04_allocating_covid_19_vaccines_with_ahp_and_intege.py
"""
import numpy as np
import pulp

rng = np.random.default_rng(3)
comms = [f"B{i}" for i in range(1, 11)]
stations = {"VS_A": 350, "VS_B": 500,
            # Daily station capacities (VS A and VS C as in the
            # paper).
            "VS_C": 800, "VS_D": 450}
cases = rng.integers(5, 114, 10)
density = rng.integers(271, 736, 10)
# People to vaccinate in each community, as Python ints (PuLP 4 rejects NumPy
# integers on right-hand sides).
target = rng.integers(250, 500, 10).tolist()
# km from community to station.
dist = rng.uniform(1, 12, (10, 4))

# AHP pairwise judgements on Saaty's 1–9 scale: cases vs density vs distance.
judg = np.array([[1, 3, 5],
                 [1/3, 1, 3],
                 [1/5, 1/3, 1]])
# The AHP weights are the principal eigenvector of the judgement matrix.
vals, vecs = np.linalg.eig(judg)
k = np.argmax(vals.real)
wts = np.abs(vecs[:, k].real); wts /= wts.sum()
# Consistency index (λmax − n)/(n − 1)…
CI = (vals[k].real - 3) / 2
# …divided by the random index for n = 3 gives the consistency ratio.
CR = CI / 0.58
print("criterion weights:", wts.round(3),
      f"| CR = {CR:.3f}")

def norm(v): return v / v.sum()
# Priority of community i at station j: cases and density per community,
# inverse distance per pair.
score = (wts[0] * norm(cases)[:, None]
         + wts[1] * norm(density)[:, None]
         + wts[2] * norm(1 / dist))
remaining = dict(zip(comms, target))
supply = int(sum(target))
# Rolling horizon: solve day 1, deduct, solve day 2.
for day in (1, 2):
    m = pulp.LpProblem(f"Day{day}", pulp.LpMaximize)
    x = m.add_variable_dicts("x", (comms, stations), 0,
                             cat="Integer")
    m += pulp.lpSum(score[a, b] * x[c][s]
                    for a, c in enumerate(comms)
                    for b, s in enumerate(stations))
    for c in comms:
        m += pulp.lpSum(x[c].values()) <= remaining[c]
    for s, capacity in stations.items():
        m += pulp.lpSum(x[c][s] for c in comms) <= capacity
    m += pulp.lpSum(x[c][s] for c in comms
                    for s in stations) <= supply
    m.solve(pulp.COIN_CMD(msg=False))
    done = {c: sum(x[c][s].value() for s in stations)
            for c in comms}
    for c in comms:
        # Deduct today's vaccinations before tomorrow's solve.
        remaining[c] -= round(done[c])
    supply -= round(sum(done.values()))
    first = [c for c in comms if done[c] >= 1]
    n_done = sum(done.values())
    print(f"day {day}: {n_done:.0f} vaccinated;"
          f" communities served: {', '.join(first)}")
left = {c: r for c, r in remaining.items() if r}
print("left for later:", left)
