"""
H01 - The Travelling Salesperson: Subtour Elimination Two Ways (part 2 of 2)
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
Run:      python H01_the_travelling_salesperson_subtour_elimination_t_part2.py
"""
import math
import pulp

pts = [(50, 50), (20, 80), (35, 95), (70, 90), (90, 70),
       (85, 30), (60, 10), (30, 20), (10, 45), (45, 65)]
N = range(len(pts))
d = {(i, j): math.dist(pts[i], pts[j])
     for i in N for j in N if i != j}

prob = pulp.LpProblem("TSP_DFJ", pulp.LpMinimize)
x = prob.add_variable_dicts("x", d, cat="Binary")
prob += pulp.lpSum(d[a] * x[a] for a in d)
for i in N:
    prob += pulp.lpSum(x[i, j] for j in N if j != i) == 1
    prob += pulp.lpSum(x[j, i] for j in N if j != i) == 1

# Split a successor map into its separate loops.
def cycles(succ):
    seen, out = set(), []
    for s in succ:
        if s in seen:
            continue
        cyc, k = [], s
        while k not in seen:
            seen.add(k)
            cyc.append(k)
            k = succ[k]
        out.append(cyc)
    return out

rounds = 0
# Solve, look for subtours, add cuts, repeat.
while True:
    prob.solve(pulp.COIN_CMD(msg=False))
    succ = {i: j for (i, j) in d if x[i, j].value() > .5}
    loops = cycles(succ)
    # One loop through all nodes = a valid tour. Done.
    if len(loops) == 1:
        break
    rounds += 1
    # For every subtour found, forbid that set from closing on itself.
    for S in loops:
        prob += pulp.lpSum(x[i, j] for i in S for j in S
                           if i != j) <= len(S) - 1
print(f"cut rounds: {rounds} | length "
      f"{pulp.value(prob.objective):.1f} km")
print("tour:", loops[0])
