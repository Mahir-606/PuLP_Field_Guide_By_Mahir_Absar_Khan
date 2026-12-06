"""
M08 - Loading Trucks: Bin Packing with a Heuristic Warm-Up
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
Fourteen pallets must be shipped in identical trucks that each carry at most
100 units of weight. The pallet weights are:

42, 63, 67, 57, 93, 90, 38, 36, 45, 42, 33, 79, 27, 57.

What is the minimum number of trucks, and which pallets go on which truck?

Concepts: bin packing, upper bound from a heuristic, lower bound, symmetry
breaking
PuLP syntax: heuristic in plain Python + MIP, setInitialValue,
warmStart=True

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M08_loading_trucks_bin_packing_with_a_heuristic_warm.py
"""
import math
import pulp

# Pallet weights, indexed 0..13.
w = [42, 63, 67, 57, 93, 90, 38,
     36, 45, 42, 33, 79, 27, 57]
CAP = 100
# Pallet indices 0..13.
P = range(len(w))

# First-Fit Decreasing: heaviest pallets first…
order = sorted(P, key=lambda i: -w[i])
# …each truck is a list of pallet indices.
ffd = []
for i in order:
    # …put each pallet on the first truck with room…
    for truck in ffd:
        if sum(w[j] for j in truck) + w[i] <= CAP:
            truck.append(i)
            break
    # …for … else: runs only if no truck had room, so open a new one.
    else:
        ffd.append([i])
LB = math.ceil(sum(w) / CAP)
print("lower bound:", LB, "| FFD trucks:", len(ffd))

# The MIP never needs more trucks than the heuristic used.
B = range(len(ffd))
prob = pulp.LpProblem("BinPacking", pulp.LpMinimize)
x = prob.add_variable_dicts("x", (P, B), cat="Binary")
u = prob.add_variable_dicts("u", B, cat="Binary")
prob += pulp.lpSum(u.values())
for i in P:
    prob += pulp.lpSum(x[i][b] for b in B) == 1
for b in B:
    load = pulp.lpSum(w[i] * x[i][b] for i in P)
    # Capacity, and a truck carrying anything must be "used".
    prob += load <= CAP * u[b]
    if b > 0:
        prob += u[b - 1] >= u[b]

# Warm start: tell the solver the heuristic solution as initial values.
for b, truck in enumerate(ffd):
    u[b].setInitialValue(1)
    for i in P:
        x[i][b].setInitialValue(1 if i in truck else 0)

# warmStart=True makes CBC read the initial values.
solver = pulp.COIN_CMD(msg=False, warmStart=True)
stats = prob.solve(solver)
print(stats.status_str, "| trucks:", int(stats.objective))
for b in B:
    load = [w[i] for i in P if x[i][b].value() > .5]
    if load:
        print(f"  truck {b+1}: {load} = {sum(load)}")
