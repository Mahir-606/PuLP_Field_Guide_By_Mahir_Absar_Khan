"""
Syntax reference, group J: Results: the LpSolveStats object
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Returned by solve(). Check has_solution before reading values.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python J_results_the_lpsolvestats_object.py
"""

# ==========================================================================
# J1  stats.status
#   Structure: stats.status
#   Meaning:   Why the solver stopped, as an LpSolveStatus member (an
#   integer enum).
#   Returns:   LpSolveStatus
# ==========================================================================
def entry_J1():
    print('--- J1 stats.status')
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
    print(stats.status, int(stats.status))


# ==========================================================================
# J2  stats.status_str
#   Structure: stats.status_str
#   Meaning:   The status as readable text: Optimal, Infeasible, TimeLimit,
#   …
#   Returns:   str
# ==========================================================================
def entry_J2():
    print('--- J2 stats.status_str')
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
    print(stats.status_str)


# ==========================================================================
# J3  stats.has_solution
#   Structure: stats.has_solution
#   Meaning:   True whenever a feasible solution is available, whatever the
#   stop reason. Check this first.
#   Returns:   bool
# ==========================================================================
def entry_J3():
    print('--- J3 stats.has_solution')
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
    print(stats.has_solution)


# ==========================================================================
# J4  stats.objective
#   Structure: stats.objective
#   Meaning:   Objective value of the returned solution.
#   Returns:   float | None
# ==========================================================================
def entry_J4():
    print('--- J4 stats.objective')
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
    print(stats.objective)


# ==========================================================================
# J5  stats.best_bound
#   Structure: stats.best_bound
#   Meaning:   Proven bound on the optimal value, for MIPs (None for pure
#   LPs).
#   Returns:   float | None
# ==========================================================================
def entry_J5():
    print('--- J5 stats.best_bound')
    import pulp, random
    random.seed(1)
    k = pulp.LpProblem("knap", pulp.LpMaximize)
    b = k.add_variable_dicts("b", range(25), cat="Binary")
    wt = [random.randint(5, 40) for _ in range(25)]
    k += pulp.lpSum((wt[i] + random.randint(0, 9)) * b[i] for i in range(25))
    k += pulp.lpSum(wt[i] * b[i] for i in range(25)) <= 151
    st = k.solve(pulp.COIN_CMD(msg=False))
    print(st.objective, st.best_bound)


# ==========================================================================
# J6  stats.gap_rel / gap_abs
#   Structure: stats.gap_rel   stats.gap_abs
#   Meaning:   Relative and absolute optimality gap at the end, for MIPs (0
#   = proven optimal; None for pure LPs).
#   Returns:   float | None
# ==========================================================================
def entry_J6():
    print('--- J6 stats.gap_rel / gap_abs')
    import pulp, random
    random.seed(1)
    k = pulp.LpProblem("knap", pulp.LpMaximize)
    b = k.add_variable_dicts("b", range(25), cat="Binary")
    wt = [random.randint(5, 40) for _ in range(25)]
    k += pulp.lpSum((wt[i] + random.randint(0, 9)) * b[i] for i in range(25))
    k += pulp.lpSum(wt[i] * b[i] for i in range(25)) <= 151
    st = k.solve(pulp.COIN_CMD(msg=False))
    print(st.gap_rel, st.gap_abs)


# ==========================================================================
# J7  stats.time / cpu_time
#   Structure: stats.time   stats.cpu_time
#   Meaning:   Wall-clock and CPU seconds.
#   Returns:   float
# ==========================================================================
def entry_J7():
    print('--- J7 stats.time / cpu_time')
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
    print(round(stats.time, 3) >= 0)


# ==========================================================================
# J8  stats.solver / solver_version
#   Structure: stats.solver   stats.solver_version
#   Meaning:   Which solver ran (and its version, when reported).
#   Returns:   str
# ==========================================================================
def entry_J8():
    print('--- J8 stats.solver / solver_version')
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
    print(stats.solver)


# ==========================================================================
# J9  stats.num_variables / num_constraints / is_mip
#   Structure: stats.num_variables  stats.num_constraints  stats.is_mip
#   Meaning:   Size and type of the model that was solved.
# ==========================================================================
def entry_J9():
    print('--- J9 stats.num_variables / num_constraints / is_mip')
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
    print(stats.num_variables, stats.num_constraints, stats.is_mip)


# ==========================================================================
# J10  stats.nodes / root_time / solver_status
#   Structure: stats.nodes  stats.root_time  stats.solver_status  stats.logs
#   Meaning:   Extra details parsed from the solver log (CBC, CPLEX, Gurobi,
#   CP-SAT), including the solver's own status message.
# ==========================================================================
def entry_J10():
    print('--- J10 stats.nodes / root_time / solver_status')
    import pulp, random
    random.seed(1)
    k = pulp.LpProblem("knap", pulp.LpMaximize)
    b = k.add_variable_dicts("b", range(25), cat="Binary")
    wt = [random.randint(5, 40) for _ in range(25)]
    k += pulp.lpSum((wt[i] + random.randint(0, 9)) * b[i] for i in range(25))
    k += pulp.lpSum(wt[i] * b[i] for i in range(25)) <= 151
    st = k.solve(pulp.COIN_CMD(msg=False))
    print(st.solver_status, "| nodes:", st.nodes)


# ==========================================================================
# J11  stats.toDict() / toJson()
#   Structure: stats.toDict()   stats.toJson(filename)
#   Meaning:   All statistics as a dict or JSON file, for experiment logs.
#   Returns:   dict
# ==========================================================================
def entry_J11():
    print('--- J11 stats.toDict() / toJson()')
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
    print(sorted(stats.toDict())[:5])


# ==========================================================================
# J12  print(stats)
#   Structure: print(stats)
#   Meaning:   A one-line summary of the solve.
# ==========================================================================
def entry_J12():
    print('--- J12 print(stats)')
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
    print(stats)


if __name__ == "__main__":
    entry_J1()
    entry_J2()
    entry_J3()
    entry_J4()
    entry_J5()
    entry_J6()
    entry_J7()
    entry_J8()
    entry_J9()
    entry_J10()
    entry_J11()
    entry_J12()
