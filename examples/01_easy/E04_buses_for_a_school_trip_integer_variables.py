"""
E04 - Buses for a School Trip: Integer Variables
Level: Easy
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Problem
-------
A school must take 330 students on a trip. It can hire coaches (50 seats,
$900 each) and minibuses (20 seats, $340 each). At most 6 coaches are
available, and the school has only 11 drivers (one per vehicle). Vehicles
cannot be hired in fractions. What is the cheapest choice of vehicles?

To see why integer variables matter, we will solve the model twice: once
allowing fractions (the LP relaxation) and once requiring whole vehicles.

Concepts: integer programming, LP relaxation, rounding
PuLP syntax: cat="Integer", upBound, solving twice

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python E04_buses_for_a_school_trip_integer_variables.py
"""
import pulp

# Build and solve the same model twice, changing only the variable category.
for kind in ["Continuous", "Integer"]:
    prob = pulp.LpProblem("Trip", pulp.LpMinimize)
    # cat sets the variable type: "Continuous" (default), "Integer" or
    # "Binary".
    c = prob.add_variable("coaches", lowBound=0,
                          upBound=6, cat=kind)
    m = prob.add_variable("minibuses", lowBound=0,
                          cat=kind)
    prob += 900*c + 340*m, "cost"
    # Enough seats for every student.
    prob += 50*c + 20*m >= 330, "seats"
    prob += c + m <= 11, "drivers"
    stats = prob.solve(pulp.COIN_CMD(msg=False))
    # Same printing for both runs so we can compare.
    print(f"{kind:10s} coaches={c.value():.2f} "
          f"minibuses={m.value():.2f} "
          # stats.objective holds the objective value in PuLP 4.
          f"cost={stats.objective:.1f}")
