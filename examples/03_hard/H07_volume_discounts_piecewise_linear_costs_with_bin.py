"""
H07 - Volume Discounts: Piecewise-Linear Costs with Binary Variables
Level: Hard
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A plant needs 2,600 kg of resin. Supplier A offers incremental discounts:
$10/kg for the first 1,000 kg, $8/kg for the next 1,000 kg, and $6/kg above
2,000 kg (up to 3,000 kg). Supplier B charges a flat $8.50/kg, can deliver
at most 1,500 kg, and adds a $1,000 order fee if used at all. How much
should be bought from each supplier?

Concepts: non-convex piecewise-linear functions, λ (convex-combination)
formulation, SOS2 logic, fixed order charges
PuLP syntax: breakpoints and weights, adjacency constraints, comparing a
wrong and a right model

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python H07_volume_discounts_piecewise_linear_costs_with_bin.py
"""
import pulp

# Breakpoint quantities for supplier A…
bq = [0, 1000, 2000, 3000]
# …and total cost at each breakpoint.
bc = [0, 10000, 18000, 24000]
NEED = 2600
K = range(len(bq))
# Segments between neighbouring breakpoints.
SEG = range(len(bq) - 1)

def solve(adjacency):
    m = pulp.LpProblem("Resin", pulp.LpMinimize)
    lam = m.add_variable_dicts("lam", K, 0, 1)
    qB = m.add_variable("qB", 0, 1500)
    w = m.add_variable("useB", cat="Binary")
    # Quantity and cost of A as expressions of the λ weights.
    qA = pulp.lpSum(lam[k] * bq[k] for k in K)
    costA = pulp.lpSum(lam[k] * bc[k] for k in K)
    costB = 8.5 * qB + 1000 * w
    m += costA + costB
    m += pulp.lpSum(lam.values()) == 1
    m += qA + qB == NEED
    # Fixed-charge link: buying from B forces paying the fee.
    m += qB <= 1500 * w
    if adjacency:
        z = m.add_variable_dicts("seg", SEG, cat="Binary")
        # Exactly one active segment…
        m += pulp.lpSum(z.values()) == 1
        for k in K:
            # …and λ_k may be positive only if one of its two
            # neighbouring segments is active.
            near = [z[s] for s in (k - 1, k) if s in z]
            m += lam[k] <= pulp.lpSum(near)
    m.solve(pulp.COIN_CMD(msg=False))
    return (pulp.value(qA), qB.value(),
            pulp.value(costA), pulp.value(m.objective))

for adj in (False, True):
    qa, qb, ca, tot = solve(adj)
    tag = "with adjacency " if adj else "NO adjacency   "
    print(f"{tag} A={qa:6.0f} kg  B={qb:6.0f} kg  "
          f"cost A=${ca:,.0f}  total=${tot:,.0f}")
# The real price of 2,600 kg from A, computed by hand.
true_A = 18000 + 6 * (2600 - 2000)
print(f"true cost of 2,600 kg from A: ${true_A:,.0f}")
