"""
Chapter 9, section 9.2: Diagnosing infeasibility
Chapter title: Debugging, Errors and Performance
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Requires: Python 3.12+, pip install "pulp[cbc]"
Run:      python ch09_01_diagnosing_infeasibility.py
"""
import pulp

# The same staffing model, built hard or softened.
def build(soft):
    prob = pulp.LpProblem("staff", pulp.LpMinimize)
    # A string is iterable: its letters "A", "B", "C" become the indices.
    x = prob.add_variable_dicts("x", "ABC", 0, 10)
    # Each rule: (expression, sense, right-hand side).
    rules = {
        "budget": (20*x["A"] + 25*x["B"] + 30*x["C"],
                   "<=", 400),
        "coverage": (x["A"] + x["B"] + x["C"], ">=", 22),
        "seniors": (x["C"], ">=", 6),
        "max_A": (x["A"], "<=", 4),
    }
    viol = {}
    for name, (lhs, sense, rhs) in rules.items():
        v = 0
        # A violation variable per rule when softened.
        if soft:
            v = prob.add_variable(f"viol_{name}", 0)
        viol[name] = v
        if sense == "<=":
            prob += lhs - v <= rhs, name
        else:
            prob += lhs + v >= rhs, name
    # Softened model: minimize total violation.
    prob += pulp.lpSum(viol.values()) if soft else 0
    return prob, viol

prob, _ = build(soft=False)
st = prob.solve(pulp.COIN_CMD(msg=False))
print("hard model:", st.status_str)
prob, viol = build(soft=True)
prob.solve(pulp.COIN_CMD(msg=False))
for name, v in viol.items():
    if v.value() > 1e-6:
        print(f"  '{name}' violated by {v.value():g}")
