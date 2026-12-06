"""
M03 - Ambulance Stations: Set Covering and Maximal Covering
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A city health department has divided the city into ten neighbourhoods and
identified six possible ambulance station sites. An ambulance at a site can
reach some neighbourhoods within the 8-minute response standard. The table
below shows which neighbourhoods each site covers, and the population
(thousands) of each neighbourhood.

| Site | Neighbourhoods reachable within 8 minutes |
|---|---|
| S1 | N1, N2, N3 |
| S2 | N2, N4, N5 |
| S3 | N3, N6, N7 |
| S4 | N5, N8, N9 |
| S5 | N7, N9, N10 |
| S6 | N1, N4, N6, N8 |

Populations (thousands): N1 12, N2 18, N3 9, N4 15, N5 22, N6 11, N7 7, N8
16, N9 20, N10 8.

(a) What is the smallest number of stations that covers every neighbourhood?
(b) The budget allows only two stations. Which two cover the most people?

Concepts: covering constraints, two related models, data from a coverage
matrix
PuLP syntax: building sets from data, lpSum over filtered sets, re-using one
script for two models

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M03_ambulance_stations_set_covering_and_maximal_cove.py
"""
import pulp

# site: list of neighbourhoods reached within 8 minutes.
reach = {"S1": ["N1", "N2", "N3"],
         "S2": ["N2", "N4", "N5"],
         "S3": ["N3", "N6", "N7"],
         "S4": ["N5", "N8", "N9"],
         "S5": ["N7", "N9", "N10"],
         "S6": ["N1", "N4", "N6", "N8"]}
pop = {"N1": 12, "N2": 18, "N3": 9, "N4": 15, "N5": 22,
       "N6": 11, "N7": 7, "N8": 16, "N9": 20, "N10": 8}
# Invert the data: for each neighbourhood, the list of sites that reach it,
# S(n).
covers = {n: [s for s in reach if n in reach[s]]
          for n in pop}

# (a) minimum number of stations covering everyone
A = pulp.LpProblem("SetCover", pulp.LpMinimize)
y = A.add_variable_dicts("y", reach, cat="Binary")
# Count of stations opened.
A += pulp.lpSum(y.values())
for n in pop:
    # At least one chosen site must reach n.
    A += (pulp.lpSum(y[s] for s in covers[n]) >= 1,
          f"cov_{n}")
# We don't need the returned statistics here, so we don't store them.
A.solve(pulp.COIN_CMD(msg=False))
print("(a) stations:",
      [s for s in reach if y[s].value() > .5])

# (b) best two stations by population covered
B = pulp.LpProblem("MaxCover", pulp.LpMaximize)
# A new problem needs its own variables. In PuLP 4 a variable belongs to
# exactly one problem.
yb = B.add_variable_dicts("y", reach, cat="Binary")
z = B.add_variable_dicts("z", pop, cat="Binary")
B += pulp.lpSum(pop[n] * z[n] for n in pop)
B += pulp.lpSum(yb.values()) == 2, "budget"
for n in pop:
    B += z[n] <= pulp.lpSum(yb[s] for s in covers[n])
B.solve(pulp.COIN_CMD(msg=False))
chosen = [s for s in reach if yb[s].value() > .5]
print("(b) stations:", chosen,
      "| covered (000s):", pulp.value(B.objective),
      "of", sum(pop.values()))
