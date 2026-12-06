@example M01 | medium | Six Months in a Garment Factory: Production and Inventory Over Time | multi-period planning, inventory balance, overtime | time-indexed variable dicts, linking constraints across periods

### The problem

A garment factory in Gazipur plans production of one shirt style for the next six months. Demand (units) is:

| Month | Jan | Feb | Mar | Apr | May | Jun |
|---|---|---|---|---|---|---|
| Demand | 1,800 | 2,200 | 2,600 | 3,200 | 2,400 | 2,000 |

Regular-time production can make up to **2,400 units a month at $12 each**. Overtime can add up to **600 units a month at $16 each**. Shirts made in one month can be stored and sold later at a holding cost of **$1.50 per unit per month** (charged on end-of-month stock). The factory starts January with **200 units** in stock and must finish June with at least **300 units**. Demand must always be met on time. Find the cheapest plan.

### The model on paper

The heart of every multi-period model is the **inventory balance** (flow conservation over time): what you had, plus what you make, minus what you sell, equals what you keep.

```model
variables | R_t, O_t, I_t \ge 0  ## regular units, overtime units, end stock in month t
minimize | \sum_t (12R_t + 16O_t + 1.5I_t)
subject to | I_{t-1} + R_t + O_t - d_t = I_t   \forall t  ## balance; I_0 = 200
 | R_t \le 2400,  O_t \le 600   \forall t  ## capacities
 | I_{Jun} \ge 300  ## closing stock
```

### The code, line by line

```pulp
import pulp

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
demand = dict(zip(months, [1800, 2200, 2600,  #> `zip` pairs each month with its demand; `dict` turns the pairs into a lookup table.
                           3200, 2400, 2000]))
REG_CAP, OT_CAP = 2400, 600
REG_C, OT_C, HOLD_C = 12, 16, 1.5
START, END_MIN = 200, 300

prob = pulp.LpProblem("Garments", pulp.LpMinimize)
R = prob.add_variable_dicts("reg", months, 0, REG_CAP)  #> Positional arguments: name, indices, lowBound, upBound. Capacities become variable bounds, which solvers handle more efficiently than constraints.
O = prob.add_variable_dicts("ot", months, 0, OT_CAP)
I = prob.add_variable_dicts("inv", months, 0)  #> End-of-month inventory; never negative, so demand is always met.

prob += pulp.lpSum(REG_C*R[t] + OT_C*O[t] + HOLD_C*I[t]
                   for t in months)
for k, t in enumerate(months):  #> `enumerate` gives the position `k`, so we can find the previous month.
    before = START if k == 0 else I[months[k-1]]  #> January starts from the fixed opening stock (a number); later months start from last month's inventory variable.
    prob += (before + R[t] + O[t] - demand[t] == I[t],
             f"balance_{t}")
prob += I["Jun"] >= END_MIN, "closing_stock"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, f"| cost ${stats.objective:,.0f}")
print("month  regular  overtime  stock")
for t in months:
    print(f"{t:5s} {R[t].value():8.0f} {O[t].value():9.0f}"
          f" {I[t].value():6.0f}")
```

### Reading the result

The plan **builds inventory ahead of the April peak**. April demand (3,200) exceeds even regular plus overtime capacity (3,000), so stock must be carried into April, and May's regular capacity is no help because it comes too late. The solver compares two ways of producing for a future month: regular time earlier plus holding ($12 + $1.50 for each month waited) versus overtime in the month itself ($16).

- Regular time in February or March for April costs $15 or $13.50, cheaper than overtime, so February–May regular capacity is used to the full.
- Regular time in **January** for April would cost 12 + 3 × 1.50 = $16.50, more than April overtime, so January runs below capacity (it makes exactly its own demand) and April uses all 600 overtime units instead.

Reading a plan this way (what trade-off is the solver exploiting?) is how you check a model's logic and how you explain results in a report.

:::tip Indexing the previous period
Two clean options exist: use `enumerate` as above, or index periods by integers `t = 0..T-1` and write `I[t-1]` with a special case for `t = 0`. Avoid building names like `"inv_" + str(t-1)` and looking variables up by string.
:::

@example M02 | medium | Where to Open Warehouses: Capacitated Facility Location | fixed costs with binary variables, linking (big-M) constraints | binary and continuous variables together, `lpSum` over pairs, cost breakdown with `pulp.value`

### The problem

An e-commerce company may open warehouses at up to five candidate sites to serve eight customer zones. Opening a site has a fixed monthly cost and gives a capacity. Shipping costs $0.04 per unit per km. Each zone's demand must be met, possibly from several warehouses. Which sites should open, and how should zones be served, to minimize fixed plus transport cost?

Locations are given as (x, y) coordinates in km; distance is straight-line (Euclidean).

### The model on paper

```model
variables | y_w \in \{0,1\}  ## open warehouse w?
 | x_{wc} \ge 0  ## units shipped from w to zone c
minimize | \sum_w f_w y_w + \sum_{w,c} 0.04 \cdot dist_{wc} \cdot x_{wc}
subject to | \sum_w x_{wc} = d_c   \forall c  ## meet demand
 | \sum_c x_{wc} \le K_w y_w   \forall w  ## capacity only if open
 | x_{wc} \le d_c y_w   \forall w, c  ## tighter link (helps the solver)
```

