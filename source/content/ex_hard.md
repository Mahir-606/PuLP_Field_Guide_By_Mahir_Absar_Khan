@example H01 | hard | The Travelling Salesperson: Subtour Elimination Two Ways | TSP, MTZ constraints, iterative cutting planes (lazy constraints by re-solving) | binaries on arcs, continuous order variables, solve–check–add loop

### The problem

A field researcher must visit nine survey villages, starting and ending at a base camp (node 0), travelling the shortest total distance. Coordinates (km) are given in the code. Solve it two ways: with the compact **Miller–Tucker–Zemlin (MTZ)** formulation, and with the **subtour-elimination loop** that research codes use for larger instances.

### Why the obvious model fails

"Enter every node once and leave every node once" is an assignment problem. Its optimal solution is often a set of disjoint small loops (**subtours**), for example 0→3→0 and 1→2→4→1. We must forbid them.

```model
variables | x_{ij} \in \{0,1\}  ## travel directly from i to j
minimize | \sum_{i \ne j} d_{ij} x_{ij}
subject to | \sum_{j} x_{ij} = 1,   \sum_{j} x_{ji} = 1   \forall i  ## leave and enter once
MTZ | u_i - u_j + n \cdot x_{ij} \le n - 1   \forall i \ne j,  i, j \ge 1  ## order of visit
 | 1 \le u_i \le n - 1   ## position of node i in the tour
DFJ (cuts) | \sum_{i,j \in S} x_{ij} \le |S| - 1   \forall S  ## no loop inside any subset S
```

MTZ adds a "visit position" $u_i$: if the tour goes from $i$ to $j$ then $u_j \ge u_i + 1$, which is impossible around a loop that avoids node 0. It is compact but has a weak LP relaxation. The DFJ constraints are much stronger but there are exponentially many, so we add only the ones that the current solution violates, and re-solve.

### Code 1: the MTZ formulation

```pulp
import math, itertools
import pulp

pts = [(50, 50), (20, 80), (35, 95), (70, 90), (90, 70),  #> Node 0 is the base camp.
       (85, 30), (60, 10), (30, 20), (10, 45), (45, 65)]
N = range(len(pts))
n = len(pts)
d = {(i, j): math.dist(pts[i], pts[j])
     for i in N for j in N if i != j}  #> Only real arcs (no self-loops).

prob = pulp.LpProblem("TSP_MTZ", pulp.LpMinimize)
x = prob.add_variable_dicts("x", d, cat="Binary")  #> One binary per arc `(i, j)`.
u = prob.add_variable_dicts("u", range(1, n), 1, n - 1)  #> Visit position of each village; the base camp has none.
prob += pulp.lpSum(d[a] * x[a] for a in d)
for i in N:
    prob += pulp.lpSum(x[i, j] for j in N if j != i) == 1
    prob += pulp.lpSum(x[j, i] for j in N if j != i) == 1
for i, j in itertools.permutations(range(1, n), 2):  #> All ordered pairs of villages (excluding the base).
    prob += u[i] - u[j] + n * x[i, j] <= n - 1  #> MTZ: if `x[i,j] = 1` then `u[j] >= u[i] + 1`.

stats = prob.solve(pulp.COIN_CMD(msg=False))
succ = {i: j for (i, j) in d if x[i, j].value() > .5}
tour, k = [0], succ[0]
while k != 0:  #> Follow successors from the base until we return.
    tour.append(k)
    k = succ[k]
print(stats.status_str, f"| {stats.objective:.1f} km")
print("tour:", " -> ".join(map(str, tour + [0])))
```

### Code 2: the subtour-elimination loop

```pulp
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

def cycles(succ):  #> Split a successor map into its separate loops.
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
while True:  #> Solve, look for subtours, add cuts, repeat.
    prob.solve(pulp.COIN_CMD(msg=False))
    succ = {i: j for (i, j) in d if x[i, j].value() > .5}
    loops = cycles(succ)
    if len(loops) == 1:  #> One loop through all nodes = a valid tour. Done.
        break
    rounds += 1
    for S in loops:  #> For every subtour found, forbid that set from closing on itself.
        prob += pulp.lpSum(x[i, j] for i in S for j in S
                           if i != j) <= len(S) - 1
print(f"cut rounds: {rounds} | length "
      f"{pulp.value(prob.objective):.1f} km")
print("tour:", loops[0])
```

### Reading the result

Both methods return a tour of the same length; the second prints how many rounds of cuts were needed. On ten nodes either approach is instant. As instances grow, MTZ's weak relaxation makes branch-and-bound slow, while the cut loop (or, in commercial solvers, **lazy-constraint callbacks**) scales to hundreds of nodes. The loop pattern, *solve → inspect solution → add violated constraints → re-solve*, is one of the most useful techniques in this book: it also appears in column generation (H09) and in Benders decomposition.

:::tip Where the tour starts
The cut-loop solution prints the tour starting from node 0 because `cycles` starts from the first key in `succ`, which is node 0. If you need a specific start, rotate the list.
:::

@example H02 | hard | Delivering with a Small Fleet: Capacitated Vehicle Routing | CVRP, load-based subtour elimination, fleet size | `add_variable_dicts` on arcs, big-M load propagation, route extraction

### The problem

A pharmacy distributor serves eight clinics from one depot with vans that each carry at most **15 boxes**. At most **three** vans are available. Each clinic must be visited exactly once by one van. Clinic demands (boxes) and coordinates are in the code. Minimize total distance.

### The model on paper

```model
variables | x_{ij} \in \{0,1\}  ## a van drives from i to j
 | q_i \le l_i \le Q  ## load delivered so far when leaving clinic i
minimize | \sum d_{ij} x_{ij}
subject to | \sum_j x_{ij} = 1,  \sum_j x_{ji} = 1   \forall clinics i
 | \sum_j x_{0j} = \sum_j x_{j0} \le K  ## vans leaving = vans returning ≤ K
 | l_j \ge l_i + q_j - Q(1 - x_{ij})   \forall i \ne j  clinics  ## load grows along a route
```

