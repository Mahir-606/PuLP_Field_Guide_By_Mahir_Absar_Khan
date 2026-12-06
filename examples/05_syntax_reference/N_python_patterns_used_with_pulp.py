"""
Syntax reference, group N: Python patterns used with PuLP
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Plain Python that appears in almost every model.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python N_python_patterns_used_with_pulp.py
"""

# ==========================================================================
# N1  generator inside lpSum
#   Structure: pulp.lpSum(expr for i in I)   pulp.lpSum(expr for i in I for
#   j in J if cond)
#   Meaning:   Express Σ over one or more index sets, optionally filtered.
# ==========================================================================
def entry_N1():
    print('--- N1 generator inside lpSum')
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
    print(pulp.lpSum(X[i] for i in items if i != "b"))


# ==========================================================================
# N2  loop for "for all" constraints
#   Structure: for i in I:
#       prob += …, f"name_{i}"
#   Meaning:   One constraint per index value.
# ==========================================================================
def entry_N2():
    print('--- N2 loop for "for all" constraints')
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
        prob += X[i] >= 0.5, f"min_{i}"
    print(prob.numConstraints())


# ==========================================================================
# N3  dict comprehension for data
#   Structure: {(i, j): table[a][b] for a, i in enumerate(I) for b, j in
#   enumerate(J)}
#   Meaning:   Turn a table (list of rows) into a dict keyed by index pairs.
# ==========================================================================
def entry_N3():
    print('--- N3 dict comprehension for data')
    import pulp
    I, J = ["P1", "P2"], ["A", "B"]
    rows = [[4, 6], [5, 3]]
    cost = {(i, j): rows[a][b] for a, i in enumerate(I)
            for b, j in enumerate(J)}
    print(cost)


# ==========================================================================
# N4  dict(zip())
#   Structure: dict(zip(keys, values))
#   Meaning:   Pair two parallel lists into a lookup table.
# ==========================================================================
def entry_N4():
    print('--- N4 dict(zip())')
    import pulp
    print(dict(zip(["Jan", "Feb"], [100, 120])))


# ==========================================================================
# N5  previous period
#   Structure: prev = I[t-1] if t > 0 else start
#   Meaning:   The standard pattern for inventory or state linking across
#   periods.
# ==========================================================================
def entry_N5():
    print('--- N5 previous period')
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
    start, T = 5, range(3)
    I_ = {t: prob.add_variable(f"inv{t}", 0) for t in T}
    prev = [I_[t-1] if t > 0 else start for t in T]
    print(prev)


# ==========================================================================
# N6  wrap-around index
#   Structure: (t - 1) % n
#   Meaning:   Cyclic schedules: the period before 0 is n − 1.
# ==========================================================================
def entry_N6():
    print('--- N6 wrap-around index')
    import pulp
    print([(t - 1) % 6 for t in range(6)])


# ==========================================================================
# N7  itertools
#   Structure: itertools.product(I, J)   itertools.combinations(S, 2)
#   itertools.permutations(S, 2)
#   Meaning:   All pairs, unordered pairs, or ordered pairs: handy for
#   routing and sequencing constraints.
# ==========================================================================
def entry_N7():
    print('--- N7 itertools')
    import pulp
    import itertools
    print(list(itertools.combinations("abc", 2)))


# ==========================================================================
# N8  defaultdict(list)
#   Structure: groups = collections.defaultdict(list)
#   Meaning:   Group variables by an index once, instead of filtering a big
#   list inside every constraint (much faster for large models).
# ==========================================================================
def entry_N8():
    print('--- N8 defaultdict(list)')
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
    import collections
    g = collections.defaultdict(list)
    for i in items:
        g[w[i] > 1].append(X[i])
    print({k: len(v) for k, v in g.items()})


# ==========================================================================
# N9  reading results safely
#   Structure: v.value() > 0.5   abs(v.value()) > 1e-6   round(v.value())
#   Meaning:   Compare with tolerances, never == 1 or == 0: solvers work in
#   floating point.
# ==========================================================================
def entry_N9():
    print('--- N9 reading results safely')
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
    print([i for i in items if X[i].value() > 1e-6])


# ==========================================================================
# N10  results to pandas
#   Structure: pd.DataFrame([{"key": k, "value": v.value()} for k, v in
#   X.items()])
#   Meaning:   Collect variable values into a DataFrame for analysis, plots
#   and export.
# ==========================================================================
def entry_N10():
    print('--- N10 results to pandas')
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
    import pandas as pd
    df = pd.DataFrame([{"item": k, "qty": v.value()} for k, v in X.items()])
    print(df.to_string(index=False))


if __name__ == "__main__":
    entry_N1()
    entry_N2()
    entry_N3()
    entry_N4()
    entry_N5()
    entry_N6()
    entry_N7()
    entry_N8()
    entry_N9()
    entry_N10()
