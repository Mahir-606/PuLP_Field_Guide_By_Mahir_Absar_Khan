"""
M07 - Cost or Carbon? Multi-Objective Optimization
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A manufacturer ships 1,000 tonnes a month from a plant to a port. Each tonne
can go by truck ($40/t, 62 kg CO₂/t, unlimited), rail ($46/t, 22 kg CO₂/t,
at most 600 t because of wagon availability) or river barge ($52/t, 12 kg
CO₂/t, at most 300 t because of draft limits). The cheapest mode is the
dirtiest, so cost and emissions conflict. Management wants to see the trade-
off before deciding.

Concepts: weighted sum, epsilon-constraint, Pareto front
PuLP syntax: solving in a loop, changing the objective, adding/removing a
constraint via changeRHS

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M07_cost_or_carbon_multi_objective_optimization.py
"""
import pulp

# mode: ($ per tonne, kg CO₂ per tonne).
modes = {"truck": (40, 62), "rail": (46, 22),
         "barge": (52, 12)}
prob = pulp.LpProblem("Freight", pulp.LpMinimize)
q = prob.add_variable_dicts("t", modes, lowBound=0)
cost = pulp.lpSum(modes[m][0] * q[m] for m in modes)
# Dividing an expression by a number is fine (it is still linear). Here kg →
# tonnes.
co2 = pulp.lpSum(modes[m][1] * q[m] for m in modes) / 1000
prob += pulp.lpSum(q.values()) == 1000, "demand"
prob += q["rail"] <= 600, "rail_cap"
prob += q["barge"] <= 300, "barge_cap"
# addConstraint returns the stored constraint object, so we can change its
# right-hand side later. Starting at 1e9 means "no limit".
eps = prob.addConstraint(co2 <= 1e9, "co2_cap")

# Helper: set the objective, solve, return (cost, CO₂).
def solve(obj):
    # Replaces the current objective.
    prob.setObjective(obj)
    prob.solve(pulp.COIN_CMD(msg=False))
    return pulp.value(cost), pulp.value(co2)

# Extreme 1: cheapest plan and its emissions.
c_lo, e_hi = solve(cost)
# Extreme 2: cleanest plan and its cost.
c_hi, e_lo = solve(co2)
print(f"cheapest: ${c_lo:,.0f}, {e_hi:.1f} t CO2")
print(f"cleanest: ${c_hi:,.0f}, {e_lo:.1f} t CO2")

print(" CO2 cap   cost   truck  rail  barge")
# Six evenly spaced caps between the extremes.
for k in range(6):
    cap = e_lo + (e_hi - e_lo) * k / 5
    # Tighten or loosen the emissions cap in place.
    eps.changeRHS(cap)
    c, e = solve(cost)
    print(f"{cap:7.1f} {c:7,.0f}  " +
          " ".join(f"{q[m].value():5.0f}" for m in modes))
