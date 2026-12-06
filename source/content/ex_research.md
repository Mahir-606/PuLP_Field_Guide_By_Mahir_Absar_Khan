:::note How to read this chapter
Each example begins with a **citation box** for a real, recently published study that reports using PuLP. We then state the research problem, summarise what the authors did, and build a compact, runnable reconstruction of their optimization model. Unless a box says the data come from the paper, the data are **synthetic but realistic**, generated in the code with a fixed random seed so that you can reproduce every number. The reconstructions are teaching versions written for this book: they keep each paper's modelling idea but simplify its scale and details. They are not the authors' code. Cite the original papers, not this book's numbers, in your own work.
:::

@example R01 | research | Where Should Children's Hospitals Be? A p-Median Study of Travel Times | p-median location, population-weighted travel time, threshold analysis, comparison with k-means | sparse assignment variables, `numpy`, `scikit-learn`, post-optimization statistics

:::paper
D. Lesniowski and N. Terliesner (2026). "Impact of linear programming-based optimization of pediatric hospital location and quantity on patient travel time in Germany." *BMC Health Services Research*, 26, 150. doi:10.1186/s12913-026-14042-y.
:::

### The research problem

Can reallocating paediatric emergency and inpatient services among **existing** hospital sites shorten children's car travel times, and increase the share of the population within a 40-minute threshold, without changing the number of paediatric hospitals?

### What the authors did

