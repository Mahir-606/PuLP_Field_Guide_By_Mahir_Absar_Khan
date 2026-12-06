"""
Syntax reference, group I: Solver options (keyword arguments)
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference (Appendix B)
Author: Mahir Absar Khan

Pass these when creating a solver object, e.g. pulp.COIN_CMD(msg=False,
timeLimit=60). Not every solver accepts every option.

Each block below is one entry: its structure, meaning and example.
Every block runs on its own, so you can copy any single one.
Run:      python I_solver_options_keyword_arguments.py
"""

# ==========================================================================
# I1  msg
#   Structure: msg=True | False
#   Meaning:   Print the solver's log (True) or stay quiet (False).
# ==========================================================================
def entry_I1():
    print('--- I1 msg')
    import pulp
    print(pulp.COIN_CMD(msg=False).msg)


# ==========================================================================
# I2  timeLimit
#   Structure: timeLimit=seconds
#   Meaning:   Stop after this many seconds and return the best solution
#   found (status TimeLimit).
# ==========================================================================
def entry_I2():
    print('--- I2 timeLimit')
    import pulp
    print(pulp.COIN_CMD(timeLimit=60).timeLimit)


# ==========================================================================
# I3  gapRel
#   Structure: gapRel=0.01
#   Meaning:   Stop when the relative optimality gap is at most this value
#   (0.01 = 1%).
# ==========================================================================
def entry_I3():
    print('--- I3 gapRel')
    import pulp
    print(pulp.COIN_CMD(gapRel=0.005).optionsDict)


# ==========================================================================
# I4  gapAbs
#   Structure: gapAbs=value
#   Meaning:   Stop when the absolute gap (in objective units) is at most
#   this value.
# ==========================================================================
def entry_I4():
    print('--- I4 gapAbs')
    import pulp
    print(pulp.COIN_CMD(gapAbs=10).optionsDict)


# ==========================================================================
# I5  threads
#   Structure: threads=n
#   Meaning:   Number of CPU threads the solver may use.
# ==========================================================================
def entry_I5():
    print('--- I5 threads')
    import pulp
    print(pulp.COIN_CMD(threads=4).optionsDict)


# ==========================================================================
# I6  warmStart
#   Structure: warmStart=True
#   Meaning:   Start from values given with v.setInitialValue(...).
# ==========================================================================
def entry_I6():
    print('--- I6 warmStart')
    import pulp
    print(pulp.COIN_CMD(warmStart=True).optionsDict)


# ==========================================================================
# I7  presolve / cuts / strong (CBC)
#   Structure: presolve=True|False  cuts=True|False  strong=n
#   Meaning:   Turn CBC's presolve and cutting planes on or off; strong sets
#   the number of strong-branching candidates.
# ==========================================================================
def entry_I7():
    print('--- I7 presolve / cuts / strong (CBC)')
    import pulp
    print(pulp.COIN_CMD(presolve=False, cuts=True).optionsDict)


# ==========================================================================
# I8  maxNodes, randomSeed (CBC)
#   Structure: maxNodes=n   randomSeed=k
#   Meaning:   Limit branch-and-bound nodes; fix the random seed for
#   reproducible runs.
# ==========================================================================
def entry_I8():
    print('--- I8 maxNodes, randomSeed (CBC)')
    import pulp
    print(pulp.COIN_CMD(maxNodes=1000, randomSeed=42).optionsDict)


# ==========================================================================
# I9  options
#   Structure: options=["key value", …]
#   Meaning:   Extra solver-specific command-line options passed through
#   unchanged.
# ==========================================================================
def entry_I9():
    print('--- I9 options')
    import pulp
    print(pulp.COIN_CMD(options=["allowableGap 5"]).options)


# ==========================================================================
# I10  logPath
#   Structure: logPath="run.log"
#   Meaning:   Write the solver log to a file.
# ==========================================================================
def entry_I10():
    print('--- I10 logPath')
    import pulp
    print(pulp.COIN_CMD(logPath="run.log").optionsDict)


# ==========================================================================
# I11  keepFiles
#   Structure: keepFiles=True
#   Meaning:   Keep the temporary model/solution files the solver used
#   (debugging).
# ==========================================================================
def entry_I11():
    print('--- I11 keepFiles')
    import pulp
    print(pulp.COIN_CMD(keepFiles=True).keepFiles)


# ==========================================================================
# I12  path
#   Structure: path="/full/path/to/solver"
#   Meaning:   Use a specific solver executable instead of the one PuLP
#   finds.
# ==========================================================================
def entry_I12():
    print('--- I12 path')
    import pulp
    print(pulp.COIN_CMD().path is not None)


# ==========================================================================
# I13  mip
#   Structure: mip=False
#   Meaning:   Ignore integrality and solve the LP relaxation (False), or
#   solve the MIP (True, default).
# ==========================================================================
def entry_I13():
    print('--- I13 mip')
    import pulp
    print(pulp.COIN_CMD(mip=False).mip)


if __name__ == "__main__":
    entry_I1()
    entry_I2()
    entry_I3()
    entry_I4()
    entry_I5()
    entry_I6()
    entry_I7()
    entry_I8()
    entry_I9()
    entry_I10()
    entry_I11()
    entry_I12()
    entry_I13()
