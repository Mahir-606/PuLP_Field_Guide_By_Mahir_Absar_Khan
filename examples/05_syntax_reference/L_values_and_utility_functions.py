"""
Syntax reference, group L: Values and utility functions
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Helpers for reading values and preparing data.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python L_values_and_utility_functions.py
"""

# ==========================================================================
# L1  pulp.value()
#   Structure: pulp.value(x)
#   Meaning:   Value of a variable, expression or number (numbers are
#   returned unchanged). The usual way to read the objective:
#   pulp.value(prob.objective).
#   Returns:   float | None
# ==========================================================================
def entry_L1():
    print('--- L1 pulp.value()')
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
    print(pulp.value(prob.objective), pulp.value(7))


# ==========================================================================
# L2  pulp.valueOrDefault()
#   Structure: pulp.valueOrDefault(x)
#   Meaning:   Like value, but returns a default instead of None.
#   Returns:   float
# ==========================================================================
def entry_L2():
    print('--- L2 pulp.valueOrDefault()')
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
    print(pulp.valueOrDefault(x))


# ==========================================================================
# L3  pulp.makeDict()
#   Structure: pulp.makeDict([keys1, keys2, …], nested_list, default=None)
#   Meaning:   Turns a table (nested lists) into a nested dict keyed by the
#   given labels.
# ==========================================================================
def entry_L3():
    print('--- L3 pulp.makeDict()')
    import pulp
    cost = pulp.makeDict([["A", "B"], ["c1", "c2"]], [[1, 2], [3, 4]])
    print(cost)


# ==========================================================================
# L4  pulp.splitDict()
#   Structure: pulp.splitDict({key: [v1, v2, …], …})
#   Meaning:   Splits a dict of lists into several dicts, one per position.
# ==========================================================================
def entry_L4():
    print('--- L4 pulp.splitDict()')
    import pulp
    cost, cap = pulp.splitDict({"A": [4, 100], "B": [6, 80]})
    print(cost, cap)


# ==========================================================================
# L5  pulp.read_table()
#   Structure: pulp.read_table(text, type, transpose=False)
#   Meaning:   Parses a whitespace table typed as a string into a dict keyed
#   by (row, column).
# ==========================================================================
def entry_L5():
    print('--- L5 pulp.read_table()')
    import pulp
    t = """
       c1 c2
    A  1  2
    B  3  4
    """
    print(pulp.read_table(t, int))


# ==========================================================================
# L6  pulp.allcombinations() / allpermutations()
#   Structure: pulp.allcombinations(items, k)   pulp.allpermutations(items,
#   k)
#   Meaning:   All combinations (or permutations) of size 1 up to k, e.g. to
#   enumerate subsets for cuts.
# ==========================================================================
def entry_L6():
    print('--- L6 pulp.allcombinations() / allpermutations()')
    import pulp
    print(list(pulp.allcombinations(["a", "b", "c"], 2)))


# ==========================================================================
# L7  pulp.EPS
#   Structure: pulp.EPS
#   Meaning:   PuLP's default small tolerance (1e-07).
# ==========================================================================
def entry_L7():
    print('--- L7 pulp.EPS')
    import pulp
    print(pulp.EPS)


if __name__ == "__main__":
    entry_L1()
    entry_L2()
    entry_L3()
    entry_L4()
    entry_L5()
    entry_L6()
    entry_L7()