The authors represented patient homes as the centroids of a hexagonal grid (Uber's H3 system), estimated each cell's population from regional density data, and computed car travel times to every hospital with openrouteservice. They then chose $p = 315$ hospitals (the current number) with a **p-median model** solved by PuLP 2.9.0 and CBC, minimizing population-weighted travel time, and compared it with a k-means clustering approach and with the current configuration. The LP-based configuration reduced the population-weighted median travel time from 22.20 to 20.97 minutes and cut the share of children beyond 40 minutes from 9.17% to 5.86%, with the largest gains in rural areas. They also varied $p$ to study hospital quantity.

### Our reconstruction

We build a synthetic "country" of 600 grid cells with a few dense cities and sparse rural areas, 60 existing hospitals (mostly in cities) of which 15 are currently paediatric, and travel time equal to distance at 60 km/h with a road detour factor. We then (1) evaluate the current configuration, (2) solve the p-median model for $p = 15$, and (3) compare with k-means locations snapped to the nearest hospital, using the paper's metrics: population-weighted mean and median travel time and the share of population beyond 40 minutes.

```model
variables | y_j \in \{0,1\}  ## hospital j offers paediatrics
 | 0 \le x_{ij} \le 1  ## cell i is served by hospital j
minimize | \sum_{i,j} pop_i \cdot t_{ij} \cdot x_{ij}
subject to | \sum_j x_{ij} = 1  \forall i,   x_{ij} \le y_j,   \sum_j y_j = p
```

### The code, line by line

```pulp
import numpy as np
import pulp
from sklearn.cluster import KMeans

rng = np.random.default_rng(7)  #> NumPy's modern random generator with a fixed seed.
gx, gy = np.meshgrid(np.arange(30), np.arange(20))  #> A 30 × 20 grid of cells, 7 km apart.
cells = np.c_[gx.ravel(), gy.ravel()] * 7.0  #> Cell centroids in km (600 rows × 2 columns).
cities = np.array([[40, 30], [150, 100],  #> Four city centres (km).
                   [170, 25], [60, 115]])
dmin = np.min(np.linalg.norm(cells[:, None] - cities[None],
                             axis=2), axis=1)  #> Distance from each cell to its nearest city (broadcasting).
pop = 200 + 9000 * np.exp(-dmin / 18)  #> Dense near cities, sparse in rural areas.

near_city = rng.choice(len(cities), 48)
urban = cities[near_city] + rng.normal(0, 12, (48, 2))  #> 60 existing hospitals: 48 clustered near cities…
rural = rng.uniform([0, 0], [203, 133], (12, 2))  #> …and 12 scattered in rural areas.
hosp = np.vstack([urban, rural])
H, C = range(len(hosp)), range(len(cells))
diff = cells[:, None] - hosp[None]  #> Pairwise differences, shape (600, 60, 2).
gap_km = np.linalg.norm(diff, axis=2)
tt = 1.3 * gap_km  #> Travel time (min) = road distance at 60 km/h = 1.3 × straight-line km.
current = list(rng.choice(48, 15, replace=False))  #> Today's 15 paediatric hospitals: all in cities.

def report(name, sites):  #> The paper's metrics for a given set of sites.
    t = tt[:, sites].min(axis=1)  #> Each cell uses its nearest paediatric hospital.
    order = np.argsort(t)
    cum = np.cumsum(pop[order]) / pop.sum()
    median = t[order][np.searchsorted(cum, 0.5)]  #> Population-weighted median travel time.
    mean = np.average(t, weights=pop)
    over = pop[t > 40].sum() / pop.sum()
    print(f"{name:9s} mean {mean:5.1f}  median"
          f" {median:5.1f}  >40 min {over:6.2%}")

P, KNN = 15, 20
cand = {i: list(np.argsort(tt[i])[:KNN]) for i in C}  #> Prune: each cell may only use its 20 nearest hospitals.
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

km = KMeans(P, n_init=10, random_state=0).fit(  #> The paper's comparison method: population-weighted k-means…
    cells, sample_weight=pop)
km_sites = sorted({  #> …with each centre snapped to the nearest hospital.
    int(np.argmin(np.linalg.norm(hosp - c, axis=1)))
    for c in km.cluster_centers_})

print("solver:", stats.status_str,
      f"gap {stats.gap_rel:.2%}")
report("current", current)
report("p-median", lp_sites)
report("k-means", km_sites)
```

### Reading the result

The three lines reproduce the paper's comparison in miniature. Relocating paediatric services with the p-median model lowers the population-weighted mean travel time and sharply reduces the share of people beyond 40 minutes, because it moves some services from crowded cities (where several hospitals overlap) to rural hospitals that currently leave large areas uncovered. k-means also improves on the status quo, but its mean and median travel times are worse than the p-median solution's, because it minimizes squared straight-line distance to arbitrary points rather than travel time to existing sites. On the 40-minute share, k-means is marginally better in our synthetic instance. That is a useful reminder that **an optimization model optimizes exactly what you write in the objective**: the p-median model minimizes average travel time, not the share beyond a threshold. The paper reports the same kind of nuance: overall the LP model was better, but in predominantly rural areas k-means achieved a lower share beyond 40 minutes. If the threshold is the policy goal, model it directly (see the tip below). (Snapping can also merge two k-means centres onto one hospital, leaving fewer than $p$ sites.)

:::tip Adapting this to your research
Replace the grid with real census or H3 cells, the travel-time matrix with output from a routing engine (OSRM, openrouteservice, Google), and loop over $p$ to draw a "travel time versus number of facilities" curve. For a **coverage** objective (maximize population within 40 minutes), switch to the maximal covering model of M03.
:::

@example R02 | research | Rostering an Emergency Unit: Reproducing a Published Nurse-Scheduling ILP | exact reproduction from published data, model statistics, extension with fairness | three-index binaries, `numVariables`, `numConstraints`, adding an extension and comparing

:::paper
Y. Tohu, F. Tahir, A. Saidi, I. Dau, A. S. Ekshan, F. Elliyin and D. Wungguli (2026). "Nurse Scheduling Model Strategy in Emergency Unit Using Integer Linear Programming." *Journal of Innovative and Creativity (JOECY)*, 6(2), 35217–35220.
:::

### The research problem

Toto Hospital in Gorontalo, Indonesia, schedules 25 emergency-unit nurses over 30 days. Every day must have at least **8 nurses on the morning shift, 6 on the afternoon shift and 4 on the night shift**, and a nurse who works a night shift must not work the next day's morning or afternoon shift. Can an integer program produce a valid roster that also gives nurses as many days off as possible?

### What the authors did

The authors defined binary variables $X_{ijk}$ for nurse $i$, day $j$ and shift $k \in$ {morning, afternoon, night, off}, required exactly one assignment per nurse per day, imposed the coverage minimums and the rest rule, and minimized the total number of working shifts (cost 1 for each working shift, 0 for a day off). They implemented the model in Python 3.10 with **PuLP 2.7.0 and CBC**, with 3,000 binary variables, and report an optimal objective of **540 working shifts** (exactly the 18 required per day × 30 days), found in 0.34 seconds. They list fairness and consecutive-night limits as possible extensions.

### Our reproduction

This paper publishes all the data needed, so we can **reproduce** its main result exactly and then implement one of the suggested extensions: balancing workload so that no nurse works far more than others.

```model
variables | X_{ijk} \in \{0,1\}  ## nurse i, day j, shift k (k = 3 is "off")
minimize | \sum_{i,j} \sum_{k=0}^{2} X_{ijk}  ## working shifts
subject to | \sum_k X_{ijk} = 1   \forall i, j
 | \sum_i X_{ij0} \ge 8,  \sum_i X_{ij1} \ge 6,  \sum_i X_{ij2} \ge 4   \forall j
 | X_{i,j-1,2} + X_{ij0} \le 1,   X_{i,j-1,2} + X_{ij1} \le 1   \forall i, j \ge 2
extension | W_{min} \le \sum_{j,k<3} X_{ijk} \le W_{max}   \forall i  ## balanced workload
```

### The code, line by line

```pulp
import pulp

NURSES, DAYS = range(25), range(30)
SHIFTS = range(4)  #> 0 morning, 1 afternoon, 2 night, 3 off: the paper's coding.
COST = [1, 1, 1, 0]
NEED = {0: 8, 1: 6, 2: 4}

def build(balance=None):  #> Builds the paper's model; `balance=(lo, hi)` adds the workload extension.
    m = pulp.LpProblem("NurseER", pulp.LpMinimize)
    X = m.add_variable_dicts("X", (NURSES, DAYS, SHIFTS),
                             cat="Binary")
    m += pulp.lpSum(COST[k] * X[i][j][k] for i in NURSES
                    for j in DAYS for k in SHIFTS)
    for i in NURSES:
        for j in DAYS:
            m += pulp.lpSum(X[i][j].values()) == 1  #> One assignment (possibly "off") per nurse per day.
            if j > 0:  #> Rest rule: no morning or afternoon after a night.
                m += X[i][j - 1][2] + X[i][j][0] <= 1
                m += X[i][j - 1][2] + X[i][j][1] <= 1
    for j in DAYS:
        for k, req in NEED.items():
            m += (pulp.lpSum(X[i][j][k] for i in NURSES)
                  >= req)
    if balance:
        lo, hi = balance
        for i in NURSES:
            work = pulp.lpSum(X[i][j][k] for j in DAYS
                              for k in range(3))
            m += work >= lo
            m += work <= hi
    return m, X

m, X = build()
s = m.solve(pulp.COIN_CMD(msg=False))
print(f"variables {m.numVariables()}, constraints "
      f"{m.numConstraints()}")
print("paper model:", s.status_str, "| shifts:",
      s.objective, f"| {s.time:.2f}s")
def workdays(X, i):  #> Days nurse `i` works (shifts 0–2).
    return sum(X[i][j][k].value() for j in DAYS
               for k in range(3))
work = [workdays(X, i) for i in NURSES]
print("  days per nurse: min", min(work), "max", max(work))

m2, X2 = build(balance=(21, 22))  #> 540 shifts / 25 nurses = 21.6, so 21 or 22 each is the fairest possible.
s2 = m2.solve(pulp.COIN_CMD(msg=False))
work2 = [workdays(X2, i) for i in NURSES]
print("balanced   :", s2.status_str, "| shifts:",
      s2.objective, "| min", min(work2), "max", max(work2))
```

### Reading the result

The reproduction matches the paper's headline result: an optimal objective of **540 working shifts**, with exactly 3,000 binary variables. Our constraint count differs from the 1,910 reported in the paper, because the count depends on exactly how the rest rule and coverage constraints are written; such small reporting differences are common, and reproducing the objective value is the meaningful check.

The paper's model does not control how the 540 shifts are spread across nurses, and the first run shows how extreme this can be: in our solution one nurse works on **1** day and another on all **30**. Any solution with 540 shifts is equally optimal to the solver, so it has no reason to prefer a fair one. The balanced version shows the extension is free: the same 540 shifts can be spread so that every nurse works 21 or 22 days, with no increase in the objective. Showing that a fairness rule costs nothing (or quantifying what it costs) is a typical, publishable extension of an applied scheduling model.

@example R03 | research | Rationing Vaccines Fairly Over Time: A Dynamic Allocation LP | time-discounted utility, category quotas, daily supply, network-flow structure | sparse variables over feasible (agent, category, day) triples, integrality of the LP

:::paper
A. Ganesh, P. Nimbhorkar, P. Ghosal and V. Prakash HV (2023). "Fair Healthcare Rationing to Maximize Dynamic Utilities." arXiv:2303.11053.
:::

### The research problem

Scarce healthcare resources such as vaccines arrive day by day and are reserved for **categories** (for example, hospitals or priority groups) with daily quotas. People belong to one or more categories, have different priorities, and are not available every day. Vaccinating someone earlier is worth more than vaccinating them later. How should doses be allocated to maximize total (time-discounted, priority-weighted) utility while respecting supply, quotas and availability?

### What the authors did

The authors model utility as $\alpha_i \delta^{k-1}$ for vaccinating agent $i$ on day $k$, where $\alpha_i$ is a priority factor and $\delta \in (0,1)$ a discount factor. They formulate the offline problem as a linear program (and a network flow) with variables $x_{ijk}$ (agent $i$, category $j$, day $k$), constraints for daily supply, daily category quotas and at most one dose per agent, and give online algorithms with approximation guarantees. Their simulations used vaccination data from 24 hospitals in Chennai, 10,000 agents, 30 days, three age groups and $\delta = 0.95$; LPs and ILPs were solved with **CBC through PuLP 2.6**.

### Our reconstruction

A smaller synthetic instance with 600 agents in three age groups, 5 hospitals whose 5-km clusters define the categories, 14 days, random availability, and the paper's priority setting $(0.1, 0.5, 0.9)$ with $\delta = 0.95$. We create variables only for **feasible** triples (an agent can use a category only if eligible, and only on days they are available), which keeps the model small.

```model
maximize | \sum_{(i,j,k) \in F} \alpha_i \delta^{k-1} x_{ijk}
subject to | \sum_{i,j} x_{ijk} \le s_k   \forall k  ## daily supply
 | \sum_i x_{ijk} \le q_{jk}   \forall j, k  ## daily category quota
 | \sum_{j,k} x_{ijk} \le 1   \forall i  ## one dose per person
 | 0 \le x_{ijk} \le 1
```

### The code, line by line

```pulp
import collections
import numpy as np
import pulp

rng = np.random.default_rng(1)
A, J, K = 600, 5, 14  #> Agents, categories (hospital clusters), days.
alpha_by_age = {"18-45": 0.1, "45-60": 0.5, "60+": 0.9}
age = rng.choice(list(alpha_by_age), A, p=[.5, .3, .2])
alpha = [alpha_by_age[a] for a in age]  #> A plain list of floats.
DELTA = 0.95
home = rng.integers(0, J, A)  #> Each agent picks a hospital…
elig = {i: {home[i], (home[i] + 1) % J} for i in range(A)}  #> …and is eligible for its cluster (here: that hospital and a neighbour).
avail = rng.random((A, K)) < 0.6  #> Each agent is available on about 60% of days.
supply = rng.integers(25, 45, K).tolist()  #> Doses arriving each day. `.tolist()` converts NumPy integers to Python ints, which PuLP 4 requires on a constraint's right-hand side.
QUOTA = 10  #> Each category may use at most 10 doses a day.

F = [(i, j, k) for i in range(A) for j in elig[i]  #> Feasible triples only.
     for k in range(K) if avail[i, k]]
m = pulp.LpProblem("Rationing", pulp.LpMaximize)
x = m.add_variable_dicts("x", F, 0, 1)  #> Continuous between 0 and 1, as in the paper's LP.
m += pulp.lpSum(alpha[i] * DELTA ** k * x[i, j, k]  #> `DELTA ** k` with days counted from 0 equals the paper's $\delta^{k-1}$ with days from 1.
                for i, j, k in F)
by_day = collections.defaultdict(list)  #> Group variables once, instead of scanning `F` inside every constraint.
by_cat_day = collections.defaultdict(list)
by_agent = collections.defaultdict(list)
for t in F:
    i, j, k = t
    by_day[k].append(x[t])
    by_cat_day[j, k].append(x[t])
    by_agent[i].append(x[t])
for k in range(K):
    m += pulp.lpSum(by_day[k]) <= supply[k], f"supply_{k}"
for (j, k), vs in by_cat_day.items():
    m += pulp.lpSum(vs) <= QUOTA, f"quota_{j}_{k}"
for i, vs in by_agent.items():
    m += pulp.lpSum(vs) <= 1, f"once_{i}"

s = m.solve(pulp.COIN_CMD(msg=False))
vals = np.array([x[t].value() for t in F])
print(s.status_str, f"| {len(F)} variables",
      f"| utility {s.objective:.2f}")
frac = (vals > 1e-6) & (vals < 1 - 1e-6)  #> Which LP values are strictly between 0 and 1?
print("fractional values:", int(frac.sum()))
day_of = {i: k for (i, j, k), v in zip(F, vals) if v > .5}
for g in alpha_by_age:
    members = [i for i in range(A) if age[i] == g]
    done = [day_of[i] for i in members if i in day_of]
    share = len(done) / len(members)
    print(f"  {g:6s} vaccinated {share:6.1%}"
          f"  mean day {np.mean(done):4.1f}")
```

### Reading the result

The LP solution contains **no fractional values**, even though the variables were continuous. This is the network-flow structure the paper exploits: supply, quota and one-dose constraints form a flow network, whose LPs have integral optimal solutions. Coverage and timing by age group show the effect of priorities: the 60+ group, with the highest $\alpha$, is vaccinated at a higher rate and earlier, while discounting makes the solver vaccinate everyone it can as early as possible. Changing the priority factors to the paper's alternative setting $(0.96, 0.97, 0.99)$ makes groups almost equal and shows how sensitive the allocation is to this policy parameter.

:::tip Efficient constraint building
The reconstruction builds its index lists **once** with `defaultdict(list)`. Writing `lpSum(x[t] for t in F if t[2] == k)` inside the day loop would scan all of `F` for every day; with hundreds of thousands of triples, that difference turns a minute-long build into a second.
:::

@example R04 | research | Allocating COVID-19 Vaccines with AHP and Integer Programming | multi-criteria weights from pairwise comparisons, priority-weighted IP, day-by-day rolling solves | `numpy` eigenvectors, AHP consistency ratio, re-solving with updated data

:::paper
H. F. C. Culaste, N. J. D. Torres, Z. P. T. Lachica, H. G. P. Lorono, R. F. Inguillo, M. A. E. Mata and R. A. Namoco (2023). "A decision support system for the optimal allocation and distribution of COVID-19 vaccines using analytic hierarchy process (AHP) and integer programming (IP) model." *Frontiers in Applied Mathematics and Statistics*, 9, 1140434. doi:10.3389/fams.2023.1140434.
:::

### The research problem

During a vaccination rollout in the Philippines, local governments had to decide how many residents of each community (barangay) to schedule at each vaccination station on each day, with limited station capacity and vaccine supply. Communities should be prioritised by active cases, population density and distance to stations. How can such priorities be combined and turned into an optimal daily schedule?

### What the authors did

The authors built a decision support system with a Python back end using **PuLP**. The **Analytic Hierarchy Process (AHP)** turns pairwise judgements ("cases are moderately more important than density") into criterion weights, checks their consistency (consistency ratio ≤ 10%), and combines each community's normalised scores into priority weights $w_{ij}$. An integer program then maximizes the priority-weighted number of people vaccinated, subject to station capacities, community targets and supply. The model runs **iteratively**: after each day's solve, the allocated doses are deducted and the next day is solved. Their example had 10 communities, 4 stations and a 2-day rollout for 3,825 people.

### Our reconstruction

Synthetic data in the ranges reported by the paper (densities 271–735 per km², 5–113 active cases), four stations with daily capacities, a cases-favouring AHP judgement matrix, and the same rolling day-by-day logic.

### The code, line by line

```pulp
import numpy as np
import pulp

rng = np.random.default_rng(3)
comms = [f"B{i}" for i in range(1, 11)]
stations = {"VS_A": 350, "VS_B": 500,
            "VS_C": 800, "VS_D": 450}  #> Daily station capacities (VS A and VS C as in the paper).
cases = rng.integers(5, 114, 10)
density = rng.integers(271, 736, 10)
target = rng.integers(250, 500, 10).tolist()  #> People to vaccinate in each community, as Python ints (PuLP 4 rejects NumPy integers on right-hand sides).
dist = rng.uniform(1, 12, (10, 4))  #> km from community to station.

judg = np.array([[1, 3, 5],  #> AHP pairwise judgements on Saaty's 1–9 scale: cases vs density vs distance.
                 [1/3, 1, 3],
                 [1/5, 1/3, 1]])
vals, vecs = np.linalg.eig(judg)  #> The AHP weights are the principal eigenvector of the judgement matrix.
k = np.argmax(vals.real)
wts = np.abs(vecs[:, k].real); wts /= wts.sum()
CI = (vals[k].real - 3) / 2  #> Consistency index (λmax − n)/(n − 1)…
CR = CI / 0.58  #> …divided by the random index for n = 3 gives the consistency ratio.
print("criterion weights:", wts.round(3),
      f"| CR = {CR:.3f}")

def norm(v): return v / v.sum()
score = (wts[0] * norm(cases)[:, None]  #> Priority of community i at station j: cases and density per community, inverse distance per pair.
         + wts[1] * norm(density)[:, None]
         + wts[2] * norm(1 / dist))
remaining = dict(zip(comms, target))
supply = int(sum(target))
for day in (1, 2):  #> Rolling horizon: solve day 1, deduct, solve day 2.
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
        remaining[c] -= round(done[c])  #> Deduct today's vaccinations before tomorrow's solve.
    supply -= round(sum(done.values()))
    first = [c for c in comms if done[c] >= 1]
    n_done = sum(done.values())
    print(f"day {day}: {n_done:.0f} vaccinated;"
          f" communities served: {', '.join(first)}")
left = {c: r for c, r in remaining.items() if r}
print("left for later:", left)
```

### Reading the result

The consistency ratio is well below 0.10, so the judgement matrix is acceptably consistent by Saaty's rule. Total station capacity (2,100 per day) is less than the total target, so two days are needed, and the priority weights decide who goes first: day 1 favours communities with many active cases and high density, while low-priority communities wait for day 2. This reproduces the paper's qualitative finding that lower-ranked communities are scheduled on later days under a given preset. Changing the judgement matrix (for example, making distance most important) changes the ranking and hence the schedule; a DSS lets officials explore exactly these presets.

@example R05 | research | Production, Inventory and Distribution with a Carbon Price | multi-site, multi-period MILP; integer vehicles; service level via safety stock; CO₂ cost; sensitivity analysis | integer and binary variables together, z-scores with `statistics.NormalDist`, a sensitivity loop

:::paper
N. Jemal, I. Raies, A. Sellami, Z. Hajej and K. Diaz (2026). "A Hybrid Genetic Algorithm for Sustainable Multi-Site Logistics: Integrating Production, Inventory, and Distribution Planning with Proactive CO₂ Emission Forecasting." *Sustainability*, 18(2), 671. doi:10.3390/su18020671.
:::

### The research problem

A manufacturer with several production sites must plan, period by period, how much to produce, how much to store, and how to deliver to customers with a limited vehicle fleet, while accounting for the monetary cost of CO₂ emissions. How should the plan look, and how sensitive are cost, service level and emissions to vehicle capacity?

### What the authors did

The paper combines a tactical **MILP solved with PuLP and CBC** (production, inventory, deliveries, shortages, number of vehicles, a vehicle-activation flag and site–customer assignment) with a genetic algorithm for operational vehicle routing. The MILP minimizes production, holding, shortage, vehicle and transport costs plus an emissions cost (emission factor × distance × quantity × carbon price). It includes a service-level requirement converted to a deterministic safety-stock form with a z-score on normally distributed demand. The case study has 2 sites, 30 customers and 24 periods, with vehicles of 800 units (at most 2 per site per period), a 180-second CBC time limit and random seed 42; the sensitivity analysis varies vehicle capacity.

### Our reconstruction

Two sites, eight customers and six periods with normally distributed demand (seed 42); the tactical MILP only (no genetic algorithm); and the paper's sensitivity experiment on vehicle capacity (700, 800 and 1,200 units).

### The code, line by line

```pulp
import math
from statistics import NormalDist
import numpy as np
import pulp

rng = np.random.default_rng(42)  #> Seed 42, as in the paper.
S, C, T = ["S1", "S2"], range(8), range(6)
site_xy = {"S1": (20, 30), "S2": (75, 60)}
cust_xy = rng.uniform(0, 100, (8, 2))
mu = rng.integers(300, 420, 8)  #> Mean demand per customer and period.
sigma = 0.15 * mu
dem = np.maximum(0, rng.normal(mu, sigma, (6, 8))).round()  #> Demand realisations, period × customer.
z = NormalDist().inv_cdf(0.90)  #> z-score for a 90% service level (≈ 1.28).
safety = {c: z * sigma[c] for c in C}  #> Safety stock each customer's supply must cover on top of demand.
dist = {(s, c): math.dist(site_xy[s], cust_xy[c])
        for s in S for c in C}
PMIN, PMAX = 300, 2000
PROD_C, HOLD_C, SHORT_C = 5, 0.5, 40  #> $ per unit produced, held, short.
VEH_C, KM_C = 150, 0.02  #> $ per vehicle used; $ per unit-km.
EF, CO2_PRICE = 0.00009, 85  #> t CO₂ per unit-km and $ per t CO₂ (illustrative values).

def solve(vcap):
    m = pulp.LpProblem("SustainableSC", pulp.LpMinimize)
    P = m.add_variable_dicts("prod", (S, T), PMIN, PMAX)
    I = m.add_variable_dicts("stock", (S, T), 0)
    D = m.add_variable_dicts("deliv", (S, C, T), 0)
    U = m.add_variable_dicts("short", (C, T), 0)
    V = m.add_variable_dicts("veh", (S, T), 0, 2,
                             cat="Integer")  #> Number of vehicles per site and period: integer, at most 2.
    cost = pulp.lpSum(PROD_C * P[s][t] + HOLD_C * I[s][t]
                      + VEH_C * V[s][t]
                      for s in S for t in T)
    rate = KM_C + EF * CO2_PRICE  #> Transport cost and carbon cost both scale with unit-km.
    ship = pulp.lpSum(rate * dist[s, c] * D[s][c][t]
                      for s in S for c in C for t in T)
    short = pulp.lpSum(U[c][t] for c in C for t in T)  #> Total shortage over all customers and periods.
    m += cost + ship + SHORT_C * short
    for s in S:
        for t in T:
            prev = I[s][t - 1] if t > 0 else 0
            out = pulp.lpSum(D[s][c][t] for c in C)
            m += prev + P[s][t] - out == I[s][t]
            m += out <= vcap * V[s][t]  #> Deliveries limited by vehicle capacity × vehicles used.
    for c in C:
        for t in T:
            got = pulp.lpSum(D[s][c][t] for s in S)
            m += got + U[c][t] >= dem[t, c] + safety[c]  #> Demand plus safety stock, or record a shortage.
    st = m.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
    need = sum(dem[t, c] + safety[c] for c in C for t in T)
    short_qty = sum(U[c][t].value() for c in C for t in T)
    service = 1 - short_qty / need
    co2 = sum(EF * dist[s, c] * D[s][c][t].value()
              for s in S for c in C for t in T)
    return st.objective, service, co2

for vcap in (700, 800, 1200):
    obj, srv, co2 = solve(vcap)
    print(f"vehicle capacity {vcap:5d}: cost ${obj:9,.0f}"
          f"  service {srv:6.2%}  CO2 {co2:6.1f} t")
```

### Reading the result

The sensitivity table mirrors the paper's experiment. With 700-unit vehicles, the two-vehicle limit per site caps what can leave each site, so the plan accepts shortages: service drops to about 80% and penalty costs dominate. At 800 units service rises above 90%, and at 1,200 units all demand plus safety stock is delivered and cost falls by more than half. Like the paper, we find a sharp service-level threshold as vehicle capacity grows.

Emissions behave differently from the paper's flat profile. In our tactical model, CO₂ is proportional to unit-kilometres, so it **rises** as more freight is delivered; when capacity is scarce, the plan also serves nearby customers first, which lowers emissions per unit. The paper's customers were largely served at every capacity, so the delivered volume, and with it the emissions, barely changed. Explaining such differences in terms of model structure is a normal part of comparing a reconstruction with a published study. A routing layer, like the paper's genetic algorithm, is needed to capture how vehicle loading affects the distance actually driven.

@example R06 | research | Planning Biscuit Production in Nepal: Reproducing a Factory ILP | batch-integer production planning, yields, demand in kg, LP relaxation vs ILP | exact published coefficients, comparing relaxed and integer solutions

:::paper
S. Chaudhary and S. R. Giri (2024). "Enhancing production efficiency through integer linear programming-based production planning." *Journal of Engineering Issues and Solutions*, 3(1), 63–75. doi:10.3126/joeis.v3i1.63469.
:::

### The research problem

Shree Pashupati Biscuit Industries, a biscuit manufacturer in Nepal, produces five biscuits in whole **batches** of 350 kg of dough. Baking and handling losses mean that each batch yields a different final weight per product. How many batches of each product should be made each month to meet demand at minimum cost, within machine and labour time?

### What the authors did

The authors formulated an integer linear program with one integer variable per product (batches per month), cost per batch equal to cost per kg times the final batch weight, demand constraints in kg (output must cover demand), and machine-time and labour-time constraints for several production sections. They implemented it in Python with **PuLP**. Their optimal plan was $x = (5, 58, 20, 21, 92)$ batches, with a monthly cost of about Rs 7.53 million and about 8,242 minutes of machine time, well within the 24,960 minutes available.

### Our reproduction

The paper publishes the cost coefficients, batch yields, demands and machine times, so we reproduce the core model **with the paper's data**. The per-section labour times are not reproduced here (the paper treats the time limits as soft constraints and reports they are not binding), so we include the machine-time constraint and check the time used afterwards. We also solve the LP relaxation, to measure what the integer batch requirement costs.

### The code, line by line

```pulp
import pulp

products = ["MilkPuff", "CheeseCracker", "Marie",
            "Twist", "Soaltee"]
cost = [41557.69, 40458.99, 35380.22, 40936.47, 37024.96]  #> Rs per batch (paper's objective coefficients).
yield_kg = [296.84, 299.70, 276.41, 310.12, 330.58]  #> Final baked weight per 350 kg batch.
demand = [1368, 17280, 5400, 6480, 30240]  #> Monthly demand in kg.
minutes = [40, 50, 45, 39.29, 37.14]  #> Machine minutes per batch.
MACHINE = 24960  #> 16 h/day × 26 days × 60 min.
R = range(len(products))

def plan(cat):
    m = pulp.LpProblem("Biscuits", pulp.LpMinimize)
    x = m.add_variable_dicts("batches", R, 0, cat=cat)
    m += pulp.lpSum(cost[r] * x[r] for r in R)
    for r in R:
        m += yield_kg[r] * x[r] >= demand[r], f"demand_{r}"  #> Output in kg must cover demand.
    m += (pulp.lpSum(minutes[r] * x[r] for r in R)
          <= MACHINE, "machine")
    m.solve(pulp.COIN_CMD(msg=False))
    xs = [x[r].value() for r in R]
    return xs, pulp.value(m.objective)

xi, zi = plan("Integer")
xl, zl = plan("Continuous")
for r in R:
    print(f"{products[r]:14s} ILP {xi[r]:4.0f}"
          f"   LP {xl[r]:7.2f}")
print(f"ILP cost  Rs {zi:,.2f}")
print(f"LP cost   Rs {zl:,.2f}")
print(f"integer premium Rs {zi - zl:,.0f}")
used = sum(minutes[r] * xi[r] for r in R)
print(f"machine time {used:,.0f} of {MACHINE:,} minutes")
```

### Reading the result

The integer solution reproduces the paper exactly: **5, 58, 20, 21 and 92 batches**, a cost of Rs 7,527,976 and about 8,242 machine minutes. Because each product's demand constraint involves only its own variable, the optimal batch count is simply demand divided by yield, rounded up; the ILP confirms this and would remain correct if shared constraints (labour, machine time) became binding.

The LP relaxation shows the cost of producing in whole batches. Our computation gives an integer premium of about Rs 70,000 per month. The paper reports a larger difference (Rs 474,705) between its relaxed and integer models; that figure may come from a different relaxation or additional constraints that are not fully specified in the text. Recomputing such numbers from published data, and stating clearly where you could and could not reproduce them, is good research practice.

@example R07 | research | Defence Investment Portfolios as a Set-Union Knapsack | set-union knapsack, options that require all their projects, multi-year budgets, solver comparison | linking constraints with `len(...)`, mandatory items, timing CBC vs HiGHS

:::paper
C. C. N. Kuhn, G. Calbert, I. Garanovich and T. Weir (2023). "Integer linear programming supporting portfolio design." arXiv:2303.14364.
:::

### The research problem

Australia's Department of Defence must choose an investment portfolio. Capabilities are delivered by **options**, and each option needs a set of **projects**. Projects are shared between options, so a project's cost is paid once even if several chosen options use it. Budgets apply year by year, and some baseline projects are mandatory. Which options and projects should be funded?

### What the authors did

The authors formalised the problem as a **set-union knapsack problem** (SUKP), linearised it as an ILP and implemented it in **PuLP** as the optimisation engine of the NITRO portfolio-selection tool developed by the Defence Science and Technology Group. Their key linking constraint states that an option can be selected only if all of its projects are selected, written in PuLP as `lpSum(project_vars) >= option_var * len(projects)`. They compared open-source solvers with the commercial Gurobi solver on portfolio instances.

### Our reconstruction

A synthetic portfolio with 40 projects (multi-year costs) and 30 options (each needing 2–5 projects and delivering a capability value), a 4-year budget profile, and three mandatory baseline projects. We solve it with CBC and HiGHS and report the times, mirroring the paper's solver comparison on a small scale.

```model
variables | y_p \in \{0,1\}  ## fund project p
 | z_o \in \{0,1\}  ## deliver option o
maximize | \sum_o v_o z_o
subject to | \sum_{p \in S_o} y_p \ge |S_o| \cdot z_o   \forall o  ## option needs all its projects
 | \sum_p c_{pt} y_p \le B_t   \forall t  ## yearly budgets (projects paid once)
 | y_p = 1   \forall p \in baseline
```

### The code, line by line

```pulp
import numpy as np
import pulp

rng = np.random.default_rng(11)
NP, NO, YEARS = 40, 30, range(4)
cost = rng.integers(5, 40, (NP, 4)).tolist()  #> Cost of each project in each of 4 years ($M).
needs = {o: sorted(rng.choice(NP, rng.integers(2, 6),  #> The set $S_o$ of projects option `o` requires.
                              replace=False).tolist())
         for o in range(NO)}
value = rng.integers(10, 100, NO).tolist()
budget = [250, 250, 230, 230]
baseline = [0, 1, 2]

def solve(solver):
    m = pulp.LpProblem("SUKP", pulp.LpMaximize)
    y = m.add_variable_dicts("proj", range(NP),
                             cat="Binary")
    z = m.add_variable_dicts("opt", range(NO),
                             cat="Binary")
    m += pulp.lpSum(value[o] * z[o] for o in range(NO))
    for o, S in needs.items():
        m += pulp.lpSum(y[p] for p in S) >= len(S) * z[o]  #> The paper's linking constraint.
    for t in YEARS:
        m += pulp.lpSum(cost[p][t] * y[p]
                        for p in range(NP)) <= budget[t]
    for p in baseline:
        m += y[p] == 1, f"baseline_{p}"
    st = m.solve(solver)
    opts = [o for o in range(NO) if z[o].value() > .5]
    projs = [p for p in range(NP) if y[p].value() > .5]
    return st, opts, projs

for name, solver in [("CBC", pulp.COIN_CMD(msg=False)),
                     ("HiGHS", pulp.HiGHS(msg=False))]:
    st, opts, projs = solve(solver)
    print(f"{name:5s}: value {st.objective:5.0f}  options "
          f"{len(opts):2d}  projects {len(projs):2d}"
          f"  time {st.time:.2f}s")
shared = sum(1 for p in projs
             if sum(p in needs[o] for o in opts) > 1)  #> How many funded projects serve more than one option.
print("projects shared by several chosen options:", shared)
```

### Reading the result

Both solvers find the same optimal portfolio value (the specific options may differ if there are ties), and the run times let you compare them on this instance. The count of shared projects shows why the set-union structure matters: a plain knapsack over options would charge shared projects several times and undervalue options that reuse existing projects. The paper also discusses how the aggregated linking constraint (one constraint per option) compares with the disaggregated form $z_o \le y_p$ for every $p \in S_o$; the disaggregated form has a tighter LP relaxation and is often faster, which you can test by swapping the constraint and timing both versions.

@example R08 | research | Energy-Aware LLM Serving: Assigning Queries to Models | fitting energy models with least squares, normalised multi-objective, binary assignment, trade-off sweep | `numpy.linalg.lstsq`, R², binary assignment with coverage constraints, sweeping a weight

:::paper
G. Wilkins, S. Keshav and R. Mortier (2024). "Offline Energy-Optimal LLM Serving: Workload-Based Energy Models for LLM Inference on Heterogeneous Systems." arXiv:2407.04014.
:::

### The research problem

Large language models of different sizes differ in both energy use and output quality. Given a workload of queries, each with known input and output token counts, which model should serve each query to balance energy consumption against accuracy?

### What the authors did

The authors profiled seven LLMs (Falcon, Llama-2, Mistral and Mixtral variants) on NVIDIA A100 GPUs and fitted, for each model $K$, an energy model $e_K = \alpha_{K,0}\tau_{in} + \alpha_{K,1}\tau_{out} + \alpha_{K,2}\tau_{in}\tau_{out}$ by ordinary least squares ($R^2$ between 0.96 and 0.99). Accuracy was modelled from Hugging Face leaderboard averages. They then formulated an offline scheduling problem that minimizes $\sum [\zeta \hat e_K - (1-\zeta)\hat a_K]$ over assignments of queries to models, with normalised energy $\hat e$ and accuracy $\hat a$, a trade-off parameter $\zeta$, and constraints that every query is served by exactly one model and every model receives some queries. Using **PuLP 2.8.0**, they encoded the workload with binary variables indicating which model processes each query.

### Our reconstruction

We (1) simulate profiling measurements for three model sizes and fit the energy models with least squares, reporting $R^2$; (2) build the binary assignment model for 300 queries; and (3) sweep $\zeta$ to trace the energy–accuracy trade-off. The profiling data and accuracy scores are **synthetic**, chosen only to have realistic relative sizes.

### The code, line by line

```pulp
import numpy as np
import pulp

rng = np.random.default_rng(5)
models = {"small-7B": (0.02, 0.30, 4e-5, 0.52),  #> True (synthetic) energy coefficients α0, α1, α2 and an accuracy score per model.
          "mid-13B": (0.04, 0.55, 7e-5, 0.58),
          "large-70B": (0.18, 2.40, 30e-5, 0.67)}

fit = {}
for k, (a0, a1, a2, _) in models.items():  #> Step 1: simulate 200 profiling runs per model and fit the energy model.
    tin = rng.integers(20, 1000, 200)
    tout = rng.integers(20, 600, 200)
    X = np.c_[tin, tout, tin * tout]  #> Design matrix with the paper's three terms (no intercept).
    e = X @ [a0, a1, a2] * rng.normal(1, 0.05, 200)  #> "Measured" energy (J) with 5% noise.
    coef, *_ = np.linalg.lstsq(X, e, rcond=None)  #> Ordinary least squares.
    ss_res = ((e - X @ coef) ** 2).sum()  #> R² = 1 − residual / total sum of squares.
    r2 = 1 - ss_res / ((e - e.mean()) ** 2).sum()
    fit[k] = coef
    print(f"{k:9s} R^2 = {r2:.3f}")

Q = range(300)  #> Step 2: a workload of 300 queries.
tin = rng.integers(20, 1000, 300)
tout = rng.integers(20, 600, 300)
feat = {q: [tin[q], tout[q], tin[q] * tout[q]] for q in Q}
E = {(q, k): float(fit[k] @ feat[q])  #> Predicted energy of query `q` on model `k` (as a Python float).
     for q in Q for k in models}
Acc = {(q, k): models[k][3] * (tin[q] + tout[q])  #> The paper's accuracy term: score × tokens.
       for q in Q for k in models}
eh = {key: v / max(E.values()) for key, v in E.items()}  #> Normalise both terms to [0, 1], as in the paper.
ah = {key: v / max(Acc.values()) for key, v in Acc.items()}

def assign(zeta):
    m = pulp.LpProblem("LLMServing", pulp.LpMinimize)
    x = m.add_variable_dicts("x", E, cat="Binary")  #> `x[q, k] = 1` if model `k` serves query `q`.
    m += pulp.lpSum((zeta * eh[key] - (1 - zeta) * ah[key])
                    * x[key] for key in E)
    for q in Q:
        m += pulp.lpSum(x[q, k] for k in models) == 1  #> Every query served exactly once.
    for k in models:
        m += pulp.lpSum(x[q, k] for q in Q) >= 1  #> Every model gets some queries (the paper's Eq. 3).
    m.solve(pulp.COIN_CMD(msg=False))
    xv = {key: x[key].value() for key in E}  #> Read all values once.
    used = {k: sum(xv[q, k] for q in Q) for k in models}
    energy = sum(E[key] * xv[key] for key in E) / 1000
    tokens = sum(tin[q] + tout[q] for q in Q)
    acc = sum(Acc[key] * xv[key] for key in E) / tokens
    return used, energy, acc

print(" zeta  energy(kJ)  accuracy  queries per model")
for zeta in [0.0, 0.25, 0.5, 0.75, 1.0]:  #> Step 3: sweep the trade-off parameter.
    used, energy, acc = assign(zeta)
    split = "/".join(f"{used[k]:.0f}" for k in models)
    print(f" {zeta:4.2f} {energy:10.1f} {acc:9.3f}"
          f"   {split}")
```

### Reading the result

The fitted models recover the simulated coefficients with $R^2$ close to the paper's range. In the sweep, $\zeta = 0$ cares only about accuracy and sends 298 of 300 queries to the largest model (the "every model gets some queries" rule forces one query to each of the others); $\zeta = 1$ cares only about energy and sends almost everything to the smallest model. In between, queries shift step by step from large to mid-size to small models: at $\zeta = 0.25$ the mid-size model serves most of the workload and energy falls by about 75% for a modest loss of accuracy; at $\zeta = 0.5$ the small model takes two-thirds of the queries. The table traces the energy–accuracy frontier the paper plots: the first steps away from the largest model save a lot of energy for little accuracy, and later steps save little. Because this formulation has no capacity constraints, it decomposes query by query; adding GPU throughput or latency limits (for example, the paper's workload shares $\gamma_K$) couples the queries and makes the integer program genuinely necessary.

