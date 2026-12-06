"""
H05 - Designing a Two-Echelon Supply Chain
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A consumer-goods company has two plants and is choosing among four candidate
distribution centres (DCs) to serve ten retail regions. Plants have limited
capacity. Opening a DC has a fixed annual cost, and each DC has a throughput
capacity. For simple operations, each region must be served by exactly one
DC (single sourcing). Costs per unit are plant→DC and DC→region. Design the
network.

Concepts: network design, single sourcing, flow conservation at depots, cost
decomposition
PuLP syntax: binaries for opening and assignment, continuous flows, results
to pandas

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H05_designing_a_two_echelon_supply_chain.py
"""
import pandas as pd
import pulp

# Plant capacity (units/year).
plants = {"P_North": 9000, "P_South": 7000}
# DC: (fixed cost $/year, capacity units/year).
dcs = {"DC_A": (40000, 6000), "DC_B": (35000, 5000),
       "DC_C": (45000, 8000), "DC_D": (30000, 4500)}
regions = {"R1": 1200, "R2": 900, "R3": 1500, "R4": 800,
           "R5": 1100, "R6": 1300, "R7": 700, "R8": 1600,
           "R9": 1000, "R10": 1400}
# Plant→DC unit costs as a DataFrame, which is how such data usually arrive.
c_pd = pd.DataFrame([[2, 4, 3, 5], [5, 2, 4, 3]],
                    index=list(plants), columns=list(dcs))
g = pd.DataFrame(
    # DC→region unit costs: one row per DC, one column per region.
    [[3, 6, 4, 7, 5, 8, 6, 4, 7, 5],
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
# .loc[row, col] reads one cell of a DataFrame.
inbound = pulp.lpSum(c_pd.loc[p, d] * f[p][d]
                     for p in plants for d in dcs)
outbound = pulp.lpSum(g.loc[d, r] * regions[r] * a[d][r]
                      for d in dcs for r in regions)
m += fixed + inbound + outbound

for r in regions:
    m += (pulp.lpSum(a[d][r] for d in dcs) == 1,
          f"single_{r}")
for d in dcs:
    # Demand of the regions assigned to DC d.
    served = pulp.lpSum(regions[r] * a[d][r]
                        for r in regions)
    inflow = pulp.lpSum(f[p][d] for p in plants)
    m += inflow == served, f"bal_{d}"
    m += served <= dcs[d][1] * o[d], f"cap_{d}"
    for r in regions:
        # Redundant given the capacity constraint, but tightens the
        # LP relaxation.
        m += a[d][r] <= o[d]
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
                    # Results straight into a DataFrame
                    # for analysis or export
                    # (plan.to_csv(...)).
                    columns=["region", "dc", "demand"])
print(plan.groupby("dc")["demand"].agg(["count", "sum"]))