The constraint $\sum_c x_{wc} \le K_w y_w$ is the classic **linking constraint**: if $y_w = 0$, nothing can leave warehouse $w$; if $y_w = 1$, up to its capacity can. The extra constraints $x_{wc} \le d_c y_w$ are logically redundant but make the LP relaxation much tighter, which speeds up branch-and-bound (Section 9.4).

### The code, line by line

```pulp
import math
import pulp

sites = {  #> site: (x, y, fixed cost $/month, capacity units/month).
    "W1": (10, 40, 9000, 900), "W2": (45, 70, 7000, 700),
    "W3": (60, 20, 8000, 1100), "W4": (85, 55, 6500, 600),
    "W5": (30, 10, 7500, 800),
}
zones = {  #> zone: (x, y, demand units/month).
    "C1": (5, 30, 180), "C2": (20, 60, 220),
    "C3": (40, 45, 160), "C4": (55, 85, 140),
    "C5": (70, 35, 260), "C6": (90, 75, 120),
    "C7": (65, 5, 200), "C8": (25, 20, 170),
}
dist = {(w, c): math.dist(sites[w][:2], zones[c][:2])  #> `math.dist` gives Euclidean distance; `[:2]` takes the coordinates from each tuple.
        for w in sites for c in zones}
RATE = 0.04  #> $ per unit per km.

prob = pulp.LpProblem("CFLP", pulp.LpMinimize)
y = prob.add_variable_dicts("open", sites, cat="Binary")
x = prob.add_variable_dict("ship", (sites, zones), 0)  #> Flat dict keyed by `(w, c)`.

fixed = pulp.lpSum(sites[w][2] * y[w] for w in sites)  #> Keep cost components as named expressions so we can report them separately afterwards.
trans = pulp.lpSum(RATE * dist[k] * x[k] for k in x)
prob += fixed + trans

for c in zones:
    prob += (pulp.lpSum(x[w, c] for w in sites)
             == zones[c][2], f"demand_{c}")
for w in sites:
    prob += (pulp.lpSum(x[w, c] for c in zones)
             <= sites[w][3] * y[w], f"cap_{w}")  #> Linking: capacity × open-flag.
    for c in zones:
        prob += x[w, c] <= zones[c][2] * y[w]  #> Strong linking; names are optional, PuLP will generate `_C1`, `_C2`, …

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str)
print("open:", [w for w in sites if y[w].value() > 0.5])
fx, tr = pulp.value(fixed), pulp.value(trans)  #> Evaluate the two stored cost expressions at the solution.
print(f"fixed ${fx:,.0f} + transport ${tr:,.0f}"
      f" = ${stats.objective:,.0f}")
for (w, c), v in x.items():
    if v.value() > 1e-6:
        print(f"  {w} -> {c}: {v.value():.0f}")
```

### Reading the result

Total demand is 1,450 units, so the cheapest single warehouse cannot serve everyone; at least two sites must open. The solver balances fixed costs (fewer, larger sites) against transport costs (more sites closer to customers). Printing the fixed and transport components separately is valuable in reports: it shows *why* a solution looks the way it does, and it is the basis for sensitivity questions such as "what if fuel prices double?". Re-run with `RATE = 0.08` and watch the number of open sites rise.

:::tip Single sourcing
If each zone must be served by exactly one warehouse, make the assignment binary: `a[w, c]` with `cat="Binary"`, `lpSum(a[w, c] for w in sites) == 1`, and flows `x[w, c] = demand[c] * a[w, c]`. Hard problem H05 does this.
:::

@example M03 | medium | Ambulance Stations: Set Covering and Maximal Covering | covering constraints, two related models, data from a coverage matrix | building sets from data, `lpSum` over filtered sets, re-using one script for two models

### The problem

A city health department has divided the city into ten neighbourhoods and identified six possible ambulance station sites. An ambulance at a site can reach some neighbourhoods within the 8-minute response standard. The table below shows which neighbourhoods each site covers, and the population (thousands) of each neighbourhood.

| Site | Neighbourhoods reachable within 8 minutes |
|---|---|
| S1 | N1, N2, N3 |
| S2 | N2, N4, N5 |
| S3 | N3, N6, N7 |
| S4 | N5, N8, N9 |
| S5 | N7, N9, N10 |
| S6 | N1, N4, N6, N8 |

Populations (thousands): N1 12, N2 18, N3 9, N4 15, N5 22, N6 11, N7 7, N8 16, N9 20, N10 8.

**(a)** What is the smallest number of stations that covers every neighbourhood? **(b)** The budget allows only **two** stations. Which two cover the most people?

### The models on paper

```model
(a) set cover | \min \sum_s y_s   s.t.  \sum_{s \in S(n)} y_s \ge 1   \forall n
(b) max cover | \max \sum_n p_n z_n   s.t.  z_n \le \sum_{s \in S(n)} y_s,   \sum_s y_s = 2
 | y_s, z_n \in \{0,1\}  ## S(n) = sites that reach neighbourhood n
```

In (b), $z_n$ can be 1 ("covered") only if at least one chosen site reaches $n$. The solver wants $z_n = 1$ because it earns population, so the inequality is enough.

### The code, line by line

