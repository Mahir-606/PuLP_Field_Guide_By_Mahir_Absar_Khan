"""
H01 - The Travelling Salesperson: Subtour Elimination Two Ways (part 1 of 2)
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A field researcher must visit nine survey villages, starting and ending at a
base camp (node 0), travelling the shortest total distance. Coordinates (km)
are given in the code. Solve it two ways: with the compact
Miller–Tucker–Zemlin (MTZ) formulation, and with the subtour-elimination
loop that research codes use for larger instances.

Concepts: TSP, MTZ constraints, iterative cutting planes (lazy constraints
by re-solving)
PuLP syntax: binaries on arcs, continuous order variables, solve–check–add
loop

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H01_the_travelling_salesperson_subtour_elimination_t_part1.py
"""
import math, itertools
import pulp

# Node 0 is the base camp.
pts = [(50, 50), (20, 80), (35, 95), (70, 90), (90, 70),
       (85, 30), (60, 10), (30, 20), (10, 45), (45, 65)]
N = range(len(pts))
n = len(pts)
d = {(i, j): math.dist(pts[i], pts[j])
     # Only real arcs (no self-loops).
     for i in N for j in N if i != j}

prob = pulp.LpProblem("TSP_MTZ", pulp.LpMinimize)
# One binary per arc (i, j).
x = prob.add_variable_dicts("x", d, cat="Binary")
# Visit position of each village; the base camp has none.
u = prob.add_variable_dicts("u", range(1, n), 1, n - 1)
prob += pulp.lpSum(d[a] * x[a] for a in d)
for i in N:
    prob += pulp.lpSum(x[i, j] for j in N if j != i) == 1
    prob += pulp.lpSum(x[j, i] for j in N if j != i) == 1
# All ordered pairs of villages (excluding the base).
for i, j in itertools.permutations(range(1, n), 2):
    # MTZ: if x[i,j] = 1 then u[j] >= u[i] + 1.
    prob += u[i] - u[j] + n * x[i, j] <= n - 1

stats = prob.solve(pulp.COIN_CMD(msg=False))
succ = {i: j for (i, j) in d if x[i, j].value() > .5}
tour, k = [0], succ[0]
# Follow successors from the base until we return.
while k != 0:
    tour.append(k)
    k = succ[k]
print(stats.status_str, f"| {stats.objective:.1f} km")
print("tour:", " -> ".join(map(str, tour + [0])))
