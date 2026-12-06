"""
Syntax reference, group E: Variable attributes and methods
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Everything you can read from, or do to, an LpVariable.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python E_variable_attributes_and_methods.py
"""

# ==========================================================================
# E1  v.name
#   Structure: v.name
#   Meaning:   The variable's name.
#   Returns:   str
# ==========================================================================
def entry_E1():
    print('--- E1 v.name')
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
    print(x.name)


# ==========================================================================
# E2  v.lowBound / v.upBound
#   Structure: v.lowBound   v.upBound   (assignable)
#   Meaning:   Current bounds; -inf/inf when unset. Assign to change them:
#   v.upBound = 5.
#   Returns:   float
# ==========================================================================
def entry_E2():
    print('--- E2 v.lowBound / v.upBound')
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
    y.upBound = 6
    print(x.lowBound, x.upBound, y.upBound)


# ==========================================================================
# E3  v.cat
#   Structure: v.cat
#   Meaning:   Category: "Continuous" or "Integer" (binaries report
#   "Integer").
#   Returns:   str
# ==========================================================================
def entry_E3():
    print('--- E3 v.cat')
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
    print(x.cat)


# ==========================================================================
# E4  v.value()
#   Structure: v.value()
#   Meaning:   The value in the latest solution; None before solving or when
#   no solution exists.
#   Returns:   float | None
# ==========================================================================
def entry_E4():
    print('--- E4 v.value()')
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
    stats = prob.solve(pulp.COIN_CMD(msg=False))
    print(x.value(), y.value())


# ==========================================================================
# E5  v.varValue
#   Structure: v.varValue
#   Meaning:   The same value as an attribute.
#   Returns:   float | None
# ==========================================================================
def entry_E5():
    print('--- E5 v.varValue')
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
    stats = prob.solve(pulp.COIN_CMD(msg=False))
    print(x.varValue)


# ==========================================================================
# E6  v.valueOrDefault()
#   Structure: v.valueOrDefault()
#   Meaning:   The value if there is one, otherwise a default (0, or the
#   nearest bound if 0 is outside the bounds).
#   Returns:   float
# ==========================================================================
def entry_E6():
    print('--- E6 v.valueOrDefault()')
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
    print(y.valueOrDefault())


# ==========================================================================
# E7  v.roundedValue()
#   Structure: v.roundedValue(eps=1e-5)
#   Meaning:   The value rounded to the nearest integer if it is within eps
#   of one; otherwise the value itself.
#   Returns:   float | None
# ==========================================================================
def entry_E7():
    print('--- E7 v.roundedValue()')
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
    stats = prob.solve(pulp.COIN_CMD(msg=False))
    print(X["a"].roundedValue())


# ==========================================================================
# E8  v.dj
#   Structure: v.dj
#   Meaning:   Reduced cost after solving an LP: how much the objective
#   coefficient must improve before the variable becomes worth using.
#   Meaningless for MIPs. With CBC, maximization problems report it with the
#   opposite sign (here y needs +1 more profit).
#   Returns:   float | None
# ==========================================================================
def entry_E8():
    print('--- E8 v.dj')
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
    stats = prob.solve(pulp.COIN_CMD(msg=False))
    print(y.dj)


# ==========================================================================
# E9  v.getLb() / v.getUb()
#   Structure: v.getLb()   v.getUb()
#   Meaning:   Bounds as numbers (method form).
#   Returns:   float
# ==========================================================================
def entry_E9():
    print('--- E9 v.getLb() / v.getUb()')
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
    print(x.getLb(), x.getUb())


# ==========================================================================
# E10  v.bounds()
#   Structure: v.bounds(low, up)
#   Meaning:   Sets both bounds at once (None = unbounded).
#   Returns:   None
# ==========================================================================
def entry_E10():
    print('--- E10 v.bounds()')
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
    y.bounds(1, 7)
    print(y.lowBound, y.upBound)


# ==========================================================================
# E11  v.positive()
#   Structure: v.positive()
#   Meaning:   Sets the lower bound to 0.
# ==========================================================================
def entry_E11():
    print('--- E11 v.positive()')
    import pulp
    m = pulp.LpProblem("m")
    f = m.add_variable("f")
    f.positive()
    print(f.lowBound)


# ==========================================================================
# E12  v.isBinary() / isInteger() / isFree() / isFixed() / isPositive()
#   Structure: v.isBinary()  v.isInteger()  v.isFree()  v.isFixed()
#   v.isPositive()
#   Meaning:   True/False tests of type and bounds (fixed = lower and upper
#   bounds equal; positive = lower bound 0 and no upper bound).
#   Returns:   bool
# ==========================================================================
def entry_E12():
    print('--- E12 v.isBinary() / isInteger() / isFree() / isFixed() / isPositive()')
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
    print(x.isInteger(), y.isFree(), y.isPositive())


# ==========================================================================
# E13  v.setInitialValue()
#   Structure: v.setInitialValue(value)
#   Meaning:   Gives a starting value for a warm start; takes effect with
#   warmStart=True in the solver.
#   Returns:   bool
# ==========================================================================
def entry_E13():
    print('--- E13 v.setInitialValue()')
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
    x.setInitialValue(5)
    print(x.value())


# ==========================================================================
# E14  v.fixValue()
#   Structure: v.fixValue()
#   Meaning:   Fixes the variable at its current value (from setInitialValue
#   or a solve) by setting both bounds to it. Takes no argument.
# ==========================================================================
def entry_E14():
    print('--- E14 v.fixValue()')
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
    x.setInitialValue(4)
    x.fixValue()
    print(x.lowBound, x.upBound, x.isFixed())


# ==========================================================================
# E15  v.unfixValue()
#   Structure: v.unfixValue()
#   Meaning:   Meant to undo fixValue. In PuLP 4.3.1 it did not restore the
#   original bounds in our tests, so restore them with v.bounds(low, up).
# ==========================================================================
def entry_E15():
    print('--- E15 v.unfixValue()')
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
    x.setInitialValue(4)
    x.fixValue()
    x.unfixValue()
    x.bounds(0, 10)
    print(x.lowBound, x.upBound)


# ==========================================================================
# E16  LpVariable.illegal_chars
#   Structure: pulp.LpVariable.illegal_chars
#   Meaning:   Characters PuLP replaces with _ in names (space, -, +, [, ],
#   >, /). Use letters, digits and underscores.
# ==========================================================================
def entry_E16():
    print('--- E16 LpVariable.illegal_chars')
    import pulp
    print(repr(pulp.LpVariable.illegal_chars))


if __name__ == "__main__":
    entry_E1()
    entry_E2()
    entry_E3()
    entry_E4()
    entry_E5()
    entry_E6()
    entry_E7()
    entry_E8()
    entry_E9()
    entry_E10()
    entry_E11()
    entry_E12()
    entry_E13()
    entry_E14()
    entry_E15()
    entry_E16()
