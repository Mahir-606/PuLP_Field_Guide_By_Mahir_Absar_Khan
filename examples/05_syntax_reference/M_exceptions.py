"""
Syntax reference, group M: Exceptions
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

What PuLP raises and the usual causes.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python M_exceptions.py
"""

# ==========================================================================
# M1  pulp.PulpError
#   Structure: pulp.PulpError
#   Meaning:   General PuLP error: no solver available, repeated variable or
#   constraint names, invalid model operations.
# ==========================================================================
def entry_M1():
    print('--- M1 pulp.PulpError')
    import pulp
    m = pulp.LpProblem("m")
    a = m.add_variable("v", 0)
    b = m.add_variable("v", 0)
    m += a + b
    try:
        m.solve(pulp.COIN_CMD(msg=False))
    except pulp.PulpError as err:
        print(type(err).__name__, err)


# ==========================================================================
# M2  pulp.PulpSolverError
#   Structure: pulp.PulpSolverError
#   Meaning:   A solver failed to run (e.g. its program is missing) or
#   returned something PuLP could not read.
# ==========================================================================
def entry_M2():
    print('--- M2 pulp.PulpSolverError')
    import pulp
    print(issubclass(pulp.PulpSolverError, Exception))


# ==========================================================================
# M3  TypeError (non-linear)
#   Structure: x * y   abs(x)   x ** 2   3 / x   x < 3
#   Meaning:   Raised immediately for operations that are not linear. See
#   Chapter 8 for linear reformulations.
# ==========================================================================
def entry_M3():
    print('--- M3 TypeError (non-linear)')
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
    try:
        x * y
    except TypeError as e:
        print(e)


if __name__ == "__main__":
    entry_M1()
    entry_M2()
    entry_M3()
