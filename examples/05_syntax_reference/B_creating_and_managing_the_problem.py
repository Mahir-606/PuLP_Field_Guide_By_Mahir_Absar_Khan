"""
Syntax reference, group B: Creating and managing the problem
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

The LpProblem object holds the objective, the variables and the constraints.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python B_creating_and_managing_the_problem.py
"""

# ==========================================================================
# B1  LpProblem()
#   Structure: pulp.LpProblem(name="NoName", sense=pulp.LpMinimize)
#   Meaning:   Creates an empty optimization problem. name is a label (no
#   spaces); sense is LpMinimize (default) or LpMaximize.
#   Returns:   LpProblem
# ==========================================================================
def entry_B1():
    print('--- B1 LpProblem()')
    import pulp
    m = pulp.LpProblem("Plan", pulp.LpMaximize)
    print(m.name, m.sense)


# ==========================================================================
# B2  prob.name
#   Structure: prob.name
#   Meaning:   The problem's name.
#   Returns:   str
# ==========================================================================
def entry_B2():
    print('--- B2 prob.name')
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
    print(prob.name)


# ==========================================================================
# B3  prob.sense
#   Structure: prob.sense   |   prob.sense = pulp.LpMinimize
#   Meaning:   The objective sense (1 minimize, −1 maximize). Can be read or
#   changed.
#   Returns:   int
# ==========================================================================
def entry_B3():
    print('--- B3 prob.sense')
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
    print(prob.sense)


# ==========================================================================
# B4  prob += expression
#   Structure: prob += expression [, "name"]
#   Meaning:   Adding an expression without a comparison sets the objective
#   (an optional string names it). Adding a second one replaces the first,
#   with a warning.
# ==========================================================================
def entry_B4():
    print('--- B4 prob += expression')
    import pulp
    m = pulp.LpProblem("m", pulp.LpMinimize)
    z = m.add_variable("z", 0)
    m += 4*z, "cost"
    print(m.objective)


# ==========================================================================
# B5  prob += constraint
#   Structure: prob += expr <= rhs [, "name"]   (also >= and ==)
#   Meaning:   Adding a comparison adds a constraint. Without a name PuLP
#   generates _C1, _C2, …. Names must be unique.
# ==========================================================================
def entry_B5():
    print('--- B5 prob += constraint')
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
    prob += x - y >= 1, "gap"
    print(prob.get_constraint_by_name("gap"))


# ==========================================================================
# B6  prob.setObjective()
#   Structure: prob.setObjective(expression)
#   Meaning:   Sets or replaces the objective explicitly, without a warning.
#   Use it when you change objectives on purpose (multi-objective loops).
# ==========================================================================
def entry_B6():
    print('--- B6 prob.setObjective()')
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
    prob.setObjective(x + y)
    print(prob.objective)


# ==========================================================================
# B7  prob.objective
#   Structure: prob.objective
#   Meaning:   The current objective as an LpAffineExpression (or None).
#   pulp.value(prob.objective) gives its value after solving.
#   Returns:   LpAffineExpression | None
# ==========================================================================
def entry_B7():
    print('--- B7 prob.objective')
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
    print(prob.objective)


# ==========================================================================
# B8  prob.addConstraint()
#   Structure: prob.addConstraint(constraint, name=None)
#   Meaning:   Adds a constraint and returns the stored LpConstraint, so you
#   can later read its dual or change it.
#   Returns:   LpConstraint
# ==========================================================================
def entry_B8():
    print('--- B8 prob.addConstraint()')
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
    k = prob.addConstraint(2*x <= 15, "k")
    print(k.name, k)


# ==========================================================================
# B9  prob.add()
#   Structure: prob.add(constraint, name=None)
#   Meaning:   Adds a constraint like addConstraint but returns nothing.
#   Returns:   None
# ==========================================================================
def entry_B9():
    print('--- B9 prob.add()')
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
    prob.add(y <= 6, "ycap")
    print(prob.numConstraints())


# ==========================================================================
# B10  prob.constraints()
#   Structure: prob.constraints()
#   Meaning:   All constraints as a list, in the order added. A method in
#   PuLP 4 (it was a dict attribute in 2.x/3.x).
#   Returns:   list[LpConstraint]
# ==========================================================================
def entry_B10():
    print('--- B10 prob.constraints()')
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
    print([k.name for k in prob.constraints()])


# ==========================================================================
# B11  prob.get_constraint_by_name()
#   Structure: prob.get_constraint_by_name(name)
#   Meaning:   Finds one constraint by its name; returns None if there is
#   none.
#   Returns:   LpConstraint | None
# ==========================================================================
def entry_B11():
    print('--- B11 prob.get_constraint_by_name()')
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
    print(prob.get_constraint_by_name("cap"))


# ==========================================================================
# B12  prob.variables()
#   Structure: prob.variables()
#   Meaning:   All variables as a list, in the order they were created.
#   Returns:   list[LpVariable]
# ==========================================================================
def entry_B12():
    print('--- B12 prob.variables()')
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
    print([v.name for v in prob.variables()])


