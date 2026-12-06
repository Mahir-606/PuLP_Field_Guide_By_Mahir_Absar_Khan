"""
Syntax reference, group F: Building expressions
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Arithmetic on variables builds linear expressions (LpAffineExpression),
evaluated later by the solver.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python F_building_expressions.py
"""

# ==========================================================================
# F1  arithmetic
#   Structure: a*x + b*y - c   (expr) / number   -expr
#   Meaning:   Add/subtract variables and expressions; multiply or divide by
#   numbers. Products of variables, division by a variable, , abs, max are
#   not allowed.
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F1():
    print('--- F1 arithmetic')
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
    e = 3*x + 2*(y - 1) - x/4
    print(e)


# ==========================================================================
# F2  pulp.lpSum()
#   Structure: pulp.lpSum(iterable)
#   Meaning:   Sums a list, tuple or generator of variables, expressions and
#   numbers. Use it for every Σ: fast for large models. An empty sum is 0.
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F2():
    print('--- F2 pulp.lpSum()')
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
    print(pulp.lpSum(w[i]*X[i] for i in items))
    print(pulp.lpSum(X[i] for i in items if w[i] > 1))


# ==========================================================================
# F3  pulp.lpDot()
#   Structure: pulp.lpDot(sequence1, sequence2)
#   Meaning:   Dot product of two equal-length sequences, e.g. coefficients
#   and variables.
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F3():
    print('--- F3 pulp.lpDot()')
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
    print(pulp.lpDot([2, 3], [x, y]))


# ==========================================================================
# F4  pulp.lpSum_vars()
#   Structure: pulp.lpSum_vars(variables)
#   Meaning:   Fast sum of plain variables (all coefficients 1).
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F4():
    print('--- F4 pulp.lpSum_vars()')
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
    print(pulp.lpSum_vars([x, y]))


# ==========================================================================
# F5  pulp.lpSum_vars_coefs()
#   Structure: pulp.lpSum_vars_coefs([(variable, coefficient), …])
#   Meaning:   Sum of (variable, coefficient) pairs. Use this, not lpSum,
#   when your data are pairs: lpSum adds the coefficients as constants.
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F5():
    print('--- F5 pulp.lpSum_vars_coefs()')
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
    print(pulp.lpSum_vars_coefs([(x, 2), (y, 3)]))


# ==========================================================================
# F6  LpAffineExpression.from_dict()
#   Structure: pulp.LpAffineExpression.from_dict({var: coef, …},
#   constant=0.0)
#   Meaning:   Expression from a dict of coefficients.
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F6():
    print('--- F6 LpAffineExpression.from_dict()')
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
    print(pulp.LpAffineExpression.from_dict({x: 2, y: 3}, constant=4))


# ==========================================================================
# F7  LpAffineExpression.from_list()
#   Structure: pulp.LpAffineExpression.from_list([(var, coef), …],
#   constant=0.0)
#   Meaning:   Expression from a list of pairs.
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F7():
    print('--- F7 LpAffineExpression.from_list()')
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
    print(pulp.LpAffineExpression.from_list([(x, 1), (y, -1)]))


# ==========================================================================
# F8  from_variable / from_constant / empty
#   Structure: LpAffineExpression.from_variable(v)  .from_constant(k)
#   .empty()
#   Meaning:   An expression containing one variable, only a constant, or
#   nothing (to add terms to).
# ==========================================================================
def entry_F8():
    print('--- F8 from_variable / from_constant / empty')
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
    e = pulp.LpAffineExpression.empty()
    e += 2*x
    print(e, "|", pulp.LpAffineExpression.from_constant(5))


# ==========================================================================
# F9  e.constant
#   Structure: e.constant
#   Meaning:   The constant term of an expression.
#   Returns:   float
# ==========================================================================
def entry_F9():
    print('--- F9 e.constant')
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
    print((3*x + 7).constant)


# ==========================================================================
# F10  e.items() / keys() / values()
#   Structure: e.items()   e.keys()   e.values()
#   Meaning:   The (variable, coefficient) pairs, the variables, and the
#   coefficients.
#   Returns:   list
# ==========================================================================
def entry_F10():
    print('--- F10 e.items() / keys() / values()')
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
    e = 3*x + 2*y
    print([(v.name, k) for v, k in e.items()])


# ==========================================================================
# F11  e.get()
#   Structure: e.get(variable, default=None)
#   Meaning:   The coefficient of one variable in the expression.
#   Returns:   float | None
# ==========================================================================
def entry_F11():
    print('--- F11 e.get()')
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
    print((3*x + 2*y).get(y))


# ==========================================================================
# F12  e.value()
#   Structure: e.value()   or   pulp.value(e)
#   Meaning:   The expression's value at the current solution.
#   Returns:   float | None
# ==========================================================================
def entry_F12():
    print('--- F12 e.value()')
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
    print((x + y).value())


# ==========================================================================
# F13  e.copy()
#   Structure: e.copy()
#   Meaning:   An independent copy of the expression.
#   Returns:   LpAffineExpression
# ==========================================================================
def entry_F13():
    print('--- F13 e.copy()')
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
    e = x + y
    f = e.copy()
    f += x
    print(e, "|", f)


# ==========================================================================
# F14  e.addInPlace() / subInPlace()
#   Structure: e.addInPlace(other)   e.subInPlace(other)
#   Meaning:   Add or subtract in place (what += and -= do), accepting
#   variables, expressions, numbers or lists.
# ==========================================================================
def entry_F14():
    print('--- F14 e.addInPlace() / subInPlace()')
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
    e = x + y
    e.addInPlace([x, 2*y])
    print(e)


# ==========================================================================
# F15  e.isNumericalConstant()
#   Structure: e.isNumericalConstant()
#   Meaning:   True if the expression contains no variables.
#   Returns:   bool
# ==========================================================================
def entry_F15():
    print('--- F15 e.isNumericalConstant()')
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
    print((x - x + 3).isNumericalConstant())


if __name__ == "__main__":
    entry_F1()
    entry_F2()
    entry_F3()
    entry_F4()
    entry_F5()
    entry_F6()
    entry_F7()
    entry_F8()
    entry_F9()
    entry_F10()
    entry_F11()
    entry_F12()
    entry_F13()
    entry_F14()
    entry_F15()