```pulp
import pulp

reach = {"S1": ["N1", "N2", "N3"],  #> site: list of neighbourhoods reached within 8 minutes.
         "S2": ["N2", "N4", "N5"],
         "S3": ["N3", "N6", "N7"],
         "S4": ["N5", "N8", "N9"],
         "S5": ["N7", "N9", "N10"],
         "S6": ["N1", "N4", "N6", "N8"]}
pop = {"N1": 12, "N2": 18, "N3": 9, "N4": 15, "N5": 22,
       "N6": 11, "N7": 7, "N8": 16, "N9": 20, "N10": 8}
covers = {n: [s for s in reach if n in reach[s]]  #> Invert the data: for each neighbourhood, the list of sites that reach it, $S(n)$.
          for n in pop}

# (a) minimum number of stations covering everyone
A = pulp.LpProblem("SetCover", pulp.LpMinimize)
y = A.add_variable_dicts("y", reach, cat="Binary")
A += pulp.lpSum(y.values())  #> Count of stations opened.
for n in pop:
    A += (pulp.lpSum(y[s] for s in covers[n]) >= 1,  #> At least one chosen site must reach `n`.
          f"cov_{n}")
A.solve(pulp.COIN_CMD(msg=False))  #> We don't need the returned statistics here, so we don't store them.
print("(a) stations:",
      [s for s in reach if y[s].value() > .5])

# (b) best two stations by population covered
B = pulp.LpProblem("MaxCover", pulp.LpMaximize)
yb = B.add_variable_dicts("y", reach, cat="Binary")  #> A **new** problem needs its **own** variables. In PuLP 4 a variable belongs to exactly one problem.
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
```

### Reading the result

Part (a) shows that **four** stations are needed to meet the 8-minute standard everywhere. Part (b) shows what a tighter budget costs: two well-chosen stations protect 97,000 of the 138,000 residents (70%). Health-service researchers usually present both, together with a curve of "population covered versus number of stations" obtained by re-solving (b) for 1, 2, 3, … stations. That curve is a standard figure in facility-location papers, and producing it is a three-line loop around model (b).

:::warn A variable belongs to one problem
In PuLP 4, using a variable created by problem `A` inside problem `B` raises `PulpError: Expression is bound to a different model`. Create a fresh set of variables for every problem, as model (b) does with `yb`.
:::

@example M04 | medium | The Fastest Route: Shortest Path as a Network-Flow LP | flow conservation, node–arc formulation | arc dictionaries keyed by `(i, j)`, building in/out sums, following the solution

### The problem

A courier must travel from depot **A** to customer **F** through a road network. The travel times (minutes) on one-way road segments are:

| Arc | A→B | A→C | B→C | B→D | C→E | D→E | D→F | E→F | C→D |
|---|---|---|---|---|---|---|---|---|---|
| Minutes | 7 | 9 | 3 | 12 | 11 | 2 | 15 | 6 | 8 |

