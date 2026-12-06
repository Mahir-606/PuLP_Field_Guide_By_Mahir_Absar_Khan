"""
Chapter 7, section 7.3: Solver options you will actually use
Chapter title: Solving and Reading Results
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch07_01_solver_options_you_will_actually_use.py
"""
import pulp, random

random.seed(0)
w = [random.randint(10, 60) for _ in range(40)]
v = [random.randint(10, 90) for _ in range(40)]
prob = pulp.LpProblem("knap", pulp.LpMaximize)
x = prob.add_variable_dicts("x", range(40), cat="Binary")
prob += pulp.lpSum(v[i] * x[i] for i in range(40))
prob += pulp.lpSum(w[i] * x[i] for i in range(40)) <= 400

# Same model, three different solver configurations.
configs = {
    "CBC default": pulp.COIN_CMD(msg=False),
    "CBC 5% gap": pulp.COIN_CMD(msg=False, gapRel=0.05),
    "HiGHS 10 s": pulp.HiGHS(msg=False, timeLimit=10),
}
for name, solver in configs.items():
    st = prob.solve(solver)
    print(f"{name:11s} {st.status_str:9s}"
          f" obj={st.objective:5.0f}"
          f" bound={st.best_bound:7.1f}"
          f" t={st.time:.2f}s")
