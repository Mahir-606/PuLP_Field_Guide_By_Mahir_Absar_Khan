"""
Syntax reference, group A: Importing PuLP and its constants
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Names that select the objective sense, variable types and constraint senses.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python A_importing_pulp_and_its_constants.py
"""

# ==========================================================================
# A1  import pulp
#   Structure: import pulp
#   Meaning:   Loads PuLP. All names are then used with the pulp. prefix,
#   which makes clear what comes from PuLP. The style used throughout this
#   book.
# ==========================================================================
def entry_A1():
    print('--- A1 import pulp')
    import pulp
    import pulp
    print(pulp.__version__)


# ==========================================================================
# A2  from pulp import *
#   Structure: from pulp import *
#   Meaning:   Imports every public PuLP name directly (LpProblem, lpSum,
#   …). Common in tutorials and old code; shorter to type but can hide where
#   names come from.
# ==========================================================================
# (A2 runs at module level because Python allows
#  'from module import *' only outside functions.)
print('--- A2 from pulp import *')
import pulp
from pulp import *
print(LpMaximize, LpBinary)


# ==========================================================================
# A3  pulp.__version__
#   Structure: pulp.__version__
#   Meaning:   The installed PuLP version as a string. Record it in research
#   logs; it tells you whether old (2.x/3.x) or new (4.x) syntax applies.
#   Returns:   str
# ==========================================================================
def entry_A3():
    print('--- A3 pulp.__version__')
    import pulp
    print(pulp.__version__)


# ==========================================================================
# A4  LpMinimize
#   Structure: pulp.LpMinimize
#   Meaning:   Objective sense constant meaning *minimize* (its value is 1).
#   Passed to LpProblem.
#   Returns:   int (1)
# ==========================================================================
def entry_A4():
    print('--- A4 LpMinimize')
    import pulp
    print(pulp.LpMinimize)


# ==========================================================================
# A5  LpMaximize
#   Structure: pulp.LpMaximize
#   Meaning:   Objective sense constant meaning *maximize* (value −1).
#   Returns:   int (−1)
# ==========================================================================
def entry_A5():
    print('--- A5 LpMaximize')
    import pulp
    print(pulp.LpMaximize)


# ==========================================================================
# A6  LpContinuous
#   Structure: pulp.LpContinuous
#   Meaning:   Variable category: any real number within the bounds. Same as
#   the string "Continuous"; the default.
#   Returns:   str
# ==========================================================================
def entry_A6():
    print('--- A6 LpContinuous')
    import pulp
    print(pulp.LpContinuous)


# ==========================================================================
# A7  LpInteger
#   Structure: pulp.LpInteger
#   Meaning:   Variable category: whole numbers only. Same as "Integer".
#   Returns:   str
# ==========================================================================
def entry_A7():
    print('--- A7 LpInteger')
    import pulp
    print(pulp.LpInteger)


# ==========================================================================
# A8  LpBinary
#   Structure: pulp.LpBinary
#   Meaning:   Variable category: 0 or 1 (yes/no decisions). Same as
#   "Binary"; bounds 0 and 1 are set automatically.
#   Returns:   str
# ==========================================================================
def entry_A8():
    print('--- A8 LpBinary')
    import pulp
    print(pulp.LpBinary)


# ==========================================================================
# A9  LpConstraintLE / GE / EQ
#   Structure: pulp.LpConstraintLE  pulp.LpConstraintGE  pulp.LpConstraintEQ
#   Meaning:   Constraint-sense codes: −1 for =, 0 for ==. You compare a
#   constraint's .sense with them.
#   Returns:   int
# ==========================================================================
def entry_A9():
    print('--- A9 LpConstraintLE / GE / EQ')
    import pulp
    print(pulp.LpConstraintLE, pulp.LpConstraintGE,
          pulp.LpConstraintEQ)


# ==========================================================================
# A10  LpSenses, LpConstraintSenses, LpCategories
#   Structure: pulp.LpSenses  pulp.LpConstraintSenses  pulp.LpCategories
#   Meaning:   Lookup dictionaries that turn the codes above into readable
#   text, e.g. for printing reports.
#   Returns:   dict
# ==========================================================================
def entry_A10():
    print('--- A10 LpSenses, LpConstraintSenses, LpCategories')
    import pulp
    prob = pulp.LpProblem("demo", pulp.LpMaximize)
    x = prob.add_variable("x", 0, 10)
    y = prob.add_variable("y", 0)
    items = ["a", "b", "c"]
    w = {"a": 2, "b": 5, "c": 1}
    X = prob.add_variable_dicts("X", items, 0, 4)
    prob += 3*x + 2*y + pulp.lpSum(X.values()), "profit"
    c = prob.addConstraint(x + y <= 8, "cap")
    prob += pulp.lpSum(w[i]*X[i] for i in items) <= 10, "weight"
    print(pulp.LpSenses[pulp.LpMaximize])
    print(pulp.LpConstraintSenses[c.sense])


if __name__ == "__main__":
    entry_A1()
    entry_A3()
    entry_A4()
    entry_A5()
    entry_A6()
    entry_A7()
    entry_A8()
    entry_A9()
    entry_A10()