Find the fastest route from A to F. (A specialised algorithm such as Dijkstra's would also work, but the LP formulation is the building block for many richer routing and network models.)

### The model on paper

Send one unit of "flow" from A to F. For every node, flow out minus flow in equals +1 at the source, −1 at the sink, and 0 elsewhere.

```model
variables | x_{ij} \ge 0  ## 1 if arc (i, j) is on the path
minimize | \sum_{(i,j)} t_{ij} x_{ij}
subject to | \sum_j x_{ij} - \sum_j x_{ji} = b_i   \forall i  ## b_A = 1,  b_F = -1, else 0
```

The constraint matrix of this model is totally unimodular, so the LP returns 0/1 values without integer variables.

### The code, line by line

```pulp
import pulp

time = {("A", "B"): 7, ("A", "C"): 9, ("B", "C"): 3,
        ("B", "D"): 12, ("C", "E"): 11, ("D", "E"): 2,
        ("D", "F"): 15, ("E", "F"): 6, ("C", "D"): 8}
nodes = sorted({n for arc in time for n in arc})  #> Collect every node that appears in any arc (a set removes duplicates).
SRC, DST = "A", "F"

prob = pulp.LpProblem("ShortestPath", pulp.LpMinimize)
x = prob.add_variable_dicts("x", time, lowBound=0)  #> Keys are the arc tuples. With tuple keys PuLP builds names like `x_('A',_'B')`; that is harmless.
prob += pulp.lpSum(time[a] * x[a] for a in time)

for n in nodes:
    out_f = pulp.lpSum(x[a] for a in time if a[0] == n)  #> Total flow leaving node `n` (arcs whose tail is `n`).
    in_f = pulp.lpSum(x[a] for a in time if a[1] == n)  #> Total flow entering node `n` (arcs whose head is `n`).
    b = 1 if n == SRC else (-1 if n == DST else 0)
    prob += out_f - in_f == b, f"flow_{n}"

stats = prob.solve(pulp.COIN_CMD(msg=False))
used = {i: j for (i, j) in time if x[i, j].value() > .5}  #> Map each node to its successor on the path.
path, node = [SRC], SRC
while node != DST:  #> Walk from source to sink along used arcs.
    node = used[node]
    path.append(node)
print(" -> ".join(path), "|", stats.objective, "minutes")
```

### Reading the result

The route printed is the fastest one; you can check it by hand against alternatives such as A→C→E→F (26 minutes). The same flow-conservation constraints, with costs, capacities and many sources and sinks, give the transshipment model in M05, the vehicle routing model in H02 and the network-design model in H05.

:::tip Sets of arcs, not matrices
For sparse networks, store arcs in a dictionary keyed by `(i, j)` and create variables only for arcs that exist. A full `n × n` matrix of variables wastes memory and solver time when most pairs are not connected.
:::

@example M05 | medium | Relief Supplies Through Hubs: Minimum-Cost Flow with Capacities | transshipment, arc capacities, supply/demand balance, infeasibility check | variables with per-key upper bounds, `stats.has_solution`

### The problem

After a cyclone, an NGO must move food kits from two warehouses (Dhaka: 500 kits, Chattogram: 400 kits) through two staging hubs (Barishal, Khulna) to three affected areas (Bhola: 350 kits, Patuakhali: 300, Satkhira: 200). Each road link has a cost per kit and a maximum number of kits it can carry today. Warehouses may ship less than they hold. Find the cheapest delivery plan, or report if it is impossible.

| Link | Cost/kit | Capacity |
|---|---|---|
| Dhaka → Barishal | 4 | 400 |
| Dhaka → Khulna | 5 | 300 |
| Chattogram → Barishal | 6 | 300 |
| Chattogram → Khulna | 8 | 200 |
| Barishal → Bhola | 2 | 400 |
| Barishal → Patuakhali | 3 | 250 |
| Khulna → Patuakhali | 4 | 150 |
| Khulna → Satkhira | 2 | 250 |
| Barishal → Satkhira | 7 | 100 |

### The model on paper

```model
variables | 0 \le x_{ij} \le u_{ij}  ## kits on link (i, j), capped by capacity
minimize | \sum c_{ij} x_{ij}
subject to | out_i - in_i \le s_i   ## warehouses: ship at most their stock
 | out_i - in_i = 0   ## hubs: everything that arrives leaves
 | in_i - out_i = d_i   ## areas: receive their demand
```

### The code, line by line

```pulp
import pulp

links = {  #> (from, to): (cost per kit, capacity).
    ("Dhaka", "Barishal"): (4, 400),
    ("Dhaka", "Khulna"): (5, 300),
    ("Ctg", "Barishal"): (6, 300),  #> "Ctg" is the common abbreviation for Chattogram.
    ("Ctg", "Khulna"): (8, 200),
    ("Barishal", "Bhola"): (2, 400),
    ("Barishal", "Patuakhali"): (3, 250),
    ("Khulna", "Patuakhali"): (4, 150),
    ("Khulna", "Satkhira"): (2, 250),
    ("Barishal", "Satkhira"): (7, 100),
}
supply = {"Dhaka": 500, "Ctg": 400}
hubs = ["Barishal", "Khulna"]
demand = {"Bhola": 350, "Patuakhali": 300, "Satkhira": 200}

prob = pulp.LpProblem("Relief", pulp.LpMinimize)
x = {a: prob.add_variable(f"x_{a[0]}_{a[1]}", 0, cap)  #> A dict comprehension calling `add_variable` lets each variable have its **own** upper bound (the link capacity) and a clean name.
     for a, (cost, cap) in links.items()}
prob += pulp.lpSum(links[a][0] * x[a] for a in links)

def out_(n):  #> Helper: total flow out of node `n`.
    return pulp.lpSum(x[a] for a in links if a[0] == n)
def in_(n):  #> Helper: total flow into node `n`.
    return pulp.lpSum(x[a] for a in links if a[1] == n)

for n, s in supply.items():
    prob += out_(n) <= s, f"supply_{n}"
for h in hubs:
    prob += out_(h) - in_(h) == 0, f"hub_{h}"
for n, d in demand.items():
    prob += in_(n) == d, f"demand_{n}"

stats = prob.solve(pulp.COIN_CMD(msg=False))
if not stats.has_solution:  #> PuLP 4: `has_solution` is False when the solver found no feasible plan (infeasible, unbounded, or stopped early).
    print("No feasible plan:", stats.status_str)
else:
    print(stats.status_str, "| cost:", stats.objective)
    for a, v in x.items():
        if v.value() > 1e-6:
            cap = links[a][1]
            full = v.value() >= cap - 1e-6  #> Flag links used at capacity: these are the bottlenecks.
            tag = " (full)" if full else ""
            print(f"  {a[0]:9s}-> {a[1]:11s}"
                  f"{v.value():5.0f}{tag}")
```

### Reading the result

Look at which links are marked *(full)*: they are the bottlenecks. If the NGO could add capacity anywhere, the shadow prices of the capacity bounds (or a quick re-solve with one link enlarged) say where an extra truck saves the most. Try raising Satkhira's demand to 400: total road capacity into Satkhira is only 350 kits, the model becomes infeasible, and the `has_solution` check prints a clear message instead of a misleading plan.

:::warn Never read values without checking the status
If a model is infeasible, PuLP still lets you call `.value()` on variables, and you get leftover or meaningless numbers. Always test `stats.has_solution` (or `stats.status == pulp.LpSolveStatus.Optimal`) first.
:::

@example M06 | medium | Scheduling Exams Without Clashes: Graph Colouring | assignment with conflicts, "slot used" indicators, symmetry breaking | binary two-index variables, implication constraints, `upBound`-free binaries

### The problem

A department must schedule eight final exams into as few time slots as possible. Two exams that share at least one student cannot be in the same slot. The clashing pairs are:

| | | | |
|---|---|---|---|
| OR – Stats | OR – ML | OR – SCM | Stats – ML |
| Stats – Econ | ML – DB | ML – Sim | SCM – Sim |
| SCM – Ergo | Econ – DB | DB – Sim | Sim – Ergo |

At most five slots are available. What is the minimum number of slots, and which exam goes where?

### The model on paper

This is the **graph colouring** problem: exams are vertices, clashes are edges, slots are colours.

```model
variables | x_{es} \in \{0,1\}  ## exam e in slot s
 | u_s \in \{0,1\}  ## slot s is used
minimize | \sum_s u_s
subject to | \sum_s x_{es} = 1   \forall e  ## every exam gets one slot
 | x_{es} + x_{fs} \le u_s   \forall (e,f) \in clashes,  \forall s  ## no clash; slot must be "on"
 | u_s \ge u_{s+1}   \forall s  ## use slots in order (symmetry breaking)
```

### The code, line by line

```pulp
import pulp

exams = ["OR", "Stats", "ML", "SCM", "Econ",
         "DB", "Sim", "Ergo"]
clash = [("OR", "Stats"), ("OR", "ML"), ("OR", "SCM"),
         ("Stats", "ML"), ("Stats", "Econ"), ("ML", "DB"),
         ("ML", "Sim"), ("SCM", "Sim"), ("SCM", "Ergo"),
         ("Econ", "DB"), ("DB", "Sim"), ("Sim", "Ergo")]
S = range(1, 6)  #> Slots 1..5.

prob = pulp.LpProblem("Exams", pulp.LpMinimize)
x = prob.add_variable_dicts("x", (exams, S), cat="Binary")  #> `x[e][s]`: nested dict, exam first.
u = prob.add_variable_dicts("used", S, cat="Binary")

prob += pulp.lpSum(u[s] for s in S)
for e in exams:
    prob += pulp.lpSum(x[e][s] for s in S) == 1, f"one_{e}"
for (e, f) in clash:
    for s in S:
        prob += x[e][s] + x[f][s] <= u[s]  #> One constraint does two jobs: two clashing exams can't share slot `s`, and any exam in `s` forces `used[s] = 1`.
for e in exams:
    for s in S:
        prob += x[e][s] <= u[s]  #> Needed for exams with no clashes (none here, but keeps the model correct for any data).
for s in S:
    if s + 1 in S:
        prob += u[s] >= u[s + 1]  #> **Symmetry breaking**: slot 2 can be used only if slot 1 is. Without it, many equivalent solutions differ only by slot labels, and the solver wastes time exploring them.

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| slots:", int(stats.objective))
for s in S:
    group = [e for e in exams if x[e][s].value() > .5]
    if group:
        print(f"  slot {s}: {', '.join(group)}")
```

### Reading the result

OR, Stats and ML all clash with each other (they form a **triangle**), so at least three slots are unavoidable; the solver confirms whether three are also enough. Lower bounds from structure like this (cliques) are exactly what branch-and-bound needs, and modern solvers find many of them automatically.

:::tip Why symmetry breaking matters
Without `u[s] >= u[s+1]`, the solution {slot 1, slot 2, slot 3} is "different" from {slot 3, slot 4, slot 5} although it is the same timetable. For larger instances these copies can multiply solve time by orders of magnitude. Ordering constraints that remove copies, without removing any genuinely different solution, are cheap and very effective.
:::

@example M07 | medium | Cost or Carbon? Multi-Objective Optimization | weighted sum, epsilon-constraint, Pareto front | solving in a loop, changing the objective, adding/removing a constraint via `changeRHS`

### The problem

A manufacturer ships 1,000 tonnes a month from a plant to a port. Each tonne can go by **truck** ($40/t, 62 kg CO₂/t, unlimited), **rail** ($46/t, 22 kg CO₂/t, at most 600 t because of wagon availability) or **river barge** ($52/t, 12 kg CO₂/t, at most 300 t because of draft limits). The cheapest mode is the dirtiest, so cost and emissions conflict. Management wants to see the **trade-off** before deciding.

### Two classic methods

- **Weighted sum**: minimize $w \cdot cost + (1-w) \cdot \lambda \cdot CO_2$ for several weights $w$. Simple, but it can only find "convex" trade-off points.
- **Epsilon-constraint**: minimize cost subject to $CO_2 \le \varepsilon$, and sweep $\varepsilon$ from the minimum possible emissions upward. It finds every Pareto-optimal point and is the method most papers use.

We use epsilon-constraint. First we compute the two extreme points (cheapest plan, cleanest plan), then sweep between them.

### The code, line by line

```pulp
import pulp

modes = {"truck": (40, 62), "rail": (46, 22),  #> mode: ($ per tonne, kg CO₂ per tonne).
         "barge": (52, 12)}
prob = pulp.LpProblem("Freight", pulp.LpMinimize)
q = prob.add_variable_dicts("t", modes, lowBound=0)
cost = pulp.lpSum(modes[m][0] * q[m] for m in modes)
co2 = pulp.lpSum(modes[m][1] * q[m] for m in modes) / 1000  #> Dividing an expression by a **number** is fine (it is still linear). Here kg → tonnes.
prob += pulp.lpSum(q.values()) == 1000, "demand"
prob += q["rail"] <= 600, "rail_cap"
prob += q["barge"] <= 300, "barge_cap"
eps = prob.addConstraint(co2 <= 1e9, "co2_cap")  #> `addConstraint` returns the stored constraint object, so we can change its right-hand side later. Starting at 1e9 means "no limit".

def solve(obj):  #> Helper: set the objective, solve, return (cost, CO₂).
    prob.setObjective(obj)  #> Replaces the current objective.
    prob.solve(pulp.COIN_CMD(msg=False))
    return pulp.value(cost), pulp.value(co2)

c_lo, e_hi = solve(cost)  #> Extreme 1: cheapest plan and its emissions.
c_hi, e_lo = solve(co2)  #> Extreme 2: cleanest plan and its cost.
print(f"cheapest: ${c_lo:,.0f}, {e_hi:.1f} t CO2")
print(f"cleanest: ${c_hi:,.0f}, {e_lo:.1f} t CO2")

print(" CO2 cap   cost   truck  rail  barge")
for k in range(6):  #> Six evenly spaced caps between the extremes.
    cap = e_lo + (e_hi - e_lo) * k / 5
    eps.changeRHS(cap)  #> Tighten or loosen the emissions cap in place.
    c, e = solve(cost)
    print(f"{cap:7.1f} {c:7,.0f}  " +
          " ".join(f"{q[m].value():5.0f}" for m in modes))
```

### Reading the result

The two extremes bracket the trade-off: all-truck is cheapest ($40,000, 62 t CO₂), while the cleanest plan uses rail and barge to their limits. Every row in the table is a **Pareto-optimal** plan: you cannot reduce cost without increasing emissions, or vice versa.

The interesting quantity for decision-makers is the slope between rows, the **marginal abatement cost** in dollars per tonne of CO₂ avoided. Moving a tonne from truck to rail costs $6 more and saves 40 kg, that is $150 per tonne of CO₂; moving a tonne from truck to barge costs $12 more and saves 50 kg, that is $240 per tonne. So the solver shifts freight to rail first (moderate caps), and only uses the barge when the cap is tight. The cost column therefore rises slowly at first and faster later: the front is convex, and the slope changes exactly when rail reaches its 600 t limit. Plotting cost against CO₂ for the rows gives the classic Pareto-front figure seen in sustainability papers.

:::key Lexicographic (priority) objectives
If one goal strictly dominates ("minimize cost; among cheapest plans, minimize CO₂"), solve for cost, then add `cost <= best_cost + tolerance` and minimize CO₂. PuLP automates this with `prob.sequentialSolve([obj1, obj2])` (Section 7.6).
:::

@example M08 | medium | Loading Trucks: Bin Packing with a Heuristic Warm-Up | bin packing, upper bound from a heuristic, lower bound, symmetry breaking | heuristic in plain Python + MIP, `setInitialValue`, `warmStart=True`

### The problem

Fourteen pallets must be shipped in identical trucks that each carry at most **100** units of weight. The pallet weights are:

42, 63, 67, 57, 93, 90, 38, 36, 45, 42, 33, 79, 27, 57.

What is the minimum number of trucks, and which pallets go on which truck?

### Strategy

Bin packing is a classic hard integer program. A good research workflow is:

1. compute a **lower bound** by hand: total weight / capacity, rounded up;
2. compute a quick **heuristic** solution (First-Fit Decreasing, FFD) to get an upper bound and to limit the number of trucks in the model;
3. solve the MIP, giving the heuristic solution to the solver as a **warm start**.

```model
variables | x_{ib} \in \{0,1\}  ## pallet i on truck b
 | u_b \in \{0,1\}  ## truck b used
minimize | \sum_b u_b
subject to | \sum_b x_{ib} = 1   \forall i
 | \sum_i w_i x_{ib} \le 100 u_b   \forall b
 | u_b \ge u_{b+1}   ## symmetry breaking
```

### The code, line by line

```pulp
import math
import pulp

w = [42, 63, 67, 57, 93, 90, 38,  #> Pallet weights, indexed 0..13.
     36, 45, 42, 33, 79, 27, 57]
CAP = 100
P = range(len(w))  #> Pallet indices 0..13.

order = sorted(P, key=lambda i: -w[i])  #> First-Fit Decreasing: heaviest pallets first…
ffd = []  #> …each truck is a list of pallet indices.
for i in order:
    for truck in ffd:  #> …put each pallet on the first truck with room…
        if sum(w[j] for j in truck) + w[i] <= CAP:
            truck.append(i)
            break
    else:  #> …`for … else`: runs only if no truck had room, so open a new one.
        ffd.append([i])
LB = math.ceil(sum(w) / CAP)
print("lower bound:", LB, "| FFD trucks:", len(ffd))

B = range(len(ffd))  #> The MIP never needs more trucks than the heuristic used.
prob = pulp.LpProblem("BinPacking", pulp.LpMinimize)
x = prob.add_variable_dicts("x", (P, B), cat="Binary")
u = prob.add_variable_dicts("u", B, cat="Binary")
prob += pulp.lpSum(u.values())
for i in P:
    prob += pulp.lpSum(x[i][b] for b in B) == 1
for b in B:
    load = pulp.lpSum(w[i] * x[i][b] for i in P)
    prob += load <= CAP * u[b]  #> Capacity, and a truck carrying anything must be "used".
    if b > 0:
        prob += u[b - 1] >= u[b]

for b, truck in enumerate(ffd):  #> Warm start: tell the solver the heuristic solution as initial values.
    u[b].setInitialValue(1)
    for i in P:
        x[i][b].setInitialValue(1 if i in truck else 0)

solver = pulp.COIN_CMD(msg=False, warmStart=True)  #> `warmStart=True` makes CBC read the initial values.
stats = prob.solve(solver)
print(stats.status_str, "| trucks:", int(stats.objective))
for b in B:
    load = [w[i] for i in P if x[i][b].value() > .5]
    if load:
        print(f"  truck {b+1}: {load} = {sum(load)}")
```

### Reading the result

The printout first shows the lower bound (8 trucks) and the heuristic's answer (9 trucks). They disagree, so we cannot yet tell whether 9 is optimal; this is exactly when the MIP earns its keep. The solver reports `Optimal` with 9 trucks, which **proves** that 8 is impossible.

You can see why with a little reasoning: seven pallets weigh more than 50, so no two of them can share a truck, and the three heaviest (93, 90, 79) leave room for at most 21 units, less than any other pallet. The remaining four heavy pallets can each take only one or two light ones, and the light pallets do not fit into the leftover gaps. (Had the MIP returned 8, it would have matched the bound and been optimal by that simple argument alone.) Warm starts rarely matter for a 14-pallet instance, but on research-scale instances a good starting solution lets the solver prune much of the search tree immediately and, if you stop it at a time limit, guarantees you get back a solution at least as good as your heuristic.

@example M09 | medium | A Fair Nurse Roster: Min–Max Objectives and Preferences | rostering, rest rules, fairness via min–max, soft preferences | three-index binaries, auxiliary variable for a maximum, weighted objective

### The problem

A ward has six nurses and must staff three shifts each day for a week: **Day** (2 nurses), **Evening** (2 nurses) and **Night** (1 nurse). Rules:

1. a nurse works at most one shift per day and at most **6 shifts** per week;
2. after a night shift, a nurse cannot work the next day's day or evening shift (rest rule);
3. Karim cannot work nights;
4. preferences (soft): Rina asked for Friday off; Mitu asked for Sunday off; Sabbir prefers not to work evenings.

Nights are unpopular, so management wants them shared **as fairly as possible**: minimize the largest number of nights any nurse works. Among the fairest rosters, respect as many preferences as possible.

### Modelling a "maximum" linearly

The function $\max_n nights_n$ is not linear, but minimizing it is easy with an auxiliary variable $z$:

```model
minimize | 100z + \sum (preference violations)  ## fairness first, preferences second
subject to | z \ge \sum_d x_{n,d,N}   \forall n  ## z is at least every nurse's night count
```

Because we minimize $z$, the solver pushes it down until it equals the largest night count. The weight 100 makes fairness more important than any number of preference violations (there are at most 7 + 7 + 6 = 20 preference points to lose, so 100 dominates).

### The code, line by line

```pulp
import pulp

nurses = ["Rina", "Karim", "Mitu", "Sabbir",
          "Lata", "Omar"]
days = ["Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri"]  #> Week starts on Saturday, as in Bangladesh.
shifts = {"D": 2, "E": 2, "N": 1}  #> Shift: nurses required.

prob = pulp.LpProblem("Roster", pulp.LpMinimize)
x = prob.add_variable_dicts("x", (nurses, days, shifts),  #> Three index lists → `x[n][d][s]`.
                            cat="Binary")
z = prob.add_variable("max_nights", lowBound=0)  #> Auxiliary variable for the maximum.

pref = (pulp.lpSum(x["Rina"]["Fri"].values())  #> `.values()` of the inner dict = Rina's three shift variables on Friday.
        + pulp.lpSum(x["Mitu"]["Sun"].values())
        + pulp.lpSum(x["Sabbir"][d]["E"] for d in days))
prob += 100 * z + pref  #> Weighted objective: fairness dominates.

for d in days:
    for s, req in shifts.items():
        prob += (pulp.lpSum(x[n][d][s] for n in nurses)  #> Exact coverage for each shift of each day.
                 == req)
for n in nurses:
    for d in days:
        prob += pulp.lpSum(x[n][d].values()) <= 1  #> At most one shift per day.
    prob += pulp.lpSum(x[n][d][s] for d in days
                       for s in shifts) <= 6
    prob += z >= pulp.lpSum(x[n][d]["N"] for d in days)  #> Links `z` to every nurse's night count.
    for k in range(len(days) - 1):  #> Rest rule between consecutive days of the week.
        today, nxt = days[k], days[k + 1]
        prob += x[n][today]["N"] + x[n][nxt]["D"] <= 1
        prob += x[n][today]["N"] + x[n][nxt]["E"] <= 1
prob += pulp.lpSum(x["Karim"][d]["N"]  #> Forbid Karim's nights with one explicit, named constraint.
                   for d in days) == 0, "karim_no_nights"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| max nights:", z.value(),
      "| preference violations:", pulp.value(pref))
print("        " + "  ".join(days))
for n in nurses:
    row = []
    for d in days:
        s = [s for s in shifts if x[n][d][s].value() > .5]
        row.append(s[0] if s else "-")
    print(f"{n:7s} " + "    ".join(row))
```

### Reading the result

Seven nights shared by five eligible nurses means someone must work at least two, so the best possible maximum is 2, and the solver achieves it **with zero preference violations**: Rina is off on Friday, Mitu on Sunday, and Sabbir never works an evening. The table shows a complete roster with every rule satisfied; the reported number of preference violations is the smallest possible among the fairest rosters. To make fairness and preferences trade off instead of being strictly ranked, lower the weight 100 and re-solve.

:::tip Fixing variables instead of adding constraints
Another way to forbid Karim's nights is to fix those variables at zero: `v.setInitialValue(0)` followed by `v.fixValue()`. `fixValue()` takes no argument; it fixes a variable at its **current value** (set by `setInitialValue` or by a previous solve) by making both bounds equal to it. (In PuLP 4.3.1, `unfixValue()` did not restore the original bounds in our tests, so reset them yourself with `v.bounds(low, up)`; see Section 5.5.) Fixing is handy in loops (fix part of a solution, re-optimize the rest), but for a permanent rule an explicit, named constraint like the one above is clearer. Section 5.5 has the details.
:::

@example M10 | medium | Choosing Research Projects: Logical Rules as Linear Constraints | at most k of n, if–then, mutual exclusion, fixed-charge capacity | binary arithmetic for logic, auxiliary binary for an optional contractor

### The problem

A lab has a budget of **180** (thousand dollars) and **12** researchers for next year. It can choose among eight projects:

| ID | Project | Cost | Benefit | Staff | Type |
|---|---|---|---|---|---|
| P1 | Demand forecasting | 40 | 70 | 3 | ML |
| P2 | Visual quality control | 55 | 90 | 4 | ML |
| P3 | LLM support chatbot | 35 | 60 | 2 | ML |
| P4 | Route optimizer | 30 | 45 | 2 | OR |
| P5 | Data warehouse | 50 | 40 | 3 | infra |
| P6 | Factory digital twin | 60 | 95 | 4 | OR |
| P7 | IoT sensor network | 25 | 30 | 2 | infra |
| P8 | KPI dashboard | 15 | 20 | 1 | infra |

Rules: (1) at most **two** ML projects; (2) the digital twin (P6) requires the sensor network (P7); (3) demand forecasting (P1) requires the data warehouse (P5); (4) the chatbot (P3) and the dashboard (P8) use the same developer, so at most one of them; (5) if the digital twin is chosen, at least one of P1 or P4 must also be chosen to use it; (6) the lab may hire a contracting team for **30** (paid from the budget), which adds **4** staff. Maximize total benefit.

### Logic → linear constraints

With binary $y_i$ (1 = select project $i$) and $h$ (1 = hire contractor):

| Rule in words | Linear constraint |
|---|---|
| at most 2 of {P1, P2, P3} | $y_1 + y_2 + y_3 \le 2$ |
| P6 requires P7 | $y_6 \le y_7$ |
| P1 requires P5 | $y_1 \le y_5$ |
| not both P3 and P8 | $y_3 + y_8 \le 1$ |
| P6 ⇒ (P1 or P4) | $y_6 \le y_1 + y_4$ |
| contractor adds staff, costs money | $\sum s_i y_i \le 12 + 4h$,  $\sum c_i y_i + 30h \le 180$ |

These patterns, and many more, are collected in Chapter 8 and Appendix C.

### The code, line by line

```pulp
import pulp

P = {  #> id: (cost, benefit, staff).
    "P1": (40, 70, 3), "P2": (55, 90, 4),
    "P3": (35, 60, 2), "P4": (30, 45, 2),
    "P5": (50, 40, 3), "P6": (60, 95, 4),
    "P7": (25, 30, 2), "P8": (15, 20, 1),
}
prob = pulp.LpProblem("Portfolio", pulp.LpMaximize)
y = prob.add_variable_dicts("pick", P, cat="Binary")
h = prob.add_variable("contractor", cat="Binary")  #> A single binary decision: hire the contractor or not.

prob += pulp.lpSum(P[i][1] * y[i] for i in P)
prob += (pulp.lpSum(P[i][0] * y[i] for i in P) + 30 * h
         <= 180, "budget")
prob += (pulp.lpSum(P[i][2] * y[i] for i in P)
         <= 12 + 4 * h, "staff")  #> Capacity that can be expanded by a binary decision.
prob += y["P1"] + y["P2"] + y["P3"] <= 2, "max_two_ML"
prob += y["P6"] <= y["P7"], "twin_needs_iot"  #> "A requires B": $y_A \le y_B$.
prob += y["P1"] <= y["P5"], "forecast_needs_dw"
prob += y["P3"] + y["P8"] <= 1, "same_developer"  #> Mutual exclusion.
prob += y["P6"] <= y["P1"] + y["P4"], "twin_has_user"  #> "A requires B or C".

stats = prob.solve(pulp.COIN_CMD(msg=False))
pick = [i for i in P if y[i].value() > .5]
print(stats.status_str, "| benefit:", stats.objective)
hired = h.value() > .5
print("projects:", pick, "| contractor:", hired)
print("budget used:", sum(P[i][0] for i in pick)
      + 30 * round(h.value()),
      "| staff:", sum(P[i][2] for i in pick))
```

### Reading the result

The best portfolio is P2, P4, P6 and P7, with a benefit of 260, using 170 of the budget and all 12 researchers, without the contractor. Read it against each rule to confirm the logic works: only one ML project, the twin (P6) comes with its sensors (P7) and has a user (P4). Whether the contractor is hired depends on whether the projects it enables are worth more than its cost of 30 plus the projects that money could otherwise fund. Questions such as "what is the value of a bigger budget?" are answered by re-solving with `budget` at 190, 200, …; for integer programs, shadow prices from the solver are not reliable for this (E10's warning), so re-solving is the correct method.
