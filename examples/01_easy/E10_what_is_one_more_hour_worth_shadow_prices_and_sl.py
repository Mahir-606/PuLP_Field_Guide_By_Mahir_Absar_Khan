"""
E10 - What Is One More Hour Worth? Shadow Prices and Slack
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A workshop makes three products, A, B and C, with profits of $30, $40 and
$35 per unit. Each unit uses machine time, labour and material:

| Resource | A | B | C | Available |
|---|---|---|---|---|
| machine (h) | 2 | 3 | 2 | 120 |
| labour (h) | 4 | 2 | 3 | 160 |
| material (kg) | 3 | 3 | 4 | 150 |

Find the best production plan. Then answer the manager's real questions:
*Which resources are scarce? How much should we pay for one extra hour of
machine time? How far would the profit of the unused product have to rise
before we should make it?*

Concepts: sensitivity analysis, duals, reduced costs, re-solving
PuLP syntax: constraints(), .pi, .slack, .dj, HiGHS, get_constraint_by_name,
changeRHS

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E10_what_is_one_more_hour_worth_shadow_prices_and_sl.py
"""
import pulp

profit = {"A": 30, "B": 40, "C": 35}
use = {"machine":  {"A": 2, "B": 3, "C": 2},
       "labour":   {"A": 4, "B": 2, "C": 3},
       "material": {"A": 3, "B": 3, "C": 4}}
cap = {"machine": 120, "labour": 160, "material": 150}

# A function that builds a fresh model, so we can solve variants cleanly.
def build():
    prob = pulp.LpProblem("Mix", pulp.LpMaximize)
    x = prob.add_variable_dicts("make", profit,
                                lowBound=0)
    prob += pulp.lpSum(profit[p] * x[p] for p in profit)
    for r in cap:
        used = pulp.lpSum(use[r][p] * x[p]
                          for p in profit)
        # Name each constraint after its resource so we can find it
        # later.
        prob += used <= cap[r], r
    return prob, x

prob, x = build()
# HiGHS reports duals with the textbook sign for maximization problems (see
# the warning below).
stats = prob.solve(pulp.HiGHS(msg=False))
print(stats.status_str, "| profit:",
      round(stats.objective, 2))
for p in profit:
    # .dj is the reduced cost of a variable.
    print(f"  make {p}: {x[p].value():6.2f}"
          f"  reduced cost {x[p].dj:6.2f}")
# constraints() returns all constraints as a list (PuLP 4).
for c in prob.constraints():
    # .pi is the shadow price; .slack the unused amount.
    print(f"  {c.name:8s} shadow price {c.pi:6.2f}"
          f"  slack {c.slack:6.2f}")

# Verify the machine shadow price by re-solving with one more machine hour.
prob2, x2 = build()
# Look a constraint up by name and change its right-hand side.
prob2.get_constraint_by_name("machine").changeRHS(121)
s2 = prob2.solve(pulp.HiGHS(msg=False))
print("profit with 121 machine hours:",
      round(s2.objective, 2))
