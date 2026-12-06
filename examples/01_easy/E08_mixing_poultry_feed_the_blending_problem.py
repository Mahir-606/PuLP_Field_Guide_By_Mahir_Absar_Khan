"""
E08 - Mixing Poultry Feed: The Blending Problem
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A feed mill must produce 1,000 kg of poultry feed by blending four
ingredients. The final mix must contain at least 20% protein, at least 3%
fat and at most 5% fibre. For palatability, fishmeal may be at most 10% of
the mix. Find the cheapest blend.

| Ingredient | Protein | Fat | Fibre | Cost ($/kg) |
|---|---|---|---|---|
| corn | 9% | 4% | 2% | 0.30 |
| soybean meal | 44% | 1% | 7% | 0.55 |
| fishmeal | 60% | 9% | 1% | 1.10 |
| wheat bran | 15% | 4% | 11% | 0.20 |

Concepts: blending, percentage requirements on a mixture
PuLP syntax: add_variable_dicts, constraints built from a nutrient table

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E08_mixing_poultry_feed_the_blending_problem.py
"""
import pulp

# ingredient: (protein, fat, fibre, cost per kg). Percentages are stored as
# fractions.
ingr = {
    "corn":     (0.09, 0.04, 0.02, 0.30),
    "soymeal":  (0.44, 0.01, 0.07, 0.55),
    "fishmeal": (0.60, 0.09, 0.01, 1.10),
    "bran":     (0.15, 0.04, 0.11, 0.20),
}
# Upper-case names for fixed parameters are a common convention.
BATCH = 1000
# Readable positions inside each tuple.
P, F, B, C = 0, 1, 2, 3

prob = pulp.LpProblem("Feed", pulp.LpMinimize)
kg = prob.add_variable_dicts("kg", ingr, lowBound=0)

# A small helper: total kilograms of property k in the mix. Helpers keep
# constraints short and readable.
def amount(k):
    return pulp.lpSum(ingr[i][k] * kg[i] for i in ingr)

# Cost per kg times kg gives dollars; the helper works for cost too.
prob += amount(C), "cost"
prob += pulp.lpSum(kg.values()) == BATCH, "batch"
prob += amount(P) >= 0.20 * BATCH, "protein"
prob += amount(F) >= 0.03 * BATCH, "fat"
prob += amount(B) <= 0.05 * BATCH, "fibre"
prob += kg["fishmeal"] <= 0.10 * BATCH, "fish_cap"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, f"| ${stats.objective:.2f}")
for i in ingr:
    print(f"  {i:9s}{kg[i].value():8.1f} kg")
# Report the achieved percentages as a check.
for name, k in [("protein", P), ("fat", F),
                ("fibre", B)]:
    share = pulp.value(amount(k)) / BATCH
    print(f"  {name:8s}{share:7.1%}")