The load constraint does double duty: it eliminates subtours (a loop not through the depot would need ever-increasing loads) and enforces van capacity (loads never exceed $Q$).

### The code, line by line

```pulp
import math
import pulp

depot = (50, 50)
clinics = {1: ((15, 70), 4), 2: ((25, 90), 6),  #> clinic: ((x, y), demand in boxes).
           3: ((55, 85), 5), 4: ((85, 80), 3),
           5: ((90, 40), 7), 6: ((70, 15), 4),
           7: ((35, 20), 6), 8: ((10, 35), 5)}
Q, K = 15, 3  #> Van capacity and fleet size.
loc = {0: depot, **{c: v[0] for c, v in clinics.items()}}  #> All locations, with the depot as node 0. `**` merges dictionaries.
q = {c: v[1] for c, v in clinics.items()}
V = list(loc)
d = {(i, j): math.dist(loc[i], loc[j])
     for i in V for j in V if i != j}

prob = pulp.LpProblem("CVRP", pulp.LpMinimize)
x = prob.add_variable_dicts("x", d, cat="Binary")
l = {c: prob.add_variable(f"load_{c}", q[c], Q)  #> Each clinic's load variable gets its own lower bound (its demand).
     for c in clinics}
prob += pulp.lpSum(d[a] * x[a] for a in d)

for c in clinics:
    prob += pulp.lpSum(x[c, j] for j in V if j != c) == 1
    prob += pulp.lpSum(x[j, c] for j in V if j != c) == 1
leave = pulp.lpSum(x[0, j] for j in clinics)
back = pulp.lpSum(x[j, 0] for j in clinics)
prob += leave == back, "depot_balance"
prob += leave <= K, "fleet"
for i in clinics:
    for j in clinics:
        if i != j:
            prob += l[j] >= l[i] + q[j] - Q * (1 - x[i, j])  #> Big-M = Q: inactive when `x[i,j] = 0`, enforces load growth when 1.

stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
print(stats.status_str, f"| {stats.objective:.1f} km")
succ = {i: j for (i, j) in d  #> Successor of every clinic (arcs out of the depot are handled separately).
        if i != 0 and x[i, j].value() > .5}
starts = [j for j in clinics if x[0, j].value() > .5]  #> Each arc out of the depot begins one route.
for r, s in enumerate(starts, 1):
    route, k = [s], s
    while succ[k] != 0:
        k = succ[k]
        route.append(k)
    load = sum(q[c] for c in route)
    path = " -> ".join(map(str, route))
    print(f"  van {r}: 0 -> {path} -> 0   load {load}/{Q}")
```

### Reading the result

Total demand is 40 boxes and each van carries 15, so at least $\lceil 40/15 \rceil = 3$ vans are needed: the fleet limit is tight. Each printed route stays within capacity, and the solver has chosen how to group clinics and in which order to visit them simultaneously, which is what makes vehicle routing hard. Real research instances (Solomon, Augerat benchmarks) with 50–100 customers need stronger formulations or heuristics; this model is the standard starting point and a correct reference to validate heuristic code against on small instances.

@example H03 | hard | Job-Shop Scheduling: Disjunctive Constraints and Makespan | sequencing, either–or with big-M, makespan minimization | continuous start times, binary ordering variables, choosing a good big-M

### The problem

A machine shop has three jobs, each consisting of three operations that must be done in a fixed order on specific machines. Processing times (hours):

| Job | 1st operation | 2nd operation | 3rd operation |
|---|---|---|---|
| J1 | M1, 3 h | M2, 2 h | M3, 2 h |
| J2 | M1, 2 h | M3, 1 h | M2, 4 h |
| J3 | M2, 4 h | M3, 3 h | M1, 1 h |

A machine processes one operation at a time, without interruption. Minimize the **makespan**: the time at which the last operation finishes.

### The model on paper

For two operations $a$ and $b$ on the same machine, either $a$ finishes before $b$ starts **or** $b$ finishes before $a$ starts. With a binary $z_{ab}$ and a big number $M$:

```model
variables | s_o \ge 0  ## start time of operation o
 | z_{ab} \in \{0,1\}  ## 1 if a precedes b on their shared machine
 | C_{max}  ## makespan
minimize | C_{max}
subject to | s_{next} \ge s_o + p_o   ## job order
 | s_b \ge s_a + p_a - M(1 - z_{ab}),   s_a \ge s_b + p_b - M z_{ab}  ## machine disjunction
 | C_{max} \ge s_o + p_o   \forall o
```

$M$ must be large enough to switch a constraint off, but no larger: the sum of all processing times (22 h) is a safe and reasonably tight choice. Huge values like 10⁶ cause numerical trouble and weak relaxations.

### The code, line by line

```pulp
import itertools
import pulp

jobs = {"J1": [("M1", 3), ("M2", 2), ("M3", 2)],  #> Each job: ordered list of (machine, hours).
        "J2": [("M1", 2), ("M3", 1), ("M2", 4)],
        "J3": [("M2", 4), ("M3", 3), ("M1", 1)]}
ops = {(j, k): jobs[j][k]  #> Operation `(job, position)` → (machine, hours).
       for j in jobs for k in range(len(jobs[j]))}
M = sum(p for (_, p) in ops.values())  #> Big-M = total work (22 h).

prob = pulp.LpProblem("JobShop", pulp.LpMinimize)
s = prob.add_variable_dicts("s", ops, lowBound=0)
cmax = prob.add_variable("Cmax", lowBound=0)
prob += cmax

for j in jobs:
    for k in range(len(jobs[j]) - 1):  #> Precedence inside each job.
        prob += s[j, k + 1] >= s[j, k] + ops[j, k][1]
    last = len(jobs[j]) - 1
    prob += cmax >= s[j, last] + ops[j, last][1]

for a, b in itertools.combinations(ops, 2):  #> Every unordered pair of operations…
    if ops[a][0] != ops[b][0] or a[0] == b[0]:  #> …that share a machine and belong to different jobs.
        continue
    z = prob.add_variable(f"z_{a[0]}{a[1]}_{b[0]}{b[1]}",
                          cat="Binary")
    pa, pb = ops[a][1], ops[b][1]
    prob += s[b] >= s[a] + pa - M * (1 - z)  #> If `z = 1`, a before b.
    prob += s[a] >= s[b] + pb - M * z  #> If `z = 0`, b before a.

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| makespan", stats.objective)
for m in ["M1", "M2", "M3"]:
    seq = sorted((s[o].value(), o) for o in ops
                 if ops[o][0] == m)
    bars = [f"{o[0]}[{t:.0f}-{t + ops[o][1]:.0f}]"  #> Text Gantt bar: job[start-end].
            for t, o in seq]
    print(f"  {m}: " + "  ".join(bars))
```

