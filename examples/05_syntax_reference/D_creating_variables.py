"""
Syntax reference, group D: Creating variables
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

In PuLP 4, variables are created through the problem. lowBound/upBound =
None means no bound.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python D_creating_variables.py
"""

# ==========================================================================
# D1  prob.add_variable()
#   Structure: prob.add_variable(name, lowBound=None, upBound=None,
#   cat="Continuous")
#   Meaning:   Creates one decision variable that belongs to prob. Arguments
#   can be given by position: name, lowBound, upBound, cat.
#   Returns:   LpVariable
#   Note:      Without lowBound=0 a variable may be negative.
# ==========================================================================
def entry_D1():
    print('--- D1 prob.add_variable()')
    import pulp
    m = pulp.LpProblem("m")
    q = m.add_variable("q", 0, 50, cat="Integer")
    print(q.name, q.lowBound, q.upBound, q.cat)


# ==========================================================================
# D2  free variable
#   Structure: prob.add_variable(name)
#   Meaning:   No bounds at all: the variable may take any value, positive
#   or negative (e.g. a regression intercept or a net flow).
# ==========================================================================
def entry_D2():
    print('--- D2 free variable')
    import pulp
    m = pulp.LpProblem("m")
    f = m.add_variable("f")
    print(f.lowBound, f.upBound, f.isFree())


# ==========================================================================
# D3  binary variable
#   Structure: prob.add_variable(name, cat=pulp.LpBinary)
#   Meaning:   A 0/1 variable for yes/no decisions. Reported with cat ==
#   "Integer"; test it with isBinary().
# ==========================================================================
def entry_D3():
    print('--- D3 binary variable')
    import pulp
    m = pulp.LpProblem("m")
    b = m.add_variable("open", cat=pulp.LpBinary)
    print(b.lowBound, b.upBound, b.isBinary())


# ==========================================================================
# D4  prob.add_variable_dicts() — one index
#   Structure: prob.add_variable_dicts(name, index_list, lowBound=None,
#   upBound=None, cat="Continuous")
#   Meaning:   One variable per index value, returned as a dict: v["rice"].
#   Names are name_index.
#   Returns:   dict
# ==========================================================================
def entry_D4():
    print('--- D4 prob.add_variable_dicts() — one index')
    import pulp
    m = pulp.LpProblem("m")
    v = m.add_variable_dicts("serv", ["rice", "milk"], 0)
    print(v)


# ==========================================================================
# D5  prob.add_variable_dicts() — several indices
#   Structure: prob.add_variable_dicts(name, (list1, list2, …), lowBound,
#   upBound, cat)
#   Meaning:   A tuple of index lists gives a nested dict: s["P1"]["A"].
#   s["P1"] is then the dict of all variables for P1.
#   Returns:   nested dict
# ==========================================================================
def entry_D5():
    print('--- D5 prob.add_variable_dicts() — several indices')
    import pulp
    m = pulp.LpProblem("m")
    s = m.add_variable_dicts("ship", (["P1", "P2"], ["A", "B"]), 0)
    print(s["P1"])


# ==========================================================================
# D6  prob.add_variable_dict()
#   Structure: prob.add_variable_dict(name, (list1, list2, …), lowBound,
#   upBound, cat)
#   Meaning:   A flat dict keyed by tuples of every combination: a[("P1",
#   "A")], or simply a["P1", "A"]. Easy to loop over with .items().
#   Returns:   dict[tuple, LpVariable]
# ==========================================================================
def entry_D6():
    print('--- D6 prob.add_variable_dict()')
    import pulp
    m = pulp.LpProblem("m")
    a = m.add_variable_dict("a", (["P1", "P2"], ["A", "B"]), 0)
    print(list(a)[:2])


# ==========================================================================
# D7  prob.add_variable_matrix()
#   Structure: prob.add_variable_matrix(name, (range1, range2, …), lowBound,
#   upBound, cat)
#   Meaning:   Nested lists accessed by position: mtx[i][j]. Handy with
#   NumPy-style code.
#   Returns:   list of lists
# ==========================================================================
def entry_D7():
    print('--- D7 prob.add_variable_matrix()')
    import pulp
    m = pulp.LpProblem("m")
    mtx = m.add_variable_matrix("m", (range(2), range(3)), 0)
    print(mtx[1][2])


# ==========================================================================
# D8  dict comprehension
#   Structure: {key: prob.add_variable(f"x_{key}", lo, up[key]) for key in
#   keys}
#   Meaning:   Builds a family with a different bound per variable, clean
#   names, or only for the index combinations that exist (sparse models).
# ==========================================================================
def entry_D8():
    print('--- D8 dict comprehension')
    import pulp
    m = pulp.LpProblem("m")
    cap = {("A", "B"): 300, ("B", "C"): 120}
    link = {(i, j): m.add_variable(f"f_{i}_{j}", 0, u)
            for (i, j), u in cap.items()}
    print(link["B", "C"].upBound)


# ==========================================================================
# D9  prob.add_column()
#   Structure: prob.add_column(name, lowBound=None, upBound=None,
#   cat="Continuous", obj=0.0, coefficients={constraint: coef})
#   Meaning:   Creates a variable and inserts it into existing constraints
#   and the objective in one step (column-wise modelling, column
#   generation).
#   Returns:   LpVariable
# ==========================================================================
def entry_D9():
    print('--- D9 prob.add_column()')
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
    col = prob.add_column("new", 0, obj=1.5, coefficients={c: 1})
    print(c)


# ==========================================================================
# D10  prob.add_sos_group()
#   Structure: prob.add_sos_group(kind, name, {variable: weight})
#   Meaning:   Declares a special ordered set (SOS1/SOS2) for solvers that
#   support it; kind comes from PuLP's internal SosKind enumeration. Binary
#   formulations work with every solver.
# ==========================================================================
def entry_D10():
    print('--- D10 prob.add_sos_group()')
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
    print(hasattr(prob, "add_sos_group"), prob.has_sos())


if __name__ == "__main__":
    entry_D1()
    entry_D2()
    entry_D3()
    entry_D4()
    entry_D5()
    entry_D6()
    entry_D7()
    entry_D8()
    entry_D9()
    entry_D10()
