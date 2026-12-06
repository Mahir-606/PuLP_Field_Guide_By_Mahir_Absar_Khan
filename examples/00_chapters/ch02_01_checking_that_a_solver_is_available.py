"""
Chapter 2, section 2.3: Checking that a solver is available
Chapter title: Installing PuLP and Its Solvers
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch02_01_checking_that_a_solver_is_available.py
"""
import pulp

# Always record this in research logs and papers.
print("PuLP version:", pulp.__version__)
# Only solvers that are installed and working.
print("Available solvers:",
      pulp.listSolvers(onlyAvailable=True))

prob = pulp.LpProblem("check", pulp.LpMaximize)
x = prob.add_variable("x", 0, 10)
prob += x
# No solver given: PuLP uses CBC if available, otherwise the first solver it
# finds.
stats = prob.solve()
print("Solver used:", stats.solver,
      "| status:", stats.status_str, "| x =", x.value())