### Reading the result

The printout is a text Gantt chart: for each machine, the jobs in order with their start and end hours. Two quick lower bounds help you judge it: the longest job needs 8 hours of processing (J3: 4 + 3 + 1), and the busiest machine has 10 hours of work (M2: 2 + 4 + 4). The makespan can never be below the larger of these, 10 hours. The solver needs **11 hours**, one more than the bound: once the job orders and the other two machines are respected, M2's three operations cannot be packed back to back without an idle hour. Simple bounds are not always achievable, which is exactly why we need the MIP, and its `Optimal` status proves that 11 is the best possible.

:::warn Big-M hygiene
Choose the smallest valid $M$ (a horizon, a capacity, a sum of durations). Too-large values make the LP relaxation useless and can make the solver accept slightly infeasible solutions because of floating-point tolerances (Section 9.5).
:::

@example H04 | hard | Lot Sizing with Setups: When to Switch Production Lines | capacitated multi-item lot sizing (CLSP), setup costs and times, big-M from capacity | three families of variables over (item, period), tight big-M per item and period

### The problem

A food-processing line makes three products over six weeks. Each week the line has **160 hours**. Producing a product in a week requires a **setup** (cleaning and changeover) that costs money and consumes line hours, whether you make 1 unit or 1,000. Unsold units can be stored at a holding cost per unit per week. Demand must be met on time; no starting stock.

| Product | Hours/unit | Setup cost ($) | Setup time (h) | Holding ($/unit/week) |
|---|---|---|---|---|
| Juice | 0.10 | 600 | 10 | 0.40 |
| Jam | 0.15 | 450 | 8 | 0.25 |
| Sauce | 0.12 | 500 | 12 | 0.30 |

Weekly demand is in the code. When should each product be set up, and how much should be made each time?

### The model on paper

Producing large batches saves setups but costs holding; producing every week saves holding but costs setups and line time. The binary setup variable $y_{it}$ captures the fixed cost:

```model
variables | x_{it} \ge 0,  I_{it} \ge 0,  y_{it} \in \{0,1\}
minimize | \sum_{i,t} (S_i y_{it} + h_i I_{it})
subject to | I_{i,t-1} + x_{it} - d_{it} = I_{it}  ## inventory balance
 | \sum_i (a_i x_{it} + st_i y_{it}) \le 160   \forall t  ## line hours incl. setup time
 | x_{it} \le M_{it} y_{it}  ## produce only after a setup
```

A **tight** big-M is crucial here. $M_{it}$ = the smaller of (a) remaining demand from week $t$ to the end and (b) what the line could make in a week. Tight values make the LP relaxation much closer to the integer optimum.

### The code, line by line

```pulp
import pulp

items = {"Juice": (0.10, 600, 10, 0.40),  #> product: (hours/unit, setup $, setup hours, holding $).
         "Jam": (0.15, 450, 8, 0.25),
         "Sauce": (0.12, 500, 12, 0.30)}
dem = {"Juice": [300, 450, 200, 500, 350, 400],
       "Jam": [200, 150, 300, 250, 100, 300],
       "Sauce": [250, 300, 300, 200, 400, 250]}
T = range(6)
CAP = 160

prob = pulp.LpProblem("CLSP", pulp.LpMinimize)
x = prob.add_variable_dicts("make", (items, T), 0)
I = prob.add_variable_dicts("inv", (items, T), 0)
y = prob.add_variable_dicts("setup", (items, T),
                            cat="Binary")

prob += pulp.lpSum(items[i][1] * y[i][t]  #> Setup costs plus holding costs.
                   + items[i][3] * I[i][t]
                   for i in items for t in T)
for t in T:
    hours = pulp.lpSum(items[i][0] * x[i][t]  #> Run time plus setup time.
                       + items[i][2] * y[i][t]
                       for i in items)
    prob += hours <= CAP, f"hours_{t}"
for i in items:
    a = items[i][0]
    for t in T:
        prev = I[i][t - 1] if t > 0 else 0
        prob += prev + x[i][t] - dem[i][t] == I[i][t]
        M = min(sum(dem[i][t:]), (CAP - items[i][2]) / a)  #> Tight big-M: remaining demand, or one week's maximum output.
        prob += x[i][t] <= M * y[i][t], f"link_{i}_{t}"

stats = prob.solve(pulp.COIN_CMD(msg=False, gapRel=0))  #> `gapRel=0` asks CBC to prove optimality exactly (its default tolerance is small but non-zero).
print(stats.status_str, f"| cost ${stats.objective:,.0f}")
for i in items:
    row = "".join(f"{x[i][t].value():6.0f}" for t in T)
    print(f"  {i:6s}{row}")
used = [sum(items[i][0] * x[i][t].value() + items[i][2]
            * y[i][t].value() for i in items) for t in T]
print("  hours " + "".join(f"{u:6.0f}" for u in used))
```

### Reading the result

Each row shows weekly production for one product (a zero means no setup that week); the last row shows line hours used. Expect batches that cover two or more weeks of demand for products with high setup costs and low holding costs, and hours close to 160 in weeks where the line is the bottleneck. Lot-sizing models like this sit at the core of MRP systems and of many production-planning papers; extensions include backlogging, setup carry-over, sequence-dependent setups and multiple machines.

