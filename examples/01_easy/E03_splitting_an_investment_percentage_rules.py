"""
E03 - Splitting an Investment: Percentage Rules
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A research grant office may invest up to $100,000 across four funds with
these expected annual returns: bonds 4%, an index fund 7%, a technology fund
11% and a real-estate fund 6%. Policy requires that:

1. at least 30% of the amount invested is in bonds;
2. no more than 20% of the amount invested is in technology;
3. the index fund holds at least as much as the technology fund;
4. real estate holds at most $25,000.

How should the money be split to maximize expected return?

Concepts: ratio constraints written linearly
PuLP syntax: add_variable_dicts, lpSum, named constraints

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E03_splitting_an_investment_percentage_rules.py
"""
import pulp

# Expected return per dollar for each fund.
ret = {"bonds": .04, "index": .07,
       "tech": .11, "realty": .06}
prob = pulp.LpProblem("Grant", pulp.LpMaximize)
# Dollars put in each fund. Passing the dict uses its keys as indices.
a = prob.add_variable_dicts("amt", ret, lowBound=0)
# An expression for the total invested. We store it in a Python variable and
# reuse it; it is not a decision variable.
total = pulp.lpSum(a.values())

# Objective: total expected return in dollars.
prob += pulp.lpSum(ret[f] * a[f] for f in ret)
# Underscores in numbers are just for readability.
prob += total <= 100_000, "budget"
# The percentage rule written as a linear constraint.
prob += a["bonds"] >= 0.30 * total, "bond_share"
prob += a["tech"] <= 0.20 * total, "tech_share"
# Variables may appear on both sides; PuLP moves everything to one side
# internally.
prob += a["index"] >= a["tech"], "index_vs_tech"
prob += a["realty"] <= 25_000, "realty_cap"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str)
for f in ret:
    # Format with thousands separators.
    print(f"{f:7s} ${a[f].value():>10,.0f}")
print(f"Return  ${pulp.value(prob.objective):>10,.0f}")
# pulp.value works on any expression, not just the objective.
print(f"Total   ${pulp.value(total):>10,.0f}")
