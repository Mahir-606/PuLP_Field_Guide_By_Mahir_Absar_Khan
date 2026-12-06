"""
Chapter 7, section 7.4: Status codes and checking for success
Chapter title: Solving and Reading Results
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch07_02_status_codes_and_checking_for_success.py
"""
import pulp

prob = pulp.LpProblem("stats", pulp.LpMinimize)
x = prob.add_variable("x", 0, cat="Integer")
y = prob.add_variable("y", 0, cat="Integer")
prob += 4*x + 5*y
prob += 3*x + 4*y >= 25
st = prob.solve(pulp.COIN_CMD(msg=False))

# print(stats) gives a compact summary.
print(st)
ok = st.has_solution and (
    st.status == pulp.LpSolveStatus.Optimal
    # The robust success test from the warning above.
    or (st.gap_rel is not None and st.gap_rel <= 1e-6))
print("success:", ok, "| status value:", int(st.status),
      # Convert a stored integer code back to a name.
      "| name:", pulp.LpSolveStatus(int(st.status)).name)
