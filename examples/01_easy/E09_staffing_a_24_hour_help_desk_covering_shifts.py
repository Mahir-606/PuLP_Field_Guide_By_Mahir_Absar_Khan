"""
E09 - Staffing a 24-Hour Help Desk: Covering Shifts
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A university IT help desk runs 24 hours a day, split into six 4-hour blocks.
The minimum number of staff needed in each block is:

| Block | 00–04 | 04–08 | 08–12 | 12–16 | 16–20 | 20–24 |
|---|---|---|---|---|---|---|
| Staff needed | 5 | 8 | 12 | 10 | 14 | 6 |

Every staff member works 8 consecutive hours, that is, two consecutive
blocks, and a shift starting at 20:00 continues into the next day's 00–04
block. How many people should start work at the beginning of each block so
that every block is covered with the fewest staff in total?

Concepts: cyclic shift scheduling, integer variables, modular indexing
PuLP syntax: add_variable_dicts with range, % for wrap-around, cat="Integer"

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E09_staffing_a_24_hour_help_desk_covering_shifts.py
"""
import pulp

# Staff needed in blocks 0..5.
need = [5, 8, 12, 10, 14, 6]
# range(6) is a perfectly good index set.
T = range(len(need))
labels = ["00-04", "04-08", "08-12",
          "12-16", "16-20", "20-24"]

prob = pulp.LpProblem("HelpDesk", pulp.LpMinimize)
# start[t] = people beginning work in block t.
start = prob.add_variable_dicts("start", T, lowBound=0,
                                # The string
                                # "Integer"
                                # and the
                                # constant pu
                                # lp.LpIntege
                                # r are inter
                                # changeable.
                                cat="Integer")

prob += pulp.lpSum(start[t] for t in T), "staff"
for t in T:
    # Python's % wraps around: for t = 0, (0-1) % 6 is 5, the 20–24 block
    # of the previous day.
    prev = (t - 1) % len(need)
    prob += (start[t] + start[prev] >= need[t],
             f"cover_{t}")

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| staff:", stats.objective)
for t in T:
    # Recompute coverage to show any surplus in each block.
    s, sp = start[t].value(), start[(t-1) % 6].value()
    print(f"  {labels[t]}  start {s:3.0f}"
          f"  on duty {s + sp:3.0f}  need {need[t]:3d}")
