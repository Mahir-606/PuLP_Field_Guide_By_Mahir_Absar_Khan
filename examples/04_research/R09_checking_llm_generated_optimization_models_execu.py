"""
R09 - Checking LLM-Generated Optimization Models: Execution Accuracy with PuLP
Level: Research
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

Paper
-----
G. P. Ramani and S. Karande (2023). "Synthesis of Mathematical Programs from
Natural Language Specifications." arXiv:2304.03287.

Problem
-------
Can a language model read a word problem ("A store sells rafts and kayaks…")
and produce a correct mathematical program? And how should such generated
models be evaluated automatically?

Concepts: natural-language-to-model synthesis, intermediate representations,
automatic evaluation
PuLP syntax: building PuLP models from data structures, comparing optimal
values

Requires: Python 3.12+, pip install "pulp[cbc]" (some examples also use
highspy, numpy, pandas or scikit-learn; see requirements.txt).
Run:      python R09_checking_llm_generated_optimization_models_execu.py
"""
import pulp

# Ground-truth declaration: a plain Python dict, easy to produce from an
# LLM's JSON output.
gold = {
    "sense": "max", "vars": ["rafts", "kayaks"],
    "objective": {"rafts": 45, "kayaks": 55},
    "constraints": [
        ({"rafts": 10, "kayaks": 12}, "<=", 400),
        ({"rafts": 200, "kayaks": 250}, "<=", 10000),
        # "Rafts ≥ 55% of all items": r ≥ 0.55(r + k), i.e. 0.45r −
        # 0.55k ≥ 0.
        ({"rafts": 0.45, "kayaks": -0.55}, ">=", 0),
    ],
}

# Turn any declaration into a PuLP model and return its optimal value (or
# None).
def solve_decl(decl):
    sense = pulp.LpMaximize if decl["sense"] == "max" \
        else pulp.LpMinimize
    m = pulp.LpProblem("decl", sense)
    v = m.add_variable_dicts("v", decl["vars"], 0,
                             cat="Integer")
    # Linear expression from a {name: coefficient} dict.
    def expr(coefs):
        return pulp.lpSum(c * v[n]
                          for n, c in coefs.items())
    m += expr(decl["objective"])
    for coefs, op, rhs in decl["constraints"]:
        lhs = expr(coefs)
        # Map the operator string to the matching PuLP constraint.
        m += {"<=": lhs <= rhs, ">=": lhs >= rhs,
              "=": lhs == rhs}[op]
    st = m.solve(pulp.COIN_CMD(msg=False))
    return st.objective if st.has_solution else None

# Copy the gold declaration with constraint i replaced (or removed if new is
# None).
def variant(i, new):
    d = {**gold, "constraints": list(gold["constraints"])}
    if new is None:
        d["constraints"].pop(i)
    else:
        d["constraints"][i] = new
    return d

preds = {
    "correct": gold,
    "flipped share": variant(
        2, ({"rafts": 0.45, "kayaks": -0.55}, "<=", 0)),
    "wrong cost": variant(
        1, ({"rafts": 250, "kayaks": 200}, "<=", 10000)),
    "dropped budget": variant(1, None),
    # Every coefficient doubled: a different-looking but equivalent
    # model.
    "same value": variant(0, ({"rafts": 20, "kayaks": 24},
                              "<=", 800)),
}
target = solve_decl(gold)
hits = 0
for name, d in preds.items():
    val = solve_decl(d)
    # Execution accuracy: exact match of optimal values (with a float
    # tolerance).
    ok = val is not None and abs(val - target) < 1e-6
    hits += ok
    print(f"{name:15s} optimum {val}  match={ok}")
print(f"execution accuracy: {hits}/{len(preds)}"
      f" = {hits / len(preds):.2f}")
