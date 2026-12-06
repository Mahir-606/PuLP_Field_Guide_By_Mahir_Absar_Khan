"""
Syntax reference, group H: Solving
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

solve() sends the model to a solver and returns an LpSolveStats object.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python H_solving.py
"""

# ==========================================================================
# H1  prob.solve()
#   Structure: stats = prob.solve()
#   Meaning:   Solves with the default solver (CBC if installed) and prints
#   its log.
#   Returns:   LpSolveStats
# ==========================================================================
def entry_H1():
    print('--- H1 prob.solve()')
    import pulp
    m = pulp.LpProblem("m", pulp.LpMaximize)
    v = m.add_variable("v", 0, 3)
    m += v
    st = m.solve(pulp.COIN_CMD(msg=False))
    print(st.status_str, v.value())


# ==========================================================================
# H2  prob.solve(solver)
#   Structure: stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))
#   Meaning:   Solves with a chosen, configured solver object. Being
#   explicit is best for reproducible research.
#   Returns:   LpSolveStats
# ==========================================================================
def entry_H2():
    print('--- H2 prob.solve(solver)')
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
    stats = prob.solve(pulp.HiGHS(msg=False))
    print(stats.solver, stats.status_str)


# ==========================================================================
# H3  prob.resolve()
#   Structure: stats = prob.resolve(solver=None)
#   Meaning:   Re-solves after changes (for most solvers the same as solve).
#   Returns:   LpSolveStats
# ==========================================================================
def entry_H3():
    print('--- H3 prob.resolve()')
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
    c.changeRHS(6)
    print(prob.resolve(pulp.COIN_CMD(msg=False)).objective)


# ==========================================================================
# H4  prob.sequentialSolve()
#   Structure: prob.sequentialSolve([obj1, obj2, …], absoluteTols=None,
#   relativeTols=None, solver=None)
#   Meaning:   Lexicographic optimization: best obj1; then best obj2 while
#   keeping obj1 at its optimum; and so on. Adds the holding constraints to
#   the problem.
#   Returns:   list[LpSolveStats]
# ==========================================================================
def entry_H4():
    print('--- H4 prob.sequentialSolve()')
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
    res = prob.sequentialSolve([3*x + 2*y, x],
                               solver=pulp.COIN_CMD(msg=False))
    print([r.status_str for r in res], x.value())


# ==========================================================================
# H5  pulp.COIN_CMD()
#   Structure: pulp.COIN_CMD(msg=True, timeLimit=None, gapRel=None,
#   gapAbs=None, threads=None, warmStart=False, presolve=None, cuts=None,
#   strong=None, maxNodes=None, randomSeed=None, options=None,
#   keepFiles=False, logPath=None, path=None, mip=True, timeMode="elapsed")
#   Meaning:   The CBC solver (install with pip install "pulp[cbc]").
#   Replaces PuLP 2.x/3.x PULP_CBC_CMD.
#   Returns:   solver
# ==========================================================================
def entry_H5():
    print('--- H5 pulp.COIN_CMD()')
    import pulp
    s = pulp.COIN_CMD(msg=False, timeLimit=30, gapRel=0.01)
    print(s.toDict())


# ==========================================================================
# H6  pulp.HiGHS()
#   Structure: pulp.HiGHS(msg=True, timeLimit=None, gapRel=None,
#   gapAbs=None, threads=None, warmStart=False, logPath=None, mip=True,
#   **highs_options)
#   Meaning:   The HiGHS solver through its Python package (pip install
#   highspy). Fast; duals use the textbook sign.
#   Returns:   solver
# ==========================================================================
def entry_H6():
    print('--- H6 pulp.HiGHS()')
    import pulp
    print(pulp.HiGHS(msg=False).available())


# ==========================================================================
# H7  pulp.HiGHS_CMD()
#   Structure: pulp.HiGHS_CMD(msg=True, timeLimit=None, gapRel=None,
#   gapAbs=None, threads=None, options=None, path=None)
#   Meaning:   HiGHS through its command-line program.
# ==========================================================================
def entry_H7():
    print('--- H7 pulp.HiGHS_CMD()')
    import pulp
    print(pulp.HiGHS_CMD().name)


# ==========================================================================
# H8  pulp.GLPK_CMD()
#   Structure: pulp.GLPK_CMD(msg=True, timeLimit=None, options=None,
#   path=None)
#   Meaning:   The GLPK solver (needs the glpsol program).
# ==========================================================================
def entry_H8():
    print('--- H8 pulp.GLPK_CMD()')
    import pulp
    print(pulp.GLPK_CMD(msg=False).name)


# ==========================================================================
# H9  other solver classes
#   Structure: pulp.SCIP_PY()  pulp.SCIP_CMD()  pulp.CPSAT()  pulp.GLOP()
#   pulp.GUROBI()  pulp.GUROBI_CMD()  pulp.CPLEX_PY()  pulp.CPLEX_CMD()
#   pulp.XPRESS_PY()  pulp.MOSEK()  pulp.COPT()
#   Meaning:   Interfaces to SCIP, OR-Tools (CP-SAT, GLOP), Gurobi, CPLEX,
#   Xpress, MOSEK and COPT. Same solve(solver) usage; the solver package and
#   any licence must be installed.
# ==========================================================================
def entry_H9():
    print('--- H9 other solver classes')
    import pulp
    print(pulp.GUROBI(msg=False).available())


# ==========================================================================
# H10  pulp.listSolvers()
#   Structure: pulp.listSolvers(onlyAvailable=False)
#   Meaning:   Names of solver interfaces; with onlyAvailable=True, only
#   those installed and working on this machine.
#   Returns:   list[str]
# ==========================================================================
def entry_H10():
    print('--- H10 pulp.listSolvers()')
    import pulp
    print(pulp.listSolvers(onlyAvailable=True))


# ==========================================================================
# H11  pulp.getSolver()
#   Structure: pulp.getSolver("SolverName", **options)
#   Meaning:   Creates a solver from its name, e.g. from a configuration
#   file or command-line argument.
# ==========================================================================
def entry_H11():
    print('--- H11 pulp.getSolver()')
    import pulp
    s = pulp.getSolver("COIN_CMD", msg=False, timeLimit=5)
    print(type(s).__name__, s.timeLimit)


# ==========================================================================
# H12  solver.available()
#   Structure: solver.available()
#   Meaning:   Whether the solver can run here (truthy, e.g. the
#   executable's path) or not (False).
# ==========================================================================
def entry_H12():
    print('--- H12 solver.available()')
    import pulp
    print(bool(pulp.COIN_CMD().available()))


# ==========================================================================
# H13  solver.toDict() / getSolverFromDict()
#   Structure: solver.toDict()   solver.toJson(f)
#   pulp.getSolverFromDict(d)   pulp.getSolverFromJson(f)
#   Meaning:   Save solver settings with your results and recreate the
#   identical solver later.
# ==========================================================================
def entry_H13():
    print('--- H13 solver.toDict() / getSolverFromDict()')
    import pulp
    d = pulp.COIN_CMD(msg=False, timeLimit=9).toDict()
    print(pulp.getSolverFromDict(d).timeLimit)


if __name__ == "__main__":
    entry_H1()
    entry_H2()
    entry_H3()
    entry_H4()
    entry_H5()
    entry_H6()
    entry_H7()
    entry_H8()
    entry_H9()
    entry_H10()
    entry_H11()
    entry_H12()
    entry_H13()