:::tip From research idea to PuLP
This example shows a common research pattern: **estimate** parameters from data (here, energy models), **optimize** decisions with those estimates, and **sweep** a policy parameter to present a trade-off curve. Keep the estimation and optimization code separate, as here, so that either part can be swapped out (for example, replacing the linear energy model with a neural network's predictions).
:::

@example R09 | research | Checking LLM-Generated Optimization Models: Execution Accuracy with PuLP | natural-language-to-model synthesis, intermediate representations, automatic evaluation | building PuLP models from data structures, comparing optimal values

:::paper
G. P. Ramani and S. Karande (2023). "Synthesis of Mathematical Programs from Natural Language Specifications." arXiv:2304.03287.
:::

### The research problem

Can a language model read a word problem ("A store sells rafts and kayaks…") and produce a correct mathematical program? And how should such generated models be evaluated automatically?

### What the authors did

Using the NL4OPT dataset of linear-programming word problems, the authors trained and prompted models (CodeT5, Codex and ChatGPT) to generate model **declarations**: an intermediate representation listing variables, the objective and constraints. To measure **execution accuracy**, both the predicted and the ground-truth declarations are converted into Python programs that build and solve the model with **PuLP**, and the optimal objective values are compared for an exact match. Their worked example asks how many rafts and kayaks a store should stock given floor space, a budget and a minimum share of rafts. They report execution accuracy of 0.73 for a fine-tuned CodeT5 model, against 0.41 for zero-shot ChatGPT and 0.36 for Codex.

### Our reconstruction

We define a small JSON-like declaration format, write a function that turns any declaration into a PuLP model, and evaluate several "predicted" declarations of the paper's rafts-and-kayaks problem against the ground truth, including typical LLM mistakes (a flipped inequality, a wrong coefficient, a dropped constraint). The predictions are hand-written for illustration, not real model outputs.

**The word problem (paraphrased from the paper).** Each raft takes 10 sq ft and each kayak 12 sq ft of a 400 sq ft space. The budget is $10,000; a raft costs $200 and a kayak $250. At least 55% of items must be rafts. Profit is $45 per raft and $55 per kayak. How many of each should be stocked to maximize profit?

### The code, line by line

```pulp
import pulp

gold = {  #> Ground-truth declaration: a plain Python dict, easy to produce from an LLM's JSON output.
    "sense": "max", "vars": ["rafts", "kayaks"],
    "objective": {"rafts": 45, "kayaks": 55},
    "constraints": [
        ({"rafts": 10, "kayaks": 12}, "<=", 400),
        ({"rafts": 200, "kayaks": 250}, "<=", 10000),
        ({"rafts": 0.45, "kayaks": -0.55}, ">=", 0),  #> "Rafts ≥ 55% of all items": r ≥ 0.55(r + k), i.e. 0.45r − 0.55k ≥ 0.
    ],
}

def solve_decl(decl):  #> Turn any declaration into a PuLP model and return its optimal value (or None).
    sense = pulp.LpMaximize if decl["sense"] == "max" \
        else pulp.LpMinimize
    m = pulp.LpProblem("decl", sense)
    v = m.add_variable_dicts("v", decl["vars"], 0,
                             cat="Integer")
    def expr(coefs):  #> Linear expression from a {name: coefficient} dict.
        return pulp.lpSum(c * v[n]
                          for n, c in coefs.items())
    m += expr(decl["objective"])
    for coefs, op, rhs in decl["constraints"]:
        lhs = expr(coefs)
        m += {"<=": lhs <= rhs, ">=": lhs >= rhs,  #> Map the operator string to the matching PuLP constraint.
              "=": lhs == rhs}[op]
    st = m.solve(pulp.COIN_CMD(msg=False))
    return st.objective if st.has_solution else None

def variant(i, new):  #> Copy the gold declaration with constraint `i` replaced (or removed if `new` is None).
    d = {**gold, "constraints": list(gold["constraints"])}
    if new is None:
        d["constraints"].pop(i)
    else:
        d["constraints"][i] = new
    return d

preds = {
    "correct": gold,
    "flipped share": variant(
        2, ({"rafts": 0.45, "kayaks": -0.55}, "<=", 0)),
    "wrong cost": variant(
        1, ({"rafts": 250, "kayaks": 200}, "<=", 10000)),
    "dropped budget": variant(1, None),
    "same value": variant(0, ({"rafts": 20, "kayaks": 24},  #> Every coefficient doubled: a different-looking but equivalent model.
                              "<=", 800)),
}
target = solve_decl(gold)
hits = 0
for name, d in preds.items():
    val = solve_decl(d)
    ok = val is not None and abs(val - target) < 1e-6  #> Execution accuracy: exact match of optimal values (with a float tolerance).
    hits += ok
    print(f"{name:15s} optimum {val}  match={ok}")
print(f"execution accuracy: {hits}/{len(preds)}"
      f" = {hits / len(preds):.2f}")
```

### Reading the result

The gold model's optimum is 22 rafts and 15 kayaks, a profit of $1,815. The "flipped share" prediction gives a different optimum and is correctly scored as wrong. The "same value" prediction is written differently but is mathematically equivalent, and execution accuracy correctly rewards it; a string comparison of the declarations would not.

The surprise is that **"wrong cost" and "dropped budget" also score as matches**, so the metric reports 4/5 although only two of the five models are actually right. At the optimum the budget constraint is not binding (22 × $200 + 15 × $250 = $8,150 of $10,000), so corrupting or deleting it does not change the optimal value. That is the main **weakness** of execution accuracy: it checks the optimal value, not the model, so a wrong model can be lucky. Recent work on LLMs for optimization modelling therefore also compares solutions, checks feasibility of the gold solution in the predicted model, or uses several data instances per problem.

:::key Why this matters for LLM research
Turning a structured representation into a solver model with one function, as `solve_decl` does, is the backbone of most "LLM + optimization" pipelines: the LLM writes JSON, Python builds the PuLP model, and the solver checks it. The same function can score thousands of generated models automatically.
:::

@example R10 | research | Crop Planning Under Uncertainty: Monte Carlo Scenarios and a Risk-Averse Objective | crop rotation rules, Monte Carlo scenarios, expected value vs CVaR, out-of-sample evaluation | binary planting decisions, scenario profit expressions, CVaR linearization

:::paper
R. Liu, Y. Li, Z. Cheng and P. Zhang (2025). "Robust Crop Planning under Uncertainty: Aligning Economic Optimality with Agronomic Sustainability." arXiv:2512.10396.
:::

### The research problem

Farmers decide what to plant on each plot for several years ahead, while prices and yields are uncertain. Planting the same crop repeatedly degrades soil, while legumes restore it. How can a plan be economically good on average, **robust** to bad years, and agronomically sustainable?

### What the authors did

The authors propose a multi-layer robust crop-planning framework evaluated on a real, high-mix farming dataset from North China. Crop-to-crop relationships (complementarity and substitution) enter through an interaction matrix within state-transition (rotation) logic, and a distributionally robust layer guards against worst-case risks using a data-driven ambiguity set. Data were pre-processed in Excel and Python, with Spearman correlations used to quantify dependencies among price, yield and cost; the core optimization models were implemented in **PuLP**, and uncertainty was modelled with Monte Carlo simulation of market and yield scenarios. Compared with deterministic baselines, their plans produce checkerboard rotation patterns and a higher legume share.

### Our reconstruction

A simplified, two-layer version: binary planting decisions for 8 plots × 4 crops × 3 years with two agronomic rules (no crop on the same plot in consecutive years; at least one legume per plot in three years), and Monte Carlo price and yield scenarios with correlated noise. Instead of the paper's distributionally robust layer, we use the simpler and widely used **Conditional Value-at-Risk (CVaR)**: maximize the average profit of the worst 10% of scenarios. We compare the expected-profit plan with the CVaR plan on new, out-of-sample scenarios.

```model
CVaR (α = 0.1) | \max \eta - \frac{1}{\alpha S} \sum_s u_s   s.t.   u_s \ge \eta - profit_s,  u_s \ge 0  ## η is the VaR level
rules | \sum_c x_{pct} = 1,   x_{pct} + x_{pc,t+1} \le 1,   \sum_t x_{p,soy,t} \ge 1
```

### The code, line by line

```pulp
import numpy as np
import pulp

rng = np.random.default_rng(2025)
crops = ["wheat", "maize", "soy", "veg"]
mean_rev = np.array([900, 1000, 700, 1500])  #> Expected revenue per plot per year (price × yield, $).
cost = np.array([400, 450, 300, 800])
vol = np.array([0.10, 0.15, 0.10, 0.45])  #> Vegetables: profitable but very volatile.
corr = np.array([[1, .6, .3, 0], [.6, 1, .3, 0],  #> Correlation of revenue shocks between crops.
                 [.3, .3, 1, 0], [0, 0, 0, 1]])
L = np.linalg.cholesky(corr)  #> Cholesky factor turns independent normals into correlated ones.

def scenarios(n):  #> Monte Carlo: revenue[s, year, crop] for `n` scenarios.
    z = rng.standard_normal((n, 3, 4)) @ L.T
    return mean_rev * np.exp(vol * z - vol ** 2 / 2)  #> Lognormal shocks with the right mean.

PLOTS, YEARS, C = range(8), range(3), range(4)
SOY = crops.index("soy")
train, test = scenarios(300), scenarios(2000)  #> Optimize on 300 scenarios; evaluate on 2,000 new ones.

def plan(objective, alpha=0.10):
    m = pulp.LpProblem("Crops", pulp.LpMaximize)
    x = m.add_variable_dicts("x", (PLOTS, C, YEARS),
                             cat="Binary")
    S = range(len(train))
    area = {(c, t): pulp.lpSum(x[p][c][t] for p in PLOTS)  #> Number of plots planted with crop `c` in year `t`.
            for c in C for t in YEARS}
    margin = train - cost  #> Scenario margins, shape (S, years, crops).
    profit = [pulp.lpSum(float(margin[s, t, c])  #> One profit expression per scenario.
                         * area[c, t]
                         for c in C for t in YEARS)
              for s in S]
    if objective == "mean":
        m += pulp.lpSum(profit) / len(train)
    else:
        eta = m.add_variable("VaR")  #> Free variable (no bounds).
        u = m.add_variable_dicts("u", S, lowBound=0)
        n_tail = alpha * len(train)  #> Number of scenarios in the worst α tail.
        tail = pulp.lpSum(u.values()) / n_tail
        m += eta - tail
        for s in S:
            m += u[s] >= eta - profit[s]
    for p in PLOTS:
        for t in YEARS:
            m += pulp.lpSum(x[p][c][t] for c in C) == 1
            for c in C:
                if t + 1 in YEARS:
                    m += x[p][c][t] + x[p][c][t + 1] <= 1  #> Rotation: no repeat on the same plot next year.
        m += pulp.lpSum(x[p][SOY][t] for t in YEARS) >= 1  #> Legume (soy) at least once per plot.
    m.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
    return np.array([[sum(x[p][c][t].value()  #> Plots per crop and year, as a (years × crops) array.
                          for p in PLOTS)
                      for c in C] for t in YEARS])

def evaluate(a, alpha=0.10):  #> Out-of-sample profit distribution of a plan.
    prof = ((test - cost) * a).sum(axis=(1, 2))
    worst = np.sort(prof)[: int(alpha * len(prof))]
    p5 = np.percentile(prof, 5)
    return prof.mean(), worst.mean(), p5

for name in ["mean", "cvar"]:
    a = plan(name)
    mean, cvar, p5 = evaluate(a)
    vegs = int(a[:, crops.index("veg")].sum())
    print(f"{name:4s} plan: E[profit] {mean:7,.0f}"
          f"  CVaR10% {cvar:7,.0f}  P5 {p5:7,.0f}"
          f"  veg {vegs}")
```

### Reading the result

Each line reports, on 2,000 new scenarios, the plan's average profit, its CVaR (the average of the worst 10% of outcomes), its 5th percentile, and how many plot-years were given to volatile vegetables. The expected-profit plan plants vegetables as often as the rotation rules allow, because they have the highest mean margin. The CVaR plan gives up some average profit in exchange for clearly better bad years, by diversifying into crops whose shocks are less correlated. This is the core trade-off of robust planning, and the paper's distributionally robust layer pushes it further by protecting against errors in the scenario distribution itself. The rotation and legume rules hold in both plans, so sustainability is guaranteed by constraints rather than traded off in the objective.

:::tip Reporting robust optimization results
Always evaluate a plan **out of sample**, on scenarios not used to build it, as `evaluate` does with `test`. In-sample CVaR is optimistically biased because the plan was tailored to those exact scenarios.
:::