@example H05 | hard | Designing a Two-Echelon Supply Chain | network design, single sourcing, flow conservation at depots, cost decomposition | binaries for opening and assignment, continuous flows, results to pandas

### The problem

A consumer-goods company has two plants and is choosing among four candidate distribution centres (DCs) to serve ten retail regions. Plants have limited capacity. Opening a DC has a fixed annual cost, and each DC has a throughput capacity. For simple operations, **each region must be served by exactly one DC** (single sourcing). Costs per unit are plant→DC and DC→region. Design the network.

### The model on paper

```model
variables | o_d \in \{0,1\}  ## open DC d
 | a_{dr} \in \{0,1\}  ## region r served by DC d
 | f_{pd} \ge 0  ## units shipped plant p → DC d
minimize | \sum F_d o_d + \sum c_{pd} f_{pd} + \sum g_{dr} D_r a_{dr}
subject to | \sum_d a_{dr} = 1   \forall r  ## single sourcing
 | \sum_p f_{pd} = \sum_r D_r a_{dr}   \forall d  ## DC flow balance
 | \sum_r D_r a_{dr} \le K_d o_d   \forall d  ## DC capacity if open
 | \sum_d f_{pd} \le P_p   \forall p  ## plant capacity
 | a_{dr} \le o_d  ## assign only to open DCs
```

### The code, line by line

```pulp
import pandas as pd
import pulp

plants = {"P_North": 9000, "P_South": 7000}  #> Plant capacity (units/year).
dcs = {"DC_A": (40000, 6000), "DC_B": (35000, 5000),  #> DC: (fixed cost $/year, capacity units/year).
       "DC_C": (45000, 8000), "DC_D": (30000, 4500)}
regions = {"R1": 1200, "R2": 900, "R3": 1500, "R4": 800,
           "R5": 1100, "R6": 1300, "R7": 700, "R8": 1600,
           "R9": 1000, "R10": 1400}
c_pd = pd.DataFrame([[2, 4, 3, 5], [5, 2, 4, 3]],  #> Plant→DC unit costs as a DataFrame, which is how such data usually arrive.
                    index=list(plants), columns=list(dcs))
g = pd.DataFrame(
    [[3, 6, 4, 7, 5, 8, 6, 4, 7, 5],  #> DC→region unit costs: one row per DC, one column per region.
     [6, 3, 5, 4, 7, 4, 5, 6, 3, 6],
     [4, 5, 3, 5, 4, 6, 4, 3, 5, 4],
     [7, 4, 6, 3, 6, 3, 4, 7, 4, 7]],
    index=list(dcs), columns=list(regions))

m = pulp.LpProblem("NetworkDesign", pulp.LpMinimize)
o = m.add_variable_dicts("open", dcs, cat="Binary")
a = m.add_variable_dicts("assign", (dcs, regions),
                         cat="Binary")
f = m.add_variable_dicts("flow", (plants, dcs), lowBound=0)
fixed = pulp.lpSum(dcs[d][0] * o[d] for d in dcs)
inbound = pulp.lpSum(c_pd.loc[p, d] * f[p][d]  #> `.loc[row, col]` reads one cell of a DataFrame.
                     for p in plants for d in dcs)
outbound = pulp.lpSum(g.loc[d, r] * regions[r] * a[d][r]
                      for d in dcs for r in regions)
m += fixed + inbound + outbound

for r in regions:
    m += (pulp.lpSum(a[d][r] for d in dcs) == 1,
          f"single_{r}")
for d in dcs:
    served = pulp.lpSum(regions[r] * a[d][r]  #> Demand of the regions assigned to DC `d`.
                        for r in regions)
    inflow = pulp.lpSum(f[p][d] for p in plants)
    m += inflow == served, f"bal_{d}"
    m += served <= dcs[d][1] * o[d], f"cap_{d}"
    for r in regions:
        m += a[d][r] <= o[d]  #> Redundant given the capacity constraint, but tightens the LP relaxation.
for p in plants:
    m += (pulp.lpSum(f[p][d] for d in dcs) <= plants[p],
          f"plant_{p}")

stats = m.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, f"| total ${stats.objective:,.0f}")
fx, ib, ob = (pulp.value(e)
              for e in (fixed, inbound, outbound))
print(f"  fixed ${fx:,.0f}  inbound ${ib:,.0f}"
      f"  outbound ${ob:,.0f}")
rows = [(r, d, regions[r]) for d in dcs for r in regions
        if a[d][r].value() > .5]
plan = pd.DataFrame(rows,
                    columns=["region", "dc", "demand"])  #> Results straight into a DataFrame for analysis or export (`plan.to_csv(...)`).
print(plan.groupby("dc")["demand"].agg(["count", "sum"]))
```

### Reading the result

The printed breakdown shows how the optimum balances fixed costs against transport costs, and the pandas summary lists, for each open DC, how many regions it serves and its total throughput, which you can compare with its capacity. Sending results to a DataFrame is the natural bridge from optimization to the rest of a research pipeline: plots, tables for the paper, or scenario comparisons with `pd.concat`.

@example H06 | hard | Deciding Capacity Before Demand Is Known: Two-Stage Stochastic Programming | scenarios, recourse, VSS and EVPI | a model-building function, fixing first-stage decisions, comparing solutions

### The problem

A start-up must choose its production capacity $K$ now, at **$30 per unit** of capacity. Demand next season is uncertain:

| Scenario | Low | Medium | High | Boom |
|---|---|---|---|---|
| Demand | 400 | 700 | 1,000 | 1,300 |
| Probability | 0.25 | 0.40 | 0.25 | 0.10 |

Once demand is known, the firm produces in-house up to $K$ at **$20/unit**, and can outsource extra units at **$75/unit**. Every unit sold earns **$90**. Unmet demand is simply lost. Choose $K$ to maximize expected profit, and quantify (a) how much it is worth to model uncertainty instead of planning for average demand, and (b) how much perfect forecasts would be worth.

### The model on paper

The **first-stage** decision $K$ is made once; **second-stage** (recourse) decisions $y_s$ (in-house) and $o_s$ (outsourced) are made separately in each scenario $s$.

