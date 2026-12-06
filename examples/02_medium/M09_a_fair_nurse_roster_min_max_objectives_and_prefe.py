"""
M09 - A Fair Nurse Roster: Min–Max Objectives and Preferences
Level: Medium
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A ward has six nurses and must staff three shifts each day for a week: Day
(2 nurses), Evening (2 nurses) and Night (1 nurse). Rules:

1. a nurse works at most one shift per day and at most 6 shifts per week;
2. after a night shift, a nurse cannot work the next day's day or evening
   shift (rest rule);
3. Karim cannot work nights;
4. preferences (soft): Rina asked for Friday off; Mitu asked for Sunday off;
   Sabbir prefers not to work evenings.

Nights are unpopular, so management wants them shared as fairly as possible:
minimize the largest number of nights any nurse works. Among the fairest
rosters, respect as many preferences as possible.

Concepts: rostering, rest rules, fairness via min–max, soft preferences
PuLP syntax: three-index binaries, auxiliary variable for a maximum,
weighted objective

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python M09_a_fair_nurse_roster_min_max_objectives_and_prefe.py
"""
import pulp

nurses = ["Rina", "Karim", "Mitu", "Sabbir",
          "Lata", "Omar"]
# Week starts on Saturday, as in Bangladesh.
days = ["Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri"]
# Shift: nurses required.
shifts = {"D": 2, "E": 2, "N": 1}

prob = pulp.LpProblem("Roster", pulp.LpMinimize)
# Three index lists → x[n][d][s].
x = prob.add_variable_dicts("x", (nurses, days, shifts),
                            cat="Binary")
# Auxiliary variable for the maximum.
z = prob.add_variable("max_nights", lowBound=0)

# .values() of the inner dict = Rina's three shift variables on Friday.
pref = (pulp.lpSum(x["Rina"]["Fri"].values())
        + pulp.lpSum(x["Mitu"]["Sun"].values())
        + pulp.lpSum(x["Sabbir"][d]["E"] for d in days))
# Weighted objective: fairness dominates.
prob += 100 * z + pref

for d in days:
    for s, req in shifts.items():
        # Exact coverage for each shift of each day.
        prob += (pulp.lpSum(x[n][d][s] for n in nurses)
                 == req)
for n in nurses:
    for d in days:
        # At most one shift per day.
        prob += pulp.lpSum(x[n][d].values()) <= 1
    prob += pulp.lpSum(x[n][d][s] for d in days
                       for s in shifts) <= 6
    # Links z to every nurse's night count.
    prob += z >= pulp.lpSum(x[n][d]["N"] for d in days)
    # Rest rule between consecutive days of the week.
    for k in range(len(days) - 1):
        today, nxt = days[k], days[k + 1]
        prob += x[n][today]["N"] + x[n][nxt]["D"] <= 1
        prob += x[n][today]["N"] + x[n][nxt]["E"] <= 1
# Forbid Karim's nights with one explicit, named constraint.
prob += pulp.lpSum(x["Karim"][d]["N"]
                   for d in days) == 0, "karim_no_nights"

stats = prob.solve(pulp.COIN_CMD(msg=False))
print(stats.status_str, "| max nights:", z.value(),
      "| preference violations:", pulp.value(pref))
print("        " + "  ".join(days))
for n in nurses:
    row = []
    for d in days:
        s = [s for s in shifts if x[n][d][s].value() > .5]
        row.append(s[0] if s else "-")
    print(f"{n:7s} " + "    ".join(row))
