"""
Syntax reference, group C: Saving, loading and exporting models
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Files let you inspect a model, send it to another solver, or rebuild it
later.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python C_saving_loading_and_exporting_models.py
"""

# ==========================================================================
# C1  prob.writeLP()
#   Structure: prob.writeLP(filename, writeSOS=1, mip=True, max_length=100)
#   Meaning:   Writes the model as an LP file: plain text that is easy to
#   read and accepted by most solvers.
# ==========================================================================
def entry_C1():
    print('--- C1 prob.writeLP()')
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
    prob.writeLP("demo.lp")
    print(open("demo.lp").read().splitlines()[0])


# ==========================================================================
# C2  prob.writeMPS()
#   Structure: prob.writeMPS(filename, mpsSense=0, rename=False, mip=True)
#   Meaning:   Writes the model as an MPS file, the classic exchange and
#   benchmark format.
# ==========================================================================
def entry_C2():
    print('--- C2 prob.writeMPS()')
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
    prob.writeMPS("demo.mps")
    print(open("demo.mps").readline().strip())


# ==========================================================================
# C3  prob.toDict() / toJson()
#   Structure: prob.toDict()   prob.toJson(filename)
#   Meaning:   The complete model (and current values) as a Python dict or a
#   JSON file. Use these instead of pickling, which PuLP 4 does not support.
# ==========================================================================
def entry_C3():
    print('--- C3 prob.toDict() / toJson()')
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
    d = prob.toDict()
    print(list(d)[:4])
    prob.toJson("demo.json")


# ==========================================================================
# C4  LpProblem.fromDict() / fromJson()
#   Structure: variables, prob = pulp.LpProblem.fromJson(filename)   (or
#   .fromDict(d))
#   Meaning:   Rebuilds a saved problem. Returns a dict of its variables (by
#   name) and the problem.
#   Returns:   (dict, LpProblem)
# ==========================================================================
def entry_C4():
    print('--- C4 LpProblem.fromDict() / fromJson()')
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
    prob.toJson("demo.json")
    vs, p2 = pulp.LpProblem.fromJson("demo.json")
    print(p2.name, sorted(vs)[:3])


# ==========================================================================
# C5  LpProblem.fromMPS()
#   Structure: variables, prob = pulp.LpProblem.fromMPS(filename,
#   sense=pulp.LpMinimize)
#   Meaning:   Reads an MPS file, e.g. a benchmark instance from MIPLIB.
#   Returns:   (dict, LpProblem)
# ==========================================================================
def entry_C5():
    print('--- C5 LpProblem.fromMPS()')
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
    prob.writeMPS("demo.mps")
    vs, p3 = pulp.LpProblem.fromMPS("demo.mps", pulp.LpMaximize)
    print(p3.numVariables())


# ==========================================================================
# C6  to_dict / to_json / from_dict / from_json
#   Structure: prob.to_dict()  prob.to_json(f)  LpProblem.from_dict(d)
#   LpProblem.from_json(f)
#   Meaning:   Snake-case aliases of the four methods above; identical
#   behaviour.
# ==========================================================================
def entry_C6():
    print('--- C6 to_dict / to_json / from_dict / from_json')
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
    print(len(prob.to_dict()) == len(prob.toDict()))


if __name__ == "__main__":
    entry_C1()
    entry_C2()
    entry_C3()
    entry_C4()
    entry_C5()
    entry_C6()