```model
maximize | -30K + \sum_s p_s (90(y_s + o_s) - 20y_s - 75o_s)
subject to | y_s \le K   \forall s  ## in-house limited by capacity
 | y_s + o_s \le d_s   \forall s  ## can't sell more than demand
 | K, y_s, o_s \ge 0
```

Three standard quantities from the stochastic-programming literature:

- **RP** (recourse problem): the optimal expected profit of the model above.
- **EEV**: the expected profit if we choose $K$ by planning for *average* demand (the "EV solution") and then live with it in every scenario. **VSS = RP − EEV** is the *value of the stochastic solution*.
- **WS** (wait-and-see): the expected profit if we could pick $K$ after seeing demand. **EVPI = WS − RP** is the *expected value of perfect information*.

### The code, line by line

```pulp
import pulp

dem = [400, 700, 1000, 1300]
prob_s = [0.25, 0.40, 0.25, 0.10]
CAPC, MAKE, OUT, PRICE = 30, 20, 75, 90

def solve(dem, prob_s, fix_K=None):  #> One function builds and solves the model for any scenario set, optionally with capacity fixed.
    m = pulp.LpProblem("Capacity", pulp.LpMaximize)
    S = range(len(dem))
    K = m.add_variable("K", lowBound=0)
    y = m.add_variable_dicts("inhouse", S, 0)
    o = m.add_variable_dicts("outsrc", S, 0)
    m1, m2 = PRICE - MAKE, PRICE - OUT  #> Unit margins: in-house and outsourced.
    second = pulp.lpSum(prob_s[s] * (m1 * y[s] + m2 * o[s])  #> Probability-weighted second-stage profit.
                        for s in S)
    m += -CAPC * K + second  #> Expected profit = first-stage cost + expected recourse profit.
    for s in S:
        m += y[s] <= K
        m += y[s] + o[s] <= dem[s]
    if fix_K is not None:
        m += K == fix_K, "fixed_capacity"  #> Evaluate a *given* first-stage decision.
    m.solve(pulp.COIN_CMD(msg=False))
    return K.value(), pulp.value(m.objective)

K_rp, RP = solve(dem, prob_s)  #> The stochastic (recourse) solution.
mean = sum(p * d for p, d in zip(prob_s, dem))
K_ev, _ = solve([mean], [1.0])  #> Plan for the average demand only.
_, EEV = solve(dem, prob_s, fix_K=K_ev)  #> …then evaluate that plan against all scenarios.
WS = sum(p * solve([d], [1.0])[1]  #> Perfect information: best profit in each scenario separately, averaged.
         for p, d in zip(prob_s, dem))

print(f"RP : K = {K_rp:6.0f}  expected profit {RP:9,.0f}")
print(f"EV : K = {K_ev:6.0f}  (mean demand {mean:.0f})")
print(f"EEV: expected profit of EV plan    {EEV:9,.0f}")
print(f"VSS = RP - EEV = {RP - EEV:,.0f}")
print(f"WS = {WS:,.0f}   EVPI = WS - RP = {WS - RP:,.0f}")
```

### Reading the result

The stochastic solution chooses less capacity than the average-demand plan. The intuition is the newsvendor's: an extra unit of capacity costs $30 for sure but saves $55 (outsourcing $75 versus in-house $20) only in scenarios where demand exceeds capacity. It pays only if that probability exceeds 30/55 ≈ 0.55, and demand exceeds 700 with probability 0.35 only. The VSS is what the firm would lose by planning with an average forecast; the EVPI caps what it should ever pay for a better forecast (for example, a machine-learning demand model). Reporting VSS and EVPI is standard practice in stochastic-programming papers.

:::tip Scaling up
With many scenarios (often sampled from data or a simulation), this **extensive form** grows linearly, which is fine up to thousands of scenarios for LPs. Beyond that, decomposition methods (L-shaped / Benders) solve one small subproblem per scenario and exchange cuts, using exactly the solve-check-add loop of H01.
:::

@example H07 | hard | Volume Discounts: Piecewise-Linear Costs with Binary Variables | non-convex piecewise-linear functions, λ (convex-combination) formulation, SOS2 logic, fixed order charges | breakpoints and weights, adjacency constraints, comparing a wrong and a right model

### The problem

A plant needs **2,600 kg** of resin. Supplier A offers **incremental discounts**: $10/kg for the first 1,000 kg, $8/kg for the next 1,000 kg, and $6/kg above 2,000 kg (up to 3,000 kg). Supplier B charges a flat $8.50/kg, can deliver at most 1,500 kg, and adds a **$1,000 order fee** if used at all. How much should be bought from each supplier?

### Why binaries are needed

Supplier A's total cost is a **concave** piecewise-linear function (the price per kg falls). Minimizing a concave cost is non-convex, so an LP alone cannot represent it correctly. The standard **λ-formulation** writes the quantity and its cost as weighted combinations of the breakpoints $(b_k, c_k)$:

```model
 | q_A = \sum_k \lambda_k b_k,   cost_A = \sum_k \lambda_k c_k,   \sum_k \lambda_k = 1,   \lambda_k \ge 0
adjacency | \lambda_k \le z_{k-1} + z_k,   \sum_k z_k = 1,   z_k \in \{0,1\}  ## only two neighbouring λ's may be positive
fixed fee | q_B \le 1500 w,   cost_B = 8.5 q_B + 1000 w,   w \in \{0,1\}
```

Without the adjacency constraints, the solver could mix the first and last breakpoints, "inventing" a cheaper cost curve. We solve both versions to see the error. (Mathematically, the adjacency rule is an **SOS2** condition; some solvers accept it natively, but the binary version works with every MIP solver.)

### The code, line by line

