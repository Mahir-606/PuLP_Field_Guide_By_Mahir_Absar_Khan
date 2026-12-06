"""
Syntax reference, group G: Constraints
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

A constraint is an expression compared with = or ==; PuLP keeps a stored
copy in the problem.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python G_constraints.py
"""

# ==========================================================================
# G1  <=   >=   ==
#   Structure: expr <= rhs    expr >= rhs    expr == rhs
#   Meaning:   The three allowed senses. Variables may appear on both sides;
#   PuLP moves them left. Strict  and != are not allowed.
#   Returns:   LpConstraint
# ==========================================================================
def entry_G1():
    print('--- G1 <=   >=   ==')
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
    k = (2*x + y >= y + 3)
    print(k)


# ==========================================================================
# G2  naming constraints
#   Structure: prob += expr <= rhs, f"name_{index}"
#   Meaning:   Give every constraint a unique, meaningful name, usually
#   built with an f-string inside a loop.
# ==========================================================================
def entry_G2():
    print('--- G2 naming constraints')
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
    for i in items:
        prob += X[i] <= 3, f"max_{i}"
    print([k.name for k in prob.constraints()][-3:])


# ==========================================================================
# G3  c.name
#   Structure: c.name
#   Meaning:   The constraint's name.
#   Returns:   str
# ==========================================================================
def entry_G3():
    print('--- G3 c.name')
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
    print(c.name)


# ==========================================================================
# G4  c.sense
#   Structure: c.sense
#   Meaning:   −1 for =, 0 for ==.
#   Returns:   int
# ==========================================================================
def entry_G4():
    print('--- G4 c.sense')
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
    print(c.sense)


# ==========================================================================
# G5  c.constant
#   Structure: c.constant
#   Meaning:   The constant kept on the left side, i.e. minus the right-hand
#   side (−8 for x + y <= 8).
#   Returns:   float
# ==========================================================================
def entry_G5():
    print('--- G5 c.constant')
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
    print(c.constant)


# ==========================================================================
# G6  c.changeRHS()
#   Structure: c.changeRHS(new_rhs)
#   Meaning:   Sets the right-hand side.
#   Returns:   None
# ==========================================================================
def entry_G6():
    print('--- G6 c.changeRHS()')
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
    c.changeRHS(9)
    print(c)


# ==========================================================================
# G7  c[var] = coef / c.set_coefficient()
#   Structure: c[var] = coef    c.set_coefficient(var, coef)
#   Meaning:   Changes the coefficient of a variable in a stored constraint.
# ==========================================================================
def entry_G7():
    print('--- G7 c[var] = coef / c.set_coefficient()')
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
    c[x] = 2
    c.set_coefficient(y, 3)
    print(c)


# ==========================================================================
# G8  c.items() / keys() / values() / get()
#   Structure: c.items()  c.keys()  c.values()  c.get(var)
#   Meaning:   The constraint's terms and coefficients.
# ==========================================================================
def entry_G8():
    print('--- G8 c.items() / keys() / values() / get()')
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
    print([(v.name, k) for v, k in c.items()], c.get(x))


# ==========================================================================
# G9  c.value()
#   Structure: c.value()
#   Meaning:   Left side minus right side at the current solution (≤ 0 means
#   a <= constraint holds).
#   Returns:   float | None
# ==========================================================================
def entry_G9():
    print('--- G9 c.value()')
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
    print(c.value())


# ==========================================================================
# G10  c.slack
#   Structure: c.slack
#   Meaning:   Unused amount after solving; 0 means the constraint is
#   binding.
#   Returns:   float | None
# ==========================================================================
def entry_G10():
    print('--- G10 c.slack')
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
    print(c.slack)


# ==========================================================================
# G11  c.pi
#   Structure: c.pi
#   Meaning:   Shadow price (dual value) after solving an LP: objective
#   change per unit increase of the right-hand side. With CBC, maximization
#   duals carry the opposite sign; check by re-solving.
#   Returns:   float | None
# ==========================================================================
def entry_G11():
    print('--- G11 c.pi')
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
    print(prob.get_constraint_by_name("weight").pi)


if __name__ == "__main__":
    entry_G1()
    entry_G2()
    entry_G3()
    entry_G4()
    entry_G5()
    entry_G6()
    entry_G7()
    entry_G8()
    entry_G9()
    entry_G10()
    entry_G11()
