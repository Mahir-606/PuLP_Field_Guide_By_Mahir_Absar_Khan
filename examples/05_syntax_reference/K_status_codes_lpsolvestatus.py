"""
Syntax reference, group K: Status codes: LpSolveStatus
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Compare with stats.status == pulp.LpSolveStatus.Optimal. A robust success
test: stats.has_solution and (stats.status == pulp.LpSolveStatus.Optimal or
(stats.gap_rel or 0) <= 1e-6).

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python K_status_codes_lpsolvestatus.py
"""

# ==========================================================================
# K1  Optimal (1)
#   Structure: pulp.LpSolveStatus.Optimal
#   Meaning:   Proven optimal.
# ==========================================================================
def entry_K1():
    print('--- K1 Optimal (1)')
    import pulp
    print(int(pulp.LpSolveStatus.Optimal))


# ==========================================================================
# K2  NotSolved (0)
#   Structure: pulp.LpSolveStatus.NotSolved
#   Meaning:   Not solved yet, or the solve did not finish.
# ==========================================================================
def entry_K2():
    print('--- K2 NotSolved (0)')
    import pulp
    print(int(pulp.LpSolveStatus.NotSolved))


# ==========================================================================
# K3  Infeasible (−1)
#   Structure: pulp.LpSolveStatus.Infeasible
#   Meaning:   No solution satisfies all constraints.
# ==========================================================================
def entry_K3():
    print('--- K3 Infeasible (−1)')
    import pulp
    m = pulp.LpProblem("m")
    v = m.add_variable("v", 0)
    m += v
    m += v >= 5
    m += v <= 3
    print(m.solve(pulp.COIN_CMD(msg=False)).status_str)


# ==========================================================================
# K4  Unbounded (−2)
#   Structure: pulp.LpSolveStatus.Unbounded
#   Meaning:   The objective can improve without limit; usually a missing
#   constraint or bound.
# ==========================================================================
def entry_K4():
    print('--- K4 Unbounded (−2)')
    import pulp
    m = pulp.LpProblem("m", pulp.LpMaximize)
    v = m.add_variable("v", 0)
    m += v
    m += v >= 1
    print(m.solve(pulp.COIN_CMD(msg=False)).status_str)


# ==========================================================================
# K5  Undefined (−3)
#   Structure: pulp.LpSolveStatus.Undefined
#   Meaning:   The solver could not decide (often numerical trouble).
# ==========================================================================
def entry_K5():
    print('--- K5 Undefined (−3)')
    import pulp
    print(int(pulp.LpSolveStatus.Undefined))


# ==========================================================================
# K6  TimeLimit (−4)
#   Structure: pulp.LpSolveStatus.TimeLimit
#   Meaning:   Stopped at the time limit; check has_solution and the gap.
# ==========================================================================
def entry_K6():
    print('--- K6 TimeLimit (−4)')
    import pulp
    print(int(pulp.LpSolveStatus.TimeLimit))


# ==========================================================================
# K7  GapLimit (−7)
#   Structure: pulp.LpSolveStatus.GapLimit
#   Meaning:   Stopped because the gap tolerance was met. With CBC in 4.3.1
#   this also appears for "optimal within tolerance", even at gap 0.
# ==========================================================================
def entry_K7():
    print('--- K7 GapLimit (−7)')
    import pulp
    print(int(pulp.LpSolveStatus.GapLimit))


# ==========================================================================
# K8  other limits
#   Structure: MemoryLimit (−5)  NodeLimit (−6)  IterationLimit (−8)
#   SolutionLimit (−9)  Interrupted (−10)  Stopped (−11)  NumericalError
#   (−12)
#   Meaning:   Other stop reasons; a solution may or may not be available.
# ==========================================================================
def entry_K8():
    print('--- K8 other limits')
    import pulp
    print([s.name for s in pulp.LpSolveStatus][-4:])


if __name__ == "__main__":
    entry_K1()
    entry_K2()
    entry_K3()
    entry_K4()
    entry_K5()
    entry_K6()
    entry_K7()
    entry_K8()