```pulp
import pulp

bq = [0, 1000, 2000, 3000]  #> Breakpoint quantities for supplier A…
bc = [0, 10000, 18000, 24000]  #> …and total cost at each breakpoint.
NEED = 2600
K = range(len(bq))
SEG = range(len(bq) - 1)  #> Segments between neighbouring breakpoints.

def solve(adjacency):
    m = pulp.LpProblem("Resin", pulp.LpMinimize)
    lam = m.add_variable_dicts("lam", K, 0, 1)
    qB = m.add_variable("qB", 0, 1500)
    w = m.add_variable("useB", cat="Binary")
    qA = pulp.lpSum(lam[k] * bq[k] for k in K)  #> Quantity and cost of A as expressions of the λ weights.
    costA = pulp.lpSum(lam[k] * bc[k] for k in K)
    costB = 8.5 * qB + 1000 * w
    m += costA + costB
    m += pulp.lpSum(lam.values()) == 1
    m += qA + qB == NEED
    m += qB <= 1500 * w  #> Fixed-charge link: buying from B forces paying the fee.
    if adjacency:
        z = m.add_variable_dicts("seg", SEG, cat="Binary")
        m += pulp.lpSum(z.values()) == 1  #> Exactly one active segment…
        for k in K:
            near = [z[s] for s in (k - 1, k) if s in z]  #> …and λ_k may be positive only if one of its two neighbouring segments is active.
            m += lam[k] <= pulp.lpSum(near)
    m.solve(pulp.COIN_CMD(msg=False))
    return (pulp.value(qA), qB.value(),
            pulp.value(costA), pulp.value(m.objective))

for adj in (False, True):
    qa, qb, ca, tot = solve(adj)
    tag = "with adjacency " if adj else "NO adjacency   "
    print(f"{tag} A={qa:6.0f} kg  B={qb:6.0f} kg  "
          f"cost A=${ca:,.0f}  total=${tot:,.0f}")
true_A = 18000 + 6 * (2600 - 2000)  #> The real price of 2,600 kg from A, computed by hand.
print(f"true cost of 2,600 kg from A: ${true_A:,.0f}")
```

### Reading the result

Without adjacency, the "solution" claims a cost for supplier A that is lower than the true price list allows: it has blended the 0 kg and 3,000 kg breakpoints. With adjacency, the cost of A matches the hand calculation exactly. Whether B is used depends on whether its flat price beats A's marginal price after the fee; the model decides this correctly because the fee is a fixed charge with its own binary. Convex piecewise costs (prices that *rise* with volume) do not need binaries at all; the plain λ-formulation, or one variable per segment, is exact for them in a minimization (Section 8.7).

@example H08 | hard | Keeping the Lights On: A Small Unit-Commitment Model | on/off decisions over time, start-up costs, ramping, minimum up-time, reserve | time-indexed binaries, start-up indicators, rolling-window constraints

### The problem

A small grid operator must decide, hour by hour for the next 12 hours, which of three generators to run and at what output, to meet demand at minimum cost.

| Unit | Min (MW) | Max (MW) | Fuel ($/MWh) | No-load ($/h) | Start-up ($) | Ramp (MW/h) | Min up (h) | Initially |
|---|---|---|---|---|---|---|---|---|
| Coal | 100 | 300 | 20 | 500 | 3,000 | 100 | 4 | on, 200 MW |
| Gas | 50 | 200 | 35 | 200 | 800 | 150 | 3 | off |
| Peaker | 10 | 100 | 70 | 50 | 100 | 100 | 1 | off |

Hourly demand (MW) is in the code. Online units must also provide a **spinning reserve**: the total maximum capacity of units that are on must be at least 110% of demand.

### The model on paper

```model
variables | u_{gt} \in \{0,1\}  ## unit g on in hour t
 | v_{gt} \in \{0,1\}  ## unit g starts up in hour t
 | p_{gt} \ge 0  ## output (MW)
minimize | \sum_{g,t} (c_g p_{gt} + NL_g u_{gt} + SU_g v_{gt})
subject to | \sum_g p_{gt} = D_t,   \sum_g P^{max}_g u_{gt} \ge 1.1 D_t
 | P^{min}_g u_{gt} \le p_{gt} \le P^{max}_g u_{gt}
 | v_{gt} \ge u_{gt} - u_{g,t-1}  ## start-up when switching on
 | p_{gt} - p_{g,t-1} \le R_g + P^{max}_g v_{gt},   p_{g,t-1} - p_{gt} \le R_g + P^{max}_g (1 - u_{gt})
 | \sum_{\tau = t}^{t+L_g-1} u_{g\tau} \ge L_g v_{gt}  ## minimum up-time
```

### The code, line by line

```pulp
import pulp

D = [220, 200, 190, 210, 280, 350,
     420, 460, 440, 380, 300, 250]
T = range(len(D))
G = {  #> unit: (Pmin, Pmax, fuel, no-load, start-up, ramp, min-up, on0, p0).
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
for g, (pmin, pmax, _, _, _, R, L, on0, p0) in G.items():  #> Unpack the unit's data tuple directly in the loop header (underscores ignore unused fields).
    for t in T:
        u_prev = u[g][t - 1] if t > 0 else on0  #> Hour 0 compares with the initial state (a number).
        p_prev = p[g][t - 1] if t > 0 else p0
        m += p[g][t] <= pmax * u[g][t]
        m += p[g][t] >= pmin * u[g][t]
        m += v[g][t] >= u[g][t] - u_prev
        m += p[g][t] - p_prev <= R + pmax * v[g][t]  #> Ramp-up limit, relaxed in the start-up hour.
        m += p_prev - p[g][t] <= R + pmax * (1 - u[g][t])  #> Ramp-down limit, relaxed when switching off.
        end = min(t + L, len(D))
        window = [u[g][k] for k in range(t, end)]
        m += pulp.lpSum(window) >= len(window) * v[g][t]  #> If started at `t`, stay on for `L` hours (or until the horizon ends).

stats = m.solve(pulp.COIN_CMD(msg=False, gapRel=0))  #> `gapRel=0`: don't stop early at a gap tolerance; prove optimality.
print(stats.status_str, f"| gap {stats.gap_rel:.2%}"  #> `gap_rel` is the relative optimality gap at the end of the solve.
      f" | cost ${stats.objective:,.0f}")
print("hour  " + " ".join(f"{t:4d}" for t in T))
print("demand" + " ".join(f"{d:4d}" for d in D))
for g in G:
    row = " ".join(f"{p[g][t].value():4.0f}" for t in T)
    print(f"{g:6s}{row}")
```

