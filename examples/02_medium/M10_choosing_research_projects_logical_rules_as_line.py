"""
M10 - Choosing Research Projects: Logical Rules as Linear Constraints
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A lab has a budget of 180 (thousand dollars) and 12 researchers for next
year. It can choose among eight projects:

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

Rules: (1) at most two ML projects; (2) the digital twin (P6) requires the
sensor network (P7); (3) demand forecasting (P1) requires the data warehouse
(P5); (4) the chatbot (P3) and the dashboard (P8) use the same developer, so
at most one of them; (5) if the digital twin is chosen, at least one of P1
or P4 must also be chosen to use it; (6) the lab may hire a contracting team
for 30 (paid from the budget), which adds 4 staff. Maximize total benefit.

Concepts: at most k of n, if–then, mutual exclusion, fixed-charge capacity
PuLP syntax: binary arithmetic for logic, auxiliary binary for an optional
contractor

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M10_choosing_research_projects_logical_rules_as_line.py
"""
import pulp

# id: (cost, benefit, staff).
P = {
    "P1": (40, 70, 3), "P2": (55, 90, 4),
    "P3": (35, 60, 2), "P4": (30, 45, 2),
    "P5": (50, 40, 3), "P6": (60, 95, 4),
    "P7": (25, 30, 2), "P8": (15, 20, 1),
}
prob = pulp.LpProblem("Portfolio", pulp.LpMaximize)
y = prob.add_variable_dicts("pick", P, cat="Binary")
# A single binary decision: hire the contractor or not.
h = prob.add_variable("contractor", cat="Binary")

prob += pulp.lpSum(P[i][1] * y[i] for i in P)
prob += (pulp.lpSum(P[i][0] * y[i] for i in P) + 30 * h
         <= 180, "budget")
prob += (pulp.lpSum(P[i][2] * y[i] for i in P)
         # Capacity that can be expanded by a binary decision.
         <= 12 + 4 * h, "staff")
prob += y["P1"] + y["P2"] + y["P3"] <= 2, "max_two_ML"
# "A requires B": y_A <= y_B.
prob += y["P6"] <= y["P7"], "twin_needs_iot"
prob += y["P1"] <= y["P5"], "forecast_needs_dw"
# Mutual exclusion.
prob += y["P3"] + y["P8"] <= 1, "same_developer"
# "A requires B or C".
prob += y["P6"] <= y["P1"] + y["P4"], "twin_has_user"

stats = prob.solve(pulp.COIN_CMD(msg=False))
pick = [i for i in P if y[i].value() > .5]
print(stats.status_str, "| benefit:", stats.objective)
hired = h.value() > .5
print("projects:", pick, "| contractor:", hired)
print("budget used:", sum(P[i][0] for i in pick)
      + 30 * round(h.value()),
      "| staff:", sum(P[i][2] for i in pick))
