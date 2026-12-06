"""
M04 - The Fastest Route: Shortest Path as a Network-Flow LP
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A courier must travel from depot A to customer F through a road network. The
travel times (minutes) on one-way road segments are:

| Arc | A→B | A→C | B→C | B→D | C→E | D→E | D→F | E→F | C→D |
|---|---|---|---|---|---|---|---|---|---|
| Minutes | 7 | 9 | 3 | 12 | 11 | 2 | 15 | 6 | 8 |

Find the fastest route from A to F. (A specialised algorithm such as
Dijkstra's would also work, but the LP formulation is the building block for
many richer routing and network models.)

Concepts: flow conservation, node–arc formulation
PuLP syntax: arc dictionaries keyed by (i, j), building in/out sums,
following the solution

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M04_the_fastest_route_shortest_path_as_a_network_flo.py
"""
import pulp

time = {("A", "B"): 7, ("A", "C"): 9, ("B", "C"): 3,
        ("B", "D"): 12, ("C", "E"): 11, ("D", "E"): 2,
        ("D", "F"): 15, ("E", "F"): 6, ("C", "D"): 8}
# Collect every node that appears in any arc (a set removes duplicates).
nodes = sorted({n for arc in time for n in arc})
SRC, DST = "A", "F"

prob = pulp.LpProblem("ShortestPath", pulp.LpMinimize)
# Keys are the arc tuples. With tuple keys PuLP builds names like
# x_('A',_'B'); that is harmless.
x = prob.add_variable_dicts("x", time, lowBound=0)
prob += pulp.lpSum(time[a] * x[a] for a in time)

for n in nodes:
    # Total flow leaving node n (arcs whose tail is n).
    out_f = pulp.lpSum(x[a] for a in time if a[0] == n)
    # Total flow entering node n (arcs whose head is n).
    in_f = pulp.lpSum(x[a] for a in time if a[1] == n)
    b = 1 if n == SRC else (-1 if n == DST else 0)
    prob += out_f - in_f == b, f"flow_{n}"

stats = prob.solve(pulp.COIN_CMD(msg=False))
# Map each node to its successor on the path.
used = {i: j for (i, j) in time if x[i, j].value() > .5}
path, node = [SRC], SRC
# Walk from source to sink along used arcs.
while node != DST:
    node = used[node]
    path.append(node)
print(" -> ".join(path), "|", stats.objective, "minutes")
