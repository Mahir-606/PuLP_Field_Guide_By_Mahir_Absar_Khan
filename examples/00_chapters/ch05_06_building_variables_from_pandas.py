"""
Chapter 5, section 5.7: Building variables from pandas
Chapter title: Decision Variables
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch05_06_building_variables_from_pandas.py
"""
import pandas as pd
import pulp

df = pd.DataFrame({"product": ["A", "B", "C"],
                   "profit": [30, 40, 35],
                   "max": [50, 30, 40]})
prob = pulp.LpProblem("pandas", pulp.LpMaximize)

# Pattern 1: store the variables in a DataFrame column, row by row.
df["var"] = [prob.add_variable(f"make_{p}", 0, m)
             for p, m in zip(df["product"], df["max"])]
# Column arithmetic produces one expression per row; lpSum adds them up.
prob += pulp.lpSum(df["profit"] * df["var"])
prob += pulp.lpSum(df["var"]) <= 80, "total"
prob.solve(pulp.COIN_CMD(msg=False))
# Read results back into a new column.
df["make"] = df["var"].apply(lambda v: v.value())
print(df[["product", "make"]])

# Pattern 2: convert columns to dicts and use add_variable_dicts.
profit = df.set_index("product")["profit"].to_dict()
print(profit)