# ==========================================================================
# B13  prob.variablesDict()
#   Structure: prob.variablesDict()
#   Meaning:   All variables in a dict keyed by name, e.g. to fetch
#   variables of a copied or loaded problem.
#   Returns:   dict[str, LpVariable]
# ==========================================================================
def entry_B13():
    print('--- B13 prob.variablesDict()')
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
    print(prob.variablesDict()["x"].upBound)


# ==========================================================================
# B14  prob.numVariables() / numConstraints()
#   Structure: prob.numVariables()   prob.numConstraints()
#   Meaning:   Model size: number of variables and of constraints.
#   Returns:   int
# ==========================================================================
def entry_B14():
    print('--- B14 prob.numVariables() / numConstraints()')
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
    print(prob.numVariables(), prob.numConstraints())


# ==========================================================================
# B15  prob.isMIP()
#   Structure: prob.isMIP()
#   Meaning:   1 if any variable is integer or binary, else 0.
#   Returns:   int
# ==========================================================================
def entry_B15():
    print('--- B15 prob.isMIP()')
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
    print(prob.isMIP())


# ==========================================================================
# B16  prob.getSense()
#   Structure: prob.getSense()
#   Meaning:   The objective sense, same as prob.sense.
#   Returns:   int
# ==========================================================================
def entry_B16():
    print('--- B16 prob.getSense()')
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
    print(prob.getSense())


# ==========================================================================
# B17  prob.coefficients()
#   Structure: prob.coefficients()
#   Meaning:   Every non-zero constraint coefficient as (variable name,
#   constraint name, value) triples: a sparse view of the constraint matrix.
#   Returns:   list[tuple]
# ==========================================================================
def entry_B17():
    print('--- B17 prob.coefficients()')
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
    print(prob.coefficients()[:3])


# ==========================================================================
# B18  print(prob)
#   Structure: print(prob)
#   Meaning:   Prints the whole model (objective, constraints, bounds and
#   types) in readable form. The first debugging step.
# ==========================================================================
def entry_B18():
    print('--- B18 print(prob)')
    import pulp
    m = pulp.LpProblem("tiny", pulp.LpMaximize)
    v = m.add_variable("v", 0, 5)
    m += v
    print(m)


# ==========================================================================
# B19  prob.copy() / deepcopy()
#   Structure: prob.copy()   prob.deepcopy()
#   Meaning:   Independent copy of the problem with its own variables. Fetch
#   the copy's variables by name before adding constraints to it.
#   Returns:   LpProblem
# ==========================================================================
def entry_B19():
    print('--- B19 prob.copy() / deepcopy()')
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
    p2 = prob.copy()
    x2 = p2.variablesDict()["x"]
    p2 += x2 <= 3, "x_small"
    print(p2.numConstraints(), prob.numConstraints())


# ==========================================================================
# B20  prob.remove_variables()
#   Structure: prob.remove_variables(list_of_variables)
#   Meaning:   Removes the variables from the objective and from every
#   constraint. In PuLP 4.3.1 they still appear in variables() and
#   numVariables().
#   Returns:   None
# ==========================================================================
def entry_B20():
    print('--- B20 prob.remove_variables()')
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
    prob.remove_variables([y])
    print(prob.objective)
    print(c)


# ==========================================================================
# B21  prob.checkDuplicateVars() / checkDuplicateConstraints()
#   Structure: prob.checkDuplicateVars()   prob.checkDuplicateConstraints()
#   Meaning:   Raise PulpError if two variables (or constraints) share a
#   name. PuLP also runs these checks when solving.
#   Returns:   None
# ==========================================================================
def entry_B21():
    print('--- B21 prob.checkDuplicateVars() / checkDuplicateConstraints()')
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
    prob.checkDuplicateVars()
    print("no duplicates")


# ==========================================================================
# B22  prob.valid()
#   Structure: prob.valid(eps=0)
#   Meaning:   True if the current variable values satisfy all bounds and
#   constraints (within eps). Useful for checking a heuristic solution.
#   Returns:   bool
# ==========================================================================
def entry_B22():
    print('--- B22 prob.valid()')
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
    print(prob.valid())


# ==========================================================================
# B23  prob.infeasibilityGap()
#   Structure: prob.infeasibilityGap(mip=True)
#   Meaning:   The largest constraint violation by the current values (0 for
#   a feasible solution).
#   Returns:   float
# ==========================================================================
def entry_B23():
    print('--- B23 prob.infeasibilityGap()')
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
    print(prob.infeasibilityGap())


# ==========================================================================
# B24  prob.roundSolution()
#   Structure: prob.roundSolution(epsInt=1e-5, eps=1e-7)
#   Meaning:   Rounds integer variables that are within epsInt of an
#   integer, and values smaller than eps to zero.
#   Returns:   None
# ==========================================================================
def entry_B24():
    print('--- B24 prob.roundSolution()')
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
    prob.roundSolution()
    print(x.value())


if __name__ == "__main__":
    entry_B1()
    entry_B2()
    entry_B3()
    entry_B4()
    entry_B5()
    entry_B6()
    entry_B7()
    entry_B8()
    entry_B9()
    entry_B10()
    entry_B11()
    entry_B12()
    entry_B13()
    entry_B14()
    entry_B15()
    entry_B16()
    entry_B17()
    entry_B18()
    entry_B19()
    entry_B20()
    entry_B21()
    entry_B22()
    entry_B23()
    entry_B24()