### Reading the result

The table shows the output of each unit in each hour. The cheap coal unit runs throughout and carries most of the load. As demand climbs towards the peak, the gas unit is started **once** (starting it twice would pay its $800 start-up cost twice) and kept on for more than its minimum up-time.

First, the status line. It reads `GapLimit` although we asked for `gapRel=0` and the printed gap is 0.00%. In PuLP 4.3.1, whenever CBC reports "Optimal (within gap tolerance)", PuLP maps it to `GapLimit`. With a zero gap the schedule is optimal; the label is only telling you how CBC phrased its stopping message. Section 7.4 gives a robust way to test for success.

The peaker's pattern looks odd at first: it appears for single hours at its 10 MW minimum. The **reserve** rule explains it. In those hours, the units already on do not offer 110% of demand (for example 300 + 200 = 500 MW of capacity against a requirement of 1.1 × 460 = 506 MW at the peak), so another unit must be online, and an online unit must produce at least its minimum. The peaker is the cheapest way to provide that reserve for one hour. Explaining "strange" results through the constraints like this is a large part of writing up optimization results. Unit commitment is a core model in power-systems research; real versions add network constraints, renewables with uncertainty (H06's scenarios) and storage (an inventory balance like M01's).

@example H09 | hard | Cutting Paper Rolls: Column Generation | cutting stock, master problem and pricing problem, using duals to generate columns | `add_column` with constraint coefficients, `.pi`, iterative LP solves, final integer solve

### The problem

A paper mill cuts large rolls 100 cm wide into narrower rolls to satisfy orders:

| Width (cm) | 45 | 36 | 31 | 14 |
|---|---|---|---|---|
| Rolls ordered | 97 | 610 | 395 | 211 |

A **cutting pattern** says how many rolls of each width are cut from one big roll (e.g. two 36 cm and one 14 cm, wasting 14 cm). Minimize the number of big rolls used.

### Why column generation

The natural model has one variable per pattern ("how many times do we use pattern $j$?"), but the number of possible patterns explodes for realistic widths. **Column generation** starts with a few simple patterns and repeatedly asks: *is there a pattern that would improve the current LP?* The answer comes from a small knapsack problem whose values are the master LP's shadow prices.

```model
master (LP) | \min \sum_j x_j   s.t.  \sum_j a_{ij} x_j \ge d_i  (dual \pi_i),   x_j \ge 0
pricing | \max \sum_i \pi_i a_i   s.t.  \sum_i w_i a_i \le 100,   a_i \in \mathbb{Z}_{\ge 0}
rule | add the new pattern if  \sum_i \pi_i a_i > 1  ## negative reduced cost: 1 - \pi \cdot a < 0
```

### The code, line by line

```pulp
import math
import pulp

W = 100
width = [45, 36, 31, 14]
dem = [97, 610, 395, 211]
I = range(len(width))

master = pulp.LpProblem("CuttingStock", pulp.LpMinimize)
cols, patterns = [], []
start = [[W // width[i] if k == i else 0 for k in I]  #> Initial patterns: only one width per roll, as many as fit (`//` is integer division).
         for i in I]
for j, pat in enumerate(start):
    x = master.add_variable(f"pat{j}", lowBound=0)
    cols.append(x)
    patterns.append(pat)
master += pulp.lpSum(cols)
dcon = []  #> Keep the demand constraint objects: we need their duals and we attach new columns to them.
for i in I:
    rolls = pulp.lpSum(pat[i] * x
                       for pat, x in zip(patterns, cols))
    dcon.append(master.addConstraint(rolls >= dem[i],
                                     f"dem_{i}"))

while True:
    master.solve(pulp.COIN_CMD(msg=False))  #> Solve the restricted master LP.
    pi = [c.pi for c in dcon]  #> Shadow prices: value of one more roll of each width.
    price = pulp.LpProblem("Pricing", pulp.LpMaximize)
    a = price.add_variable_dicts("a", I, 0, cat="Integer")
    price += pulp.lpSum(pi[i] * a[i] for i in I)
    price += pulp.lpSum(width[i] * a[i] for i in I) <= W
    price.solve(pulp.COIN_CMD(msg=False))
    if pulp.value(price.objective) <= 1 + 1e-9:  #> No pattern has negative reduced cost: the LP is optimal.
        break
    new = [round(a[i].value()) for i in I]
    coef = {dcon[i]: new[i] for i in I if new[i]}  #> The new column's entries: constraint object → coefficient.
    x = master.add_column(f"pat{len(cols)}", lowBound=0,  #> Add the pattern as a column with objective coefficient 1.
                          obj=1.0, coefficients=coef)
    cols.append(x)
    patterns.append(new)

lp_bound = pulp.value(master.objective)
lb = math.ceil(lp_bound)  #> Rolls are whole, so round the LP bound up.
print(f"patterns: {len(cols)} | LP bound {lp_bound:.2f}"
      f" -> at least {lb} rolls")
for x in cols:
    x.cat = "Integer"  #> Turn the final master into an integer program over the generated patterns.
master.solve(pulp.COIN_CMD(msg=False))
best = round(pulp.value(master.objective))
print("integer solution:", best, "rolls")
for x, pat in zip(cols, patterns):
    if x.value() > .5:
        cut = " + ".join(f"{n}x{width[i]}"
                         for i, n in enumerate(pat) if n)
        print(f"  {x.value():4.0f} rolls cut as {cut}")
```

### Reading the result

The loop stops when the pricing problem can find no pattern worth more than one roll, which proves that the master LP is optimal over **all** possible patterns, even though we generated only a handful. Here only six patterns are needed. Rounding the LP bound (452.25) up shows that at least 453 rolls are necessary, and the integer solve over the generated patterns uses exactly 453, so this plan is **provably optimal**. (Strictly, that last step is a heuristic: proving integer optimality needs branch-and-price. For cutting stock, the gap is almost always at most one roll.) Column generation powers crew scheduling, vehicle routing and many large research models.

:::warn Duals and solver sign conventions
This master problem is a **minimization** with `>=` constraints, for which both CBC and HiGHS report positive shadow prices in PuLP 4.3.1. If you adapt the code to a maximization master, check the sign of `pi` first (see E10).
:::

@example H10 | hard | Engineering a Large Model: p-Median on 120 Locations | scale, sparse formulations, time limits and gaps, warm starts, reading solver statistics, saving models | `timeLimit`, `gapRel`, `LpSolveStats` fields, `setInitialValue`, `writeLP`, `toJson`

### The problem

A national NGO wants to place **8 regional hubs** among **120** village locations (coordinates generated with a fixed random seed), so that the total demand-weighted distance from every village to its nearest hub is minimized. This is the **p-median problem**, the same model used by the hospital-location paper in R01. With 120 × 120 assignment variables it is large enough that *how* you build and solve it starts to matter.

### What changes at scale

1. **Build expressions with `lpSum` and generators**, never with `+=` inside a Python loop over terms (which is quadratic in the number of terms).
2. **Prune obviously useless variables**: a village will never be assigned to a hub that is far away if many closer candidates exist. Keeping only the 25 nearest candidates per village shrinks the model by about 80%. (This is a heuristic restriction; check that it doesn't change the answer on smaller instances.)
3. **Set limits**: a time limit and a relative gap so the solver returns a good, certified solution in bounded time.
4. **Warm-start** from a quick heuristic.
5. **Read the statistics**: status, gap, best bound, time and nodes, which belong in any research paper's computational results table.

### The code, line by line

```pulp
import math, random, time
import pulp

random.seed(42)  #> Fixed seed: anyone re-running gets the same instance (essential for reproducible research).
n, P_HUBS, KNN = 120, 8, 25
pts = [(random.uniform(0, 100), random.uniform(0, 100))
       for _ in range(n)]
w = [random.randint(1, 10) for _ in range(n)]  #> Village demand weights.
N = range(n)
d = [[math.dist(pts[i], pts[j]) for j in N] for i in N]
cand = {i: sorted(N, key=lambda j: d[i][j])[:KNN]  #> For each village, keep only its 25 nearest candidate hubs (including itself).
        for i in N}
arcs = [(i, j) for i in N for j in cand[i]]

t0 = time.time()
m = pulp.LpProblem("pMedian", pulp.LpMinimize)
y = m.add_variable_dicts("hub", N, cat="Binary")
x = m.add_variable_dicts("asg", arcs, 0, 1)  #> Assignments can be continuous: with binary hubs, an optimal solution assigns each village wholly to its nearest open hub.
m += pulp.lpSum(w[i] * d[i][j] * x[i, j] for i, j in arcs)
for i in N:
    m += pulp.lpSum(x[i, j] for j in cand[i]) == 1
for i, j in arcs:
    m += x[i, j] <= y[j]
m += pulp.lpSum(y.values()) == P_HUBS
nv, nc = m.numVariables(), m.numConstraints()  #> `numVariables()` and `numConstraints()` report model size.
print(f"built {nv} variables, {nc} constraints"
      f" in {time.time() - t0:.1f}s")

def total(H):  #> Weighted distance if hubs `H` are open.
    return sum(w[i] * min(d[i][h] for h in H) for i in N)
hubs = [max(N, key=lambda j: w[j])]  #> Greedy warm start: begin with the heaviest village…
while len(hubs) < P_HUBS:  #> …then repeatedly add the hub that most reduces total weighted distance.
    rest = [j for j in N if j not in hubs]
    hubs.append(min(rest, key=lambda j: total(hubs + [j])))
print(f"greedy heuristic: {total(hubs):,.1f}")
for j in N:
    y[j].setInitialValue(1 if j in hubs else 0)

solver = pulp.COIN_CMD(msg=False, timeLimit=60,  #> Stop after 60 s or when within 0.5% of optimal, whichever comes first.
                       gapRel=0.005, warmStart=True)
stats = m.solve(solver)
print("status    :", stats.status_str,
      "| has solution:", stats.has_solution)
print(f"objective : {stats.objective:,.1f}")
print(f"best bound: {stats.best_bound:,.1f}")  #> The solver's proven lower bound (minimization).
obj, bb = stats.objective, stats.best_bound
gap = (obj - bb) / obj  #> Relative gap, computed by hand.
print(f"gap       : {gap:.3%} | time {stats.time:.1f}s")
open_ = sorted(j for j in N if y[j].value() > .5)
print("hubs      :", open_)
m.writeLP("pmedian.lp")  #> Save the model in LP format (readable text) for inspection or for another solver.
m.toJson("pmedian.json")  #> Save the full model as JSON; reload later with `pulp.LpProblem.fromJson`.
```

### Reading the result

The output reports the model size, the greedy heuristic's value, and then the statistics you would put in a computational-results table: status, objective, best bound, gap and time. Pruning to 25 candidates per village keeps the model at about 3,000 variables instead of 14,500, and the solver finishes in well under a second.

The status reads `GapLimit`, not `Optimal`. In PuLP 4, the status records **why the solver stopped**: here, because the gap fell below the requested `gapRel`. The printed gap is in fact 0%, so this solution is optimal for the pruned model. Had the solver hit the 60-second limit, the status would be `TimeLimit`, and `has_solution` would tell you whether a feasible plan was available, with the gap giving a worst-case distance from optimality. PuLP 4 is stricter than older versions, which often reported `Optimal` after a time-limited run. When you need a proven optimum, pass `gapRel=0` and confirm that `stats.gap_rel` is zero, as H08 does.

:::stuck When a model is too slow
Work through this list in order: (1) check the gap: maybe the solution is already good enough; (2) tighten big-Ms and add valid inequalities (Section 9.4); (3) break symmetry; (4) shrink the model (pruning, aggregation); (5) give a warm start; (6) try another solver (`pulp.HiGHS`); (7) decompose (H01's loop, H09's column generation). Chapter 9 explains each step.
:::
