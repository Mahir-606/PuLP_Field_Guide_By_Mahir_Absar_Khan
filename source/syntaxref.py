"""Data for the Complete PuLP Syntax Reference (PuLP 4.3.1).

Each entry: E(name, structure, meaning, example, ctx, returns, note)
ctx: "none"   -> example runs after `import pulp`
     "model"  -> after a small model (prob, x, y, X, w, items, c) is built
     "solved" -> after that model is also solved (stats available)
Every example is executed when the book is built.
"""

PRE = {
    "none": "import pulp\n",
    "model": (
        "import pulp\n"
        "prob = pulp.LpProblem('demo', pulp.LpMaximize)\n"
        "x = prob.add_variable('x', 0, 10)\n"
        "y = prob.add_variable('y', 0)\n"
        "items = ['a', 'b', 'c']\n"
        "w = {'a': 2, 'b': 5, 'c': 1}\n"
        "X = prob.add_variable_dicts('X', items, 0, 4)\n"
        "prob += 3*x + 2*y + pulp.lpSum(X.values()), 'profit'\n"
        "c = prob.addConstraint(x + y <= 8, 'cap')\n"
        "prob += pulp.lpSum(w[i]*X[i] for i in items) <= 10, 'weight'\n"
    ),
}
PRE["solved"] = PRE["model"] + "stats = prob.solve(pulp.COIN_CMD(msg=False))\n"
PRE["mip"] = (
    "import pulp, random\n"
    "random.seed(1)\n"
    "k = pulp.LpProblem('knap', pulp.LpMaximize)\n"
    "b = k.add_variable_dicts('b', range(25), cat='Binary')\n"
    "wt = [random.randint(5, 40) for _ in range(25)]\n"
    "k += pulp.lpSum((wt[i] + random.randint(0, 9)) * b[i] for i in range(25))\n"
    "k += pulp.lpSum(wt[i] * b[i] for i in range(25)) <= 151\n"
    "st = k.solve(pulp.COIN_CMD(msg=False))\n"
)

CONTEXT_NOTE = (
    "Unless an example creates its own objects, it assumes this small model already exists:"
)
CONTEXT_CODE = """import pulp
prob = pulp.LpProblem("demo", pulp.LpMaximize)
x = prob.add_variable("x", 0, 10)          # 0 <= x <= 10
y = prob.add_variable("y", 0)              # y >= 0
items = ["a", "b", "c"]
w = {"a": 2, "b": 5, "c": 1}
X = prob.add_variable_dicts("X", items, 0, 4)
prob += 3*x + 2*y + pulp.lpSum(X.values()), "profit"
c = prob.addConstraint(x + y <= 8, "cap")
prob += pulp.lpSum(w[i]*X[i] for i in items) <= 10, "weight"
stats = prob.solve(pulp.COIN_CMD(msg=False))   # for "after solving" entries
# A few MIP entries use a 25-item binary knapsack `k`, solved as `st`."""


class E:
    def __init__(self, name, structure, meaning, example, ctx="model", returns=None, note=None):
        self.name, self.structure, self.meaning = name, structure, meaning
        self.example, self.ctx, self.returns, self.note = example, ctx, returns, note


G = []  # (group id, title, intro, entries)

# ------------------------------------------------------------------ A
G.append(("import", "Importing PuLP and its constants",
 "Names that select the objective sense, variable types and constraint senses.", [
 E("import pulp", "import pulp",
   "Loads PuLP. All names are then used with the `pulp.` prefix, which makes clear what comes from PuLP. The style used throughout this book.",
   "import pulp\nprint(pulp.__version__)", "none"),
 E("from pulp import *", "from pulp import *",
   "Imports every public PuLP name directly (`LpProblem`, `lpSum`, …). Common in tutorials and old code; shorter to type but can hide where names come from.",
   "from pulp import *\nprint(LpMaximize, LpBinary)", "none"),
 E("pulp.__version__", "pulp.__version__",
   "The installed PuLP version as a string. Record it in research logs; it tells you whether old (2.x/3.x) or new (4.x) syntax applies.",
   "print(pulp.__version__)", "none", returns="str"),
 E("LpMinimize", "pulp.LpMinimize",
   "Objective sense constant meaning *minimize* (its value is 1). Passed to `LpProblem`.",
   "print(pulp.LpMinimize)", "none", returns="int (1)"),
 E("LpMaximize", "pulp.LpMaximize",
   "Objective sense constant meaning *maximize* (value −1).",
   "print(pulp.LpMaximize)", "none", returns="int (−1)"),
 E("LpContinuous", "pulp.LpContinuous",
   "Variable category: any real number within the bounds. Same as the string `\"Continuous\"`; the default.",
   "print(pulp.LpContinuous)", "none", returns="str"),
 E("LpInteger", "pulp.LpInteger",
   "Variable category: whole numbers only. Same as `\"Integer\"`.",
   "print(pulp.LpInteger)", "none", returns="str"),
 E("LpBinary", "pulp.LpBinary",
   "Variable category: 0 or 1 (yes/no decisions). Same as `\"Binary\"`; bounds 0 and 1 are set automatically.",
   "print(pulp.LpBinary)", "none", returns="str"),
 E("LpConstraintLE / GE / EQ", "pulp.LpConstraintLE  pulp.LpConstraintGE  pulp.LpConstraintEQ",
   "Constraint-sense codes: −1 for `<=`, 1 for `>=`, 0 for `==`. You compare a constraint's `.sense` with them.",
   "print(pulp.LpConstraintLE, pulp.LpConstraintGE,\n      pulp.LpConstraintEQ)", "none", returns="int"),
 E("LpSenses, LpConstraintSenses, LpCategories", "pulp.LpSenses  pulp.LpConstraintSenses  pulp.LpCategories",
   "Lookup dictionaries that turn the codes above into readable text, e.g. for printing reports.",
   "print(pulp.LpSenses[pulp.LpMaximize])\nprint(pulp.LpConstraintSenses[c.sense])", "model", returns="dict"),
]))

# ------------------------------------------------------------------ B
G.append(("problem", "Creating and managing the problem",
 "The `LpProblem` object holds the objective, the variables and the constraints.", [
 E("LpProblem()", "pulp.LpProblem(name=\"NoName\", sense=pulp.LpMinimize)",
   "Creates an empty optimization problem. `name` is a label (no spaces); `sense` is `LpMinimize` (default) or `LpMaximize`.",
   "m = pulp.LpProblem(\"Plan\", pulp.LpMaximize)\nprint(m.name, m.sense)", "none", returns="LpProblem"),
 E("prob.name", "prob.name",
   "The problem's name.", "print(prob.name)", returns="str"),
 E("prob.sense", "prob.sense   |   prob.sense = pulp.LpMinimize",
   "The objective sense (1 minimize, −1 maximize). Can be read or changed.",
   "print(prob.sense)", returns="int"),
 E("prob += expression", "prob += expression [, \"name\"]",
   "Adding an expression **without** a comparison sets the **objective** (an optional string names it). Adding a second one replaces the first, with a warning.",
   "m = pulp.LpProblem(\"m\", pulp.LpMinimize)\nz = m.add_variable(\"z\", 0)\nm += 4*z, \"cost\"\nprint(m.objective)", "none"),
 E("prob += constraint", "prob += expr <= rhs [, \"name\"]   (also >= and ==)",
   "Adding a comparison adds a **constraint**. Without a name PuLP generates `_C1`, `_C2`, …. Names must be unique.",
   "prob += x - y >= 1, \"gap\"\nprint(prob.get_constraint_by_name(\"gap\"))"),
 E("prob.setObjective()", "prob.setObjective(expression)",
   "Sets or replaces the objective explicitly, without a warning. Use it when you change objectives on purpose (multi-objective loops).",
   "prob.setObjective(x + y)\nprint(prob.objective)"),
 E("prob.objective", "prob.objective",
   "The current objective as an `LpAffineExpression` (or `None`). `pulp.value(prob.objective)` gives its value after solving.",
   "print(prob.objective)", returns="LpAffineExpression | None"),
 E("prob.addConstraint()", "prob.addConstraint(constraint, name=None)",
   "Adds a constraint and **returns the stored `LpConstraint`**, so you can later read its dual or change it.",
   "k = prob.addConstraint(2*x <= 15, \"k\")\nprint(k.name, k)", returns="LpConstraint"),
 E("prob.add()", "prob.add(constraint, name=None)",
   "Adds a constraint like `addConstraint` but returns nothing.",
   "prob.add(y <= 6, \"ycap\")\nprint(prob.numConstraints())", returns="None"),
 E("prob.constraints()", "prob.constraints()",
   "All constraints as a **list**, in the order added. A method in PuLP 4 (it was a dict attribute in 2.x/3.x).",
   "print([k.name for k in prob.constraints()])", returns="list[LpConstraint]"),
 E("prob.get_constraint_by_name()", "prob.get_constraint_by_name(name)",
   "Finds one constraint by its name; returns `None` if there is none.",
   "print(prob.get_constraint_by_name(\"cap\"))", returns="LpConstraint | None"),
 E("prob.variables()", "prob.variables()",
   "All variables as a list, in the order they were created.",
   "print([v.name for v in prob.variables()])", returns="list[LpVariable]"),
 E("prob.variablesDict()", "prob.variablesDict()",
   "All variables in a dict keyed by name, e.g. to fetch variables of a copied or loaded problem.",
   "print(prob.variablesDict()[\"x\"].upBound)", returns="dict[str, LpVariable]"),
 E("prob.numVariables() / numConstraints()", "prob.numVariables()   prob.numConstraints()",
   "Model size: number of variables and of constraints.",
   "print(prob.numVariables(), prob.numConstraints())", returns="int"),
 E("prob.isMIP()", "prob.isMIP()",
   "1 if any variable is integer or binary, else 0.", "print(prob.isMIP())", returns="int"),
 E("prob.getSense()", "prob.getSense()", "The objective sense, same as `prob.sense`.",
   "print(prob.getSense())", returns="int"),
 E("prob.coefficients()", "prob.coefficients()",
   "Every non-zero constraint coefficient as `(variable name, constraint name, value)` triples: a sparse view of the constraint matrix.",
   "print(prob.coefficients()[:3])", returns="list[tuple]"),
 E("print(prob)", "print(prob)",
   "Prints the whole model (objective, constraints, bounds and types) in readable form. The first debugging step.",
   "m = pulp.LpProblem(\"tiny\", pulp.LpMaximize)\nv = m.add_variable(\"v\", 0, 5)\nm += v\nprint(m)", "none"),
 E("prob.copy() / deepcopy()", "prob.copy()   prob.deepcopy()",
   "Independent copy of the problem **with its own variables**. Fetch the copy's variables by name before adding constraints to it.",
   "p2 = prob.copy()\nx2 = p2.variablesDict()[\"x\"]\np2 += x2 <= 3, \"x_small\"\nprint(p2.numConstraints(), prob.numConstraints())",
   returns="LpProblem"),
 E("prob.remove_variables()", "prob.remove_variables(list_of_variables)",
   "Removes the variables from the objective and from every constraint. In PuLP 4.3.1 they still appear in `variables()` and `numVariables()`.",
   "prob.remove_variables([y])\nprint(prob.objective)\nprint(c)", returns="None"),
 E("prob.checkDuplicateVars() / checkDuplicateConstraints()", "prob.checkDuplicateVars()   prob.checkDuplicateConstraints()",
   "Raise `PulpError` if two variables (or constraints) share a name. PuLP also runs these checks when solving.",
   "prob.checkDuplicateVars()\nprint(\"no duplicates\")", returns="None"),
 E("prob.valid()", "prob.valid(eps=0)",
   "True if the current variable values satisfy all bounds and constraints (within `eps`). Useful for checking a heuristic solution.",
   "print(prob.valid())", "solved", returns="bool"),
 E("prob.infeasibilityGap()", "prob.infeasibilityGap(mip=True)",
   "The largest constraint violation by the current values (0 for a feasible solution).",
   "print(prob.infeasibilityGap())", "solved", returns="float"),
 E("prob.roundSolution()", "prob.roundSolution(epsInt=1e-5, eps=1e-7)",
   "Rounds integer variables that are within `epsInt` of an integer, and values smaller than `eps` to zero.",
   "prob.roundSolution()\nprint(x.value())", "solved", returns="None"),
]))

# ------------------------------------------------------------------ C
G.append(("files", "Saving, loading and exporting models",
 "Files let you inspect a model, send it to another solver, or rebuild it later.", [
 E("prob.writeLP()", "prob.writeLP(filename, writeSOS=1, mip=True, max_length=100)",
   "Writes the model as an **LP file**: plain text that is easy to read and accepted by most solvers.",
   "prob.writeLP(\"demo.lp\")\nprint(open(\"demo.lp\").read().splitlines()[0])"),
 E("prob.writeMPS()", "prob.writeMPS(filename, mpsSense=0, rename=False, mip=True)",
   "Writes the model as an **MPS file**, the classic exchange and benchmark format.",
   "prob.writeMPS(\"demo.mps\")\nprint(open(\"demo.mps\").readline().strip())"),
 E("prob.toDict() / toJson()", "prob.toDict()   prob.toJson(filename)",
   "The complete model (and current values) as a Python dict or a JSON file. Use these instead of pickling, which PuLP 4 does not support.",
   "d = prob.toDict()\nprint(list(d)[:4])\nprob.toJson(\"demo.json\")"),
 E("LpProblem.fromDict() / fromJson()", "variables, prob = pulp.LpProblem.fromJson(filename)   (or .fromDict(d))",
   "Rebuilds a saved problem. Returns a dict of its variables (by name) and the problem.",
   "prob.toJson(\"demo.json\")\nvs, p2 = pulp.LpProblem.fromJson(\"demo.json\")\nprint(p2.name, sorted(vs)[:3])",
   returns="(dict, LpProblem)"),
 E("LpProblem.fromMPS()", "variables, prob = pulp.LpProblem.fromMPS(filename, sense=pulp.LpMinimize)",
   "Reads an MPS file, e.g. a benchmark instance from MIPLIB.",
   "prob.writeMPS(\"demo.mps\")\nvs, p3 = pulp.LpProblem.fromMPS(\"demo.mps\", pulp.LpMaximize)\nprint(p3.numVariables())",
   returns="(dict, LpProblem)"),
 E("to_dict / to_json / from_dict / from_json", "prob.to_dict()  prob.to_json(f)  LpProblem.from_dict(d)  LpProblem.from_json(f)",
   "Snake-case aliases of the four methods above; identical behaviour.",
   "print(len(prob.to_dict()) == len(prob.toDict()))"),
]))

# ------------------------------------------------------------------ D
G.append(("vars", "Creating variables",
 "In PuLP 4, variables are created **through the problem**. `lowBound`/`upBound` = `None` means no bound.", [
 E("prob.add_variable()", "prob.add_variable(name, lowBound=None, upBound=None, cat=\"Continuous\")",
   "Creates one decision variable that belongs to `prob`. Arguments can be given by position: name, lowBound, upBound, cat.",
   "m = pulp.LpProblem(\"m\")\nq = m.add_variable(\"q\", 0, 50, cat=\"Integer\")\nprint(q.name, q.lowBound, q.upBound, q.cat)",
   "none", returns="LpVariable",
   note="Without `lowBound=0` a variable may be negative."),
 E("free variable", "prob.add_variable(name)",
   "No bounds at all: the variable may take any value, positive or negative (e.g. a regression intercept or a net flow).",
   "m = pulp.LpProblem(\"m\")\nf = m.add_variable(\"f\")\nprint(f.lowBound, f.upBound, f.isFree())", "none"),
 E("binary variable", "prob.add_variable(name, cat=pulp.LpBinary)",
   "A 0/1 variable for yes/no decisions. Reported with `cat == \"Integer\"`; test it with `isBinary()`.",
   "m = pulp.LpProblem(\"m\")\nb = m.add_variable(\"open\", cat=pulp.LpBinary)\nprint(b.lowBound, b.upBound, b.isBinary())", "none"),
 E("prob.add_variable_dicts() — one index", "prob.add_variable_dicts(name, index_list, lowBound=None, upBound=None, cat=\"Continuous\")",
   "One variable per index value, returned as a dict: `v[\"rice\"]`. Names are `name_index`.",
   "m = pulp.LpProblem(\"m\")\nv = m.add_variable_dicts(\"serv\", [\"rice\", \"milk\"], 0)\nprint(v)",
   "none", returns="dict"),
 E("prob.add_variable_dicts() — several indices", "prob.add_variable_dicts(name, (list1, list2, …), lowBound, upBound, cat)",
   "A **tuple** of index lists gives a **nested** dict: `s[\"P1\"][\"A\"]`. `s[\"P1\"]` is then the dict of all variables for P1.",
   "m = pulp.LpProblem(\"m\")\ns = m.add_variable_dicts(\"ship\", ([\"P1\", \"P2\"], [\"A\", \"B\"]), 0)\nprint(s[\"P1\"])",
   "none", returns="nested dict"),
 E("prob.add_variable_dict()", "prob.add_variable_dict(name, (list1, list2, …), lowBound, upBound, cat)",
   "A **flat** dict keyed by tuples of every combination: `a[(\"P1\", \"A\")]`, or simply `a[\"P1\", \"A\"]`. Easy to loop over with `.items()`.",
   "m = pulp.LpProblem(\"m\")\na = m.add_variable_dict(\"a\", ([\"P1\", \"P2\"], [\"A\", \"B\"]), 0)\nprint(list(a)[:2])",
   "none", returns="dict[tuple, LpVariable]"),
 E("prob.add_variable_matrix()", "prob.add_variable_matrix(name, (range1, range2, …), lowBound, upBound, cat)",
   "Nested **lists** accessed by position: `mtx[i][j]`. Handy with NumPy-style code.",
   "m = pulp.LpProblem(\"m\")\nmtx = m.add_variable_matrix(\"m\", (range(2), range(3)), 0)\nprint(mtx[1][2])",
   "none", returns="list of lists"),
 E("dict comprehension", "{key: prob.add_variable(f\"x_{key}\", lo, up[key]) for key in keys}",
   "Builds a family with a **different bound per variable**, clean names, or only for the index combinations that exist (sparse models).",
   "m = pulp.LpProblem(\"m\")\ncap = {(\"A\", \"B\"): 300, (\"B\", \"C\"): 120}\nlink = {(i, j): m.add_variable(f\"f_{i}_{j}\", 0, u)\n        for (i, j), u in cap.items()}\nprint(link[\"B\", \"C\"].upBound)",
   "none"),
 E("prob.add_column()", "prob.add_column(name, lowBound=None, upBound=None, cat=\"Continuous\", obj=0.0, coefficients={constraint: coef})",
   "Creates a variable **and** inserts it into existing constraints and the objective in one step (column-wise modelling, column generation).",
   "col = prob.add_column(\"new\", 0, obj=1.5, coefficients={c: 1})\nprint(c)",
   returns="LpVariable"),
 E("prob.add_sos_group()", "prob.add_sos_group(kind, name, {variable: weight})",
   "Declares a special ordered set (SOS1/SOS2) for solvers that support it; `kind` comes from PuLP's internal `SosKind` enumeration. Binary formulations work with every solver.",
   "print(hasattr(prob, \"add_sos_group\"), prob.has_sos())"),
]))

# ------------------------------------------------------------------ E
G.append(("varattr", "Variable attributes and methods",
 "Everything you can read from, or do to, an `LpVariable`.", [
 E("v.name", "v.name", "The variable's name.", "print(x.name)", returns="str"),
 E("v.lowBound / v.upBound", "v.lowBound   v.upBound   (assignable)",
   "Current bounds; `-inf`/`inf` when unset. Assign to change them: `v.upBound = 5`.",
   "y.upBound = 6\nprint(x.lowBound, x.upBound, y.upBound)", returns="float"),
 E("v.cat", "v.cat", "Category: `\"Continuous\"` or `\"Integer\"` (binaries report `\"Integer\"`).",
   "print(x.cat)", returns="str"),
 E("v.value()", "v.value()",
   "The value in the latest solution; `None` before solving or when no solution exists.",
   "print(x.value(), y.value())", "solved", returns="float | None"),
 E("v.varValue", "v.varValue", "The same value as an attribute.",
   "print(x.varValue)", "solved", returns="float | None"),
 E("v.valueOrDefault()", "v.valueOrDefault()",
   "The value if there is one, otherwise a default (0, or the nearest bound if 0 is outside the bounds).",
   "print(y.valueOrDefault())", returns="float"),
 E("v.roundedValue()", "v.roundedValue(eps=1e-5)",
   "The value rounded to the nearest integer if it is within `eps` of one; otherwise the value itself.",
   "print(X[\"a\"].roundedValue())", "solved", returns="float | None"),
 E("v.dj", "v.dj",
   "Reduced cost after solving an **LP**: how much the objective coefficient must improve before the variable becomes worth using. Meaningless for MIPs. With CBC, maximization problems report it with the opposite sign (here y needs +1 more profit).",
   "print(y.dj)", "solved", returns="float | None"),
 E("v.getLb() / v.getUb()", "v.getLb()   v.getUb()", "Bounds as numbers (method form).",
   "print(x.getLb(), x.getUb())", returns="float"),
 E("v.bounds()", "v.bounds(low, up)", "Sets both bounds at once (`None` = unbounded).",
   "y.bounds(1, 7)\nprint(y.lowBound, y.upBound)", returns="None"),
 E("v.positive()", "v.positive()", "Sets the lower bound to 0.",
   "m = pulp.LpProblem(\"m\")\nf = m.add_variable(\"f\")\nf.positive()\nprint(f.lowBound)", "none"),
 E("v.isBinary() / isInteger() / isFree() / isFixed() / isPositive()",
   "v.isBinary()  v.isInteger()  v.isFree()  v.isFixed()  v.isPositive()",
   "True/False tests of type and bounds (fixed = lower and upper bounds equal; positive = lower bound 0 and no upper bound).",
   "print(x.isInteger(), y.isFree(), y.isPositive())", returns="bool"),
 E("v.setInitialValue()", "v.setInitialValue(value)",
   "Gives a starting value for a **warm start**; takes effect with `warmStart=True` in the solver.",
   "x.setInitialValue(5)\nprint(x.value())", returns="bool"),
 E("v.fixValue()", "v.fixValue()",
   "Fixes the variable at its **current** value (from `setInitialValue` or a solve) by setting both bounds to it. Takes no argument.",
   "x.setInitialValue(4)\nx.fixValue()\nprint(x.lowBound, x.upBound, x.isFixed())"),
 E("v.unfixValue()", "v.unfixValue()",
   "Meant to undo `fixValue`. In PuLP 4.3.1 it did not restore the original bounds in our tests, so restore them with `v.bounds(low, up)`.",
   "x.setInitialValue(4)\nx.fixValue()\nx.unfixValue()\nx.bounds(0, 10)\nprint(x.lowBound, x.upBound)"),
 E("LpVariable.illegal_chars", "pulp.LpVariable.illegal_chars",
   "Characters PuLP replaces with `_` in names (space, `-`, `+`, `[`, `]`, `>`, `/`). Use letters, digits and underscores.",
   "print(repr(pulp.LpVariable.illegal_chars))", "none"),
]))

# ------------------------------------------------------------------ F
G.append(("expr", "Building expressions",
 "Arithmetic on variables builds linear expressions (`LpAffineExpression`), evaluated later by the solver.", [
 E("arithmetic", "a*x + b*y - c   (expr) / number   -expr",
   "Add/subtract variables and expressions; multiply or divide by **numbers**. Products of variables, division by a variable, `**`, `abs`, `max` are not allowed.",
   "e = 3*x + 2*(y - 1) - x/4\nprint(e)", returns="LpAffineExpression"),
 E("pulp.lpSum()", "pulp.lpSum(iterable)",
   "Sums a list, tuple or **generator** of variables, expressions and numbers. Use it for every Σ: fast for large models. An empty sum is 0.",
   "print(pulp.lpSum(w[i]*X[i] for i in items))\nprint(pulp.lpSum(X[i] for i in items if w[i] > 1))",
   returns="LpAffineExpression"),
 E("pulp.lpDot()", "pulp.lpDot(sequence1, sequence2)",
   "Dot product of two equal-length sequences, e.g. coefficients and variables.",
   "print(pulp.lpDot([2, 3], [x, y]))", returns="LpAffineExpression"),
 E("pulp.lpSum_vars()", "pulp.lpSum_vars(variables)",
   "Fast sum of plain variables (all coefficients 1).",
   "print(pulp.lpSum_vars([x, y]))", returns="LpAffineExpression"),
 E("pulp.lpSum_vars_coefs()", "pulp.lpSum_vars_coefs([(variable, coefficient), …])",
   "Sum of `(variable, coefficient)` pairs. Use this, **not** `lpSum`, when your data are pairs: `lpSum` adds the coefficients as constants.",
   "print(pulp.lpSum_vars_coefs([(x, 2), (y, 3)]))", returns="LpAffineExpression"),
 E("LpAffineExpression.from_dict()", "pulp.LpAffineExpression.from_dict({var: coef, …}, constant=0.0)",
   "Expression from a dict of coefficients.",
   "print(pulp.LpAffineExpression.from_dict({x: 2, y: 3}, constant=4))", returns="LpAffineExpression"),
 E("LpAffineExpression.from_list()", "pulp.LpAffineExpression.from_list([(var, coef), …], constant=0.0)",
   "Expression from a list of pairs.",
   "print(pulp.LpAffineExpression.from_list([(x, 1), (y, -1)]))", returns="LpAffineExpression"),
 E("from_variable / from_constant / empty", "LpAffineExpression.from_variable(v)  .from_constant(k)  .empty()",
   "An expression containing one variable, only a constant, or nothing (to add terms to).",
   "e = pulp.LpAffineExpression.empty()\ne += 2*x\nprint(e, \"|\", pulp.LpAffineExpression.from_constant(5))"),
 E("e.constant", "e.constant", "The constant term of an expression.",
   "print((3*x + 7).constant)", returns="float"),
 E("e.items() / keys() / values()", "e.items()   e.keys()   e.values()",
   "The `(variable, coefficient)` pairs, the variables, and the coefficients.",
   "e = 3*x + 2*y\nprint([(v.name, k) for v, k in e.items()])", returns="list"),
 E("e.get()", "e.get(variable, default=None)", "The coefficient of one variable in the expression.",
   "print((3*x + 2*y).get(y))", returns="float | None"),
 E("e.value()", "e.value()   or   pulp.value(e)", "The expression's value at the current solution.",
   "print((x + y).value())", "solved", returns="float | None"),
 E("e.copy()", "e.copy()", "An independent copy of the expression.",
   "e = x + y\nf = e.copy()\nf += x\nprint(e, \"|\", f)", returns="LpAffineExpression"),
 E("e.addInPlace() / subInPlace()", "e.addInPlace(other)   e.subInPlace(other)",
   "Add or subtract in place (what `+=` and `-=` do), accepting variables, expressions, numbers or lists.",
   "e = x + y\ne.addInPlace([x, 2*y])\nprint(e)"),
 E("e.isNumericalConstant()", "e.isNumericalConstant()", "True if the expression contains no variables.",
   "print((x - x + 3).isNumericalConstant())", returns="bool"),
]))

# ------------------------------------------------------------------ G
G.append(("cons", "Constraints",
 "A constraint is an expression compared with `<=`, `>=` or `==`; PuLP keeps a stored copy in the problem.", [
 E("<=   >=   ==", "expr <= rhs    expr >= rhs    expr == rhs",
   "The three allowed senses. Variables may appear on both sides; PuLP moves them left. Strict `<`, `>` and `!=` are not allowed.",
   "k = (2*x + y >= y + 3)\nprint(k)", returns="LpConstraint"),
 E("naming constraints", "prob += expr <= rhs, f\"name_{index}\"",
   "Give every constraint a unique, meaningful name, usually built with an f-string inside a loop.",
   "for i in items:\n    prob += X[i] <= 3, f\"max_{i}\"\nprint([k.name for k in prob.constraints()][-3:])"),
 E("c.name", "c.name", "The constraint's name.", "print(c.name)", returns="str"),
 E("c.sense", "c.sense", "−1 for `<=`, 1 for `>=`, 0 for `==`.",
   "print(c.sense)", returns="int"),
 E("c.constant", "c.constant",
   "The constant kept on the left side, i.e. **minus** the right-hand side (−8 for `x + y <= 8`).",
   "print(c.constant)", returns="float"),
 E("c.changeRHS()", "c.changeRHS(new_rhs)", "Sets the right-hand side.",
   "c.changeRHS(9)\nprint(c)", returns="None"),
 E("c[var] = coef / c.set_coefficient()", "c[var] = coef    c.set_coefficient(var, coef)",
   "Changes the coefficient of a variable in a stored constraint.",
   "c[x] = 2\nc.set_coefficient(y, 3)\nprint(c)"),
 E("c.items() / keys() / values() / get()", "c.items()  c.keys()  c.values()  c.get(var)",
   "The constraint's terms and coefficients.",
   "print([(v.name, k) for v, k in c.items()], c.get(x))"),
 E("c.value()", "c.value()",
   "Left side minus right side at the current solution (≤ 0 means a `<=` constraint holds).",
   "print(c.value())", "solved", returns="float | None"),
 E("c.slack", "c.slack",
   "Unused amount after solving; 0 means the constraint is **binding**.",
   "print(c.slack)", "solved", returns="float | None"),
 E("c.pi", "c.pi",
   "Shadow price (dual value) after solving an **LP**: objective change per unit increase of the right-hand side. With CBC, maximization duals carry the opposite sign; check by re-solving.",
   "print(prob.get_constraint_by_name(\"weight\").pi)", "solved", returns="float | None"),
]))

# ------------------------------------------------------------------ H
G.append(("solve", "Solving",
 "`solve()` sends the model to a solver and returns an `LpSolveStats` object.", [
 E("prob.solve()", "stats = prob.solve()",
   "Solves with the default solver (CBC if installed) and prints its log.",
   "m = pulp.LpProblem(\"m\", pulp.LpMaximize)\nv = m.add_variable(\"v\", 0, 3)\nm += v\nst = m.solve(pulp.COIN_CMD(msg=False))\nprint(st.status_str, v.value())",
   "none", returns="LpSolveStats"),
 E("prob.solve(solver)", "stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))",
   "Solves with a chosen, configured solver object. Being explicit is best for reproducible research.",
   "stats = prob.solve(pulp.HiGHS(msg=False))\nprint(stats.solver, stats.status_str)", returns="LpSolveStats"),
 E("prob.resolve()", "stats = prob.resolve(solver=None)",
   "Re-solves after changes (for most solvers the same as `solve`).",
   "c.changeRHS(6)\nprint(prob.resolve(pulp.COIN_CMD(msg=False)).objective)", "solved", returns="LpSolveStats"),
 E("prob.sequentialSolve()", "prob.sequentialSolve([obj1, obj2, …], absoluteTols=None, relativeTols=None, solver=None)",
   "Lexicographic optimization: best `obj1`; then best `obj2` while keeping `obj1` at its optimum; and so on. Adds the holding constraints to the problem.",
   "res = prob.sequentialSolve([3*x + 2*y, x],\n                           solver=pulp.COIN_CMD(msg=False))\nprint([r.status_str for r in res], x.value())",
   returns="list[LpSolveStats]"),
 E("pulp.COIN_CMD()", "pulp.COIN_CMD(msg=True, timeLimit=None, gapRel=None, gapAbs=None, threads=None, warmStart=False, presolve=None, cuts=None, strong=None, maxNodes=None, randomSeed=None, options=None, keepFiles=False, logPath=None, path=None, mip=True, timeMode=\"elapsed\")",
   "The CBC solver (install with `pip install \"pulp[cbc]\"`). Replaces PuLP 2.x/3.x `PULP_CBC_CMD`.",
   "s = pulp.COIN_CMD(msg=False, timeLimit=30, gapRel=0.01)\nprint(s.toDict())", "none", returns="solver"),
 E("pulp.HiGHS()", "pulp.HiGHS(msg=True, timeLimit=None, gapRel=None, gapAbs=None, threads=None, warmStart=False, logPath=None, mip=True, **highs_options)",
   "The HiGHS solver through its Python package (`pip install highspy`). Fast; duals use the textbook sign.",
   "print(pulp.HiGHS(msg=False).available())", "none", returns="solver"),
 E("pulp.HiGHS_CMD()", "pulp.HiGHS_CMD(msg=True, timeLimit=None, gapRel=None, gapAbs=None, threads=None, options=None, path=None)",
   "HiGHS through its command-line program.", "print(pulp.HiGHS_CMD().name)", "none"),
 E("pulp.GLPK_CMD()", "pulp.GLPK_CMD(msg=True, timeLimit=None, options=None, path=None)",
   "The GLPK solver (needs the `glpsol` program).", "print(pulp.GLPK_CMD(msg=False).name)", "none"),
 E("other solver classes", "pulp.SCIP_PY()  pulp.SCIP_CMD()  pulp.CPSAT()  pulp.GLOP()  pulp.GUROBI()  pulp.GUROBI_CMD()  pulp.CPLEX_PY()  pulp.CPLEX_CMD()  pulp.XPRESS_PY()  pulp.MOSEK()  pulp.COPT()",
   "Interfaces to SCIP, OR-Tools (CP-SAT, GLOP), Gurobi, CPLEX, Xpress, MOSEK and COPT. Same `solve(solver)` usage; the solver package and any licence must be installed.",
   "print(pulp.GUROBI(msg=False).available())", "none"),
 E("pulp.listSolvers()", "pulp.listSolvers(onlyAvailable=False)",
   "Names of solver interfaces; with `onlyAvailable=True`, only those installed and working on this machine.",
   "print(pulp.listSolvers(onlyAvailable=True))", "none", returns="list[str]"),
 E("pulp.getSolver()", "pulp.getSolver(\"SolverName\", **options)",
   "Creates a solver from its name, e.g. from a configuration file or command-line argument.",
   "s = pulp.getSolver(\"COIN_CMD\", msg=False, timeLimit=5)\nprint(type(s).__name__, s.timeLimit)", "none"),
 E("solver.available()", "solver.available()",
   "Whether the solver can run here (truthy, e.g. the executable's path) or not (False).",
   "print(bool(pulp.COIN_CMD().available()))", "none"),
 E("solver.toDict() / getSolverFromDict()", "solver.toDict()   solver.toJson(f)   pulp.getSolverFromDict(d)   pulp.getSolverFromJson(f)",
   "Save solver settings with your results and recreate the identical solver later.",
   "d = pulp.COIN_CMD(msg=False, timeLimit=9).toDict()\nprint(pulp.getSolverFromDict(d).timeLimit)", "none"),
]))

# ------------------------------------------------------------------ I
OPTS = ("solveropts", "Solver options (keyword arguments)",
 "Pass these when creating a solver object, e.g. `pulp.COIN_CMD(msg=False, timeLimit=60)`. Not every solver accepts every option.", [
 E("msg", "msg=True | False", "Print the solver's log (True) or stay quiet (False).",
   "print(pulp.COIN_CMD(msg=False).msg)", "none"),
 E("timeLimit", "timeLimit=seconds", "Stop after this many seconds and return the best solution found (status `TimeLimit`).",
   "print(pulp.COIN_CMD(timeLimit=60).timeLimit)", "none"),
 E("gapRel", "gapRel=0.01", "Stop when the relative optimality gap is at most this value (0.01 = 1%).",
   "print(pulp.COIN_CMD(gapRel=0.005).optionsDict)", "none"),
 E("gapAbs", "gapAbs=value", "Stop when the absolute gap (in objective units) is at most this value.",
   "print(pulp.COIN_CMD(gapAbs=10).optionsDict)", "none"),
 E("threads", "threads=n", "Number of CPU threads the solver may use.",
   "print(pulp.COIN_CMD(threads=4).optionsDict)", "none"),
 E("warmStart", "warmStart=True", "Start from values given with `v.setInitialValue(...)`.",
   "print(pulp.COIN_CMD(warmStart=True).optionsDict)", "none"),
 E("presolve / cuts / strong (CBC)", "presolve=True|False  cuts=True|False  strong=n",
   "Turn CBC's presolve and cutting planes on or off; `strong` sets the number of strong-branching candidates.",
   "print(pulp.COIN_CMD(presolve=False, cuts=True).optionsDict)", "none"),
 E("maxNodes, randomSeed (CBC)", "maxNodes=n   randomSeed=k",
   "Limit branch-and-bound nodes; fix the random seed for reproducible runs.",
   "print(pulp.COIN_CMD(maxNodes=1000, randomSeed=42).optionsDict)", "none"),
 E("options", "options=[\"key value\", …]", "Extra solver-specific command-line options passed through unchanged.",
   "print(pulp.COIN_CMD(options=[\"allowableGap 5\"]).options)", "none"),
 E("logPath", "logPath=\"run.log\"", "Write the solver log to a file.",
   "print(pulp.COIN_CMD(logPath=\"run.log\").optionsDict)", "none"),
 E("keepFiles", "keepFiles=True", "Keep the temporary model/solution files the solver used (debugging).",
   "print(pulp.COIN_CMD(keepFiles=True).keepFiles)", "none"),
 E("path", "path=\"/full/path/to/solver\"", "Use a specific solver executable instead of the one PuLP finds.",
   "print(pulp.COIN_CMD().path is not None)", "none"),
 E("mip", "mip=False", "Ignore integrality and solve the LP relaxation (False), or solve the MIP (True, default).",
   "print(pulp.COIN_CMD(mip=False).mip)", "none"),
])
G.append(OPTS)

# ------------------------------------------------------------------ J
G.append(("stats", "Results: the LpSolveStats object",
 "Returned by `solve()`. Check `has_solution` before reading values.", [
 E("stats.status", "stats.status", "Why the solver stopped, as an `LpSolveStatus` member (an integer enum).",
   "print(stats.status, int(stats.status))", "solved", returns="LpSolveStatus"),
 E("stats.status_str", "stats.status_str", "The status as readable text: `Optimal`, `Infeasible`, `TimeLimit`, …",
   "print(stats.status_str)", "solved", returns="str"),
 E("stats.has_solution", "stats.has_solution", "True whenever a feasible solution is available, whatever the stop reason. **Check this first.**",
   "print(stats.has_solution)", "solved", returns="bool"),
 E("stats.objective", "stats.objective", "Objective value of the returned solution.",
   "print(stats.objective)", "solved", returns="float | None"),
 E("stats.best_bound", "stats.best_bound", "Proven bound on the optimal value, for MIPs (`None` for pure LPs).",
   "print(st.objective, st.best_bound)", "mip", returns="float | None"),
 E("stats.gap_rel / gap_abs", "stats.gap_rel   stats.gap_abs", "Relative and absolute optimality gap at the end, for MIPs (0 = proven optimal; `None` for pure LPs).",
   "print(st.gap_rel, st.gap_abs)", "mip", returns="float | None"),
 E("stats.time / cpu_time", "stats.time   stats.cpu_time", "Wall-clock and CPU seconds.",
   "print(round(stats.time, 3) >= 0)", "solved", returns="float"),
 E("stats.solver / solver_version", "stats.solver   stats.solver_version", "Which solver ran (and its version, when reported).",
   "print(stats.solver)", "solved", returns="str"),
 E("stats.num_variables / num_constraints / is_mip", "stats.num_variables  stats.num_constraints  stats.is_mip",
   "Size and type of the model that was solved.",
   "print(stats.num_variables, stats.num_constraints, stats.is_mip)", "solved"),
 E("stats.nodes / root_time / solver_status", "stats.nodes  stats.root_time  stats.solver_status  stats.logs",
   "Extra details parsed from the solver log (CBC, CPLEX, Gurobi, CP-SAT), including the solver's own status message.",
   "print(st.solver_status, \"| nodes:\", st.nodes)", "mip"),
 E("stats.toDict() / toJson()", "stats.toDict()   stats.toJson(filename)", "All statistics as a dict or JSON file, for experiment logs.",
   "print(sorted(stats.toDict())[:5])", "solved", returns="dict"),
 E("print(stats)", "print(stats)", "A one-line summary of the solve.",
   "print(stats)", "solved"),
]))

# ------------------------------------------------------------------ K
G.append(("status", "Status codes: LpSolveStatus",
 "Compare with `stats.status == pulp.LpSolveStatus.Optimal`. A robust success test: `stats.has_solution and (stats.status == pulp.LpSolveStatus.Optimal or (stats.gap_rel or 0) <= 1e-6)`.", [
 E("Optimal (1)", "pulp.LpSolveStatus.Optimal", "Proven optimal.", "print(int(pulp.LpSolveStatus.Optimal))", "none"),
 E("NotSolved (0)", "pulp.LpSolveStatus.NotSolved", "Not solved yet, or the solve did not finish.", "print(int(pulp.LpSolveStatus.NotSolved))", "none"),
 E("Infeasible (−1)", "pulp.LpSolveStatus.Infeasible", "No solution satisfies all constraints.",
   "m = pulp.LpProblem(\"m\")\nv = m.add_variable(\"v\", 0)\nm += v\nm += v >= 5\nm += v <= 3\nprint(m.solve(pulp.COIN_CMD(msg=False)).status_str)", "none"),
 E("Unbounded (−2)", "pulp.LpSolveStatus.Unbounded", "The objective can improve without limit; usually a missing constraint or bound.",
   "m = pulp.LpProblem(\"m\", pulp.LpMaximize)\nv = m.add_variable(\"v\", 0)\nm += v\nm += v >= 1\nprint(m.solve(pulp.COIN_CMD(msg=False)).status_str)", "none"),
 E("Undefined (−3)", "pulp.LpSolveStatus.Undefined", "The solver could not decide (often numerical trouble).", "print(int(pulp.LpSolveStatus.Undefined))", "none"),
 E("TimeLimit (−4)", "pulp.LpSolveStatus.TimeLimit", "Stopped at the time limit; check `has_solution` and the gap.", "print(int(pulp.LpSolveStatus.TimeLimit))", "none"),
 E("GapLimit (−7)", "pulp.LpSolveStatus.GapLimit", "Stopped because the gap tolerance was met. With CBC in 4.3.1 this also appears for \"optimal within tolerance\", even at gap 0.", "print(int(pulp.LpSolveStatus.GapLimit))", "none"),
 E("other limits", "MemoryLimit (−5)  NodeLimit (−6)  IterationLimit (−8)  SolutionLimit (−9)  Interrupted (−10)  Stopped (−11)  NumericalError (−12)",
   "Other stop reasons; a solution may or may not be available.",
   "print([s.name for s in pulp.LpSolveStatus][-4:])", "none"),
]))

# ------------------------------------------------------------------ L
G.append(("util", "Values and utility functions", "Helpers for reading values and preparing data.", [
 E("pulp.value()", "pulp.value(x)",
   "Value of a variable, expression or number (numbers are returned unchanged). The usual way to read the objective: `pulp.value(prob.objective)`.",
   "print(pulp.value(prob.objective), pulp.value(7))", "solved", returns="float | None"),
 E("pulp.valueOrDefault()", "pulp.valueOrDefault(x)", "Like `value`, but returns a default instead of `None`.",
   "print(pulp.valueOrDefault(x))", returns="float"),
 E("pulp.makeDict()", "pulp.makeDict([keys1, keys2, …], nested_list, default=None)",
   "Turns a table (nested lists) into a nested dict keyed by the given labels.",
   "cost = pulp.makeDict([[\"A\", \"B\"], [\"c1\", \"c2\"]], [[1, 2], [3, 4]])\nprint(cost)", "none"),
 E("pulp.splitDict()", "pulp.splitDict({key: [v1, v2, …], …})",
   "Splits a dict of lists into several dicts, one per position.",
   "cost, cap = pulp.splitDict({\"A\": [4, 100], \"B\": [6, 80]})\nprint(cost, cap)", "none"),
 E("pulp.read_table()", "pulp.read_table(text, type, transpose=False)",
   "Parses a whitespace table typed as a string into a dict keyed by (row, column).",
   "t = \"\"\"\n   c1 c2\nA  1  2\nB  3  4\n\"\"\"\nprint(pulp.read_table(t, int))", "none"),
 E("pulp.allcombinations() / allpermutations()", "pulp.allcombinations(items, k)   pulp.allpermutations(items, k)",
   "All combinations (or permutations) of size 1 up to k, e.g. to enumerate subsets for cuts.",
   "print(list(pulp.allcombinations([\"a\", \"b\", \"c\"], 2)))", "none"),
 E("pulp.EPS", "pulp.EPS", "PuLP's default small tolerance (1e-07).", "print(pulp.EPS)", "none"),
]))

# ------------------------------------------------------------------ M
G.append(("errors", "Exceptions", "What PuLP raises and the usual causes.", [
 E("pulp.PulpError", "pulp.PulpError",
   "General PuLP error: no solver available, repeated variable or constraint names, invalid model operations.",
   "m = pulp.LpProblem(\"m\")\na = m.add_variable(\"v\", 0)\nb = m.add_variable(\"v\", 0)\nm += a + b\ntry:\n    m.solve(pulp.COIN_CMD(msg=False))\nexcept pulp.PulpError as err:\n    print(type(err).__name__, err)", "none"),
 E("pulp.PulpSolverError", "pulp.PulpSolverError",
   "A solver failed to run (e.g. its program is missing) or returned something PuLP could not read.",
   "print(issubclass(pulp.PulpSolverError, Exception))", "none"),
 E("TypeError (non-linear)", "x * y   abs(x)   x ** 2   3 / x   x < 3",
   "Raised immediately for operations that are not linear. See Chapter 8 for linear reformulations.",
   "try:\n    x * y\nexcept TypeError as e:\n    print(e)"),
]))

# ------------------------------------------------------------------ N
G.append(("python", "Python patterns used with PuLP",
 "Plain Python that appears in almost every model.", [
 E("generator inside lpSum", "pulp.lpSum(expr for i in I)   pulp.lpSum(expr for i in I for j in J if cond)",
   "Express Σ over one or more index sets, optionally filtered.",
   "print(pulp.lpSum(X[i] for i in items if i != \"b\"))"),
 E("loop for \"for all\" constraints", "for i in I:\n    prob += …, f\"name_{i}\"",
   "One constraint per index value.",
   "for i in items:\n    prob += X[i] >= 0.5, f\"min_{i}\"\nprint(prob.numConstraints())"),
 E("dict comprehension for data", "{(i, j): table[a][b] for a, i in enumerate(I) for b, j in enumerate(J)}",
   "Turn a table (list of rows) into a dict keyed by index pairs.",
   "I, J = [\"P1\", \"P2\"], [\"A\", \"B\"]\nrows = [[4, 6], [5, 3]]\ncost = {(i, j): rows[a][b] for a, i in enumerate(I)\n        for b, j in enumerate(J)}\nprint(cost)", "none"),
 E("dict(zip())", "dict(zip(keys, values))", "Pair two parallel lists into a lookup table.",
   "print(dict(zip([\"Jan\", \"Feb\"], [100, 120])))", "none"),
 E("previous period", "prev = I[t-1] if t > 0 else start",
   "The standard pattern for inventory or state linking across periods.",
   "start, T = 5, range(3)\nI_ = {t: prob.add_variable(f\"inv{t}\", 0) for t in T}\nprev = [I_[t-1] if t > 0 else start for t in T]\nprint(prev)"),
 E("wrap-around index", "(t - 1) % n", "Cyclic schedules: the period before 0 is n − 1.",
   "print([(t - 1) % 6 for t in range(6)])", "none"),
 E("itertools", "itertools.product(I, J)   itertools.combinations(S, 2)   itertools.permutations(S, 2)",
   "All pairs, unordered pairs, or ordered pairs: handy for routing and sequencing constraints.",
   "import itertools\nprint(list(itertools.combinations(\"abc\", 2)))", "none"),
 E("defaultdict(list)", "groups = collections.defaultdict(list)",
   "Group variables by an index once, instead of filtering a big list inside every constraint (much faster for large models).",
   "import collections\ng = collections.defaultdict(list)\nfor i in items:\n    g[w[i] > 1].append(X[i])\nprint({k: len(v) for k, v in g.items()})"),
 E("reading results safely", "v.value() > 0.5   abs(v.value()) > 1e-6   round(v.value())",
   "Compare with tolerances, never `== 1` or `== 0`: solvers work in floating point.",
   "print([i for i in items if X[i].value() > 1e-6])", "solved"),
 E("results to pandas", "pd.DataFrame([{\"key\": k, \"value\": v.value()} for k, v in X.items()])",
   "Collect variable values into a DataFrame for analysis, plots and export.",
   "import pandas as pd\ndf = pd.DataFrame([{\"item\": k, \"qty\": v.value()} for k, v in X.items()])\nprint(df.to_string(index=False))", "solved"),
]))

# ------------------------------------------------------------------ O
LEGACY = [
 ("LpVariable(\"x\", 0, 10)", "prob.add_variable(\"x\", 0, 10)"),
 ("LpVariable.dicts(\"x\", I, 0)", "prob.add_variable_dicts(\"x\", I, 0)"),
 ("LpVariable.dict(\"x\", I, 0)", "prob.add_variable_dict(\"x\", I, 0)"),
 ("LpVariable.matrix(\"x\", I, 0)", "prob.add_variable_matrix(\"x\", I, 0)"),
 ("prob.addVariable(x) / addVariables(xs)", "not needed (variables belong to their problem)"),
 ("LpAffineExpression({x: 1})", "LpAffineExpression.from_dict({x: 1})"),
 ("LpAffineExpression([(x, 1)])", "LpAffineExpression.from_list([(x, 1)])"),
 ("LpConstraint(e, LpConstraintLE, \"c\", 10)", "prob += e <= 10, \"c\""),
 ("prob.constraints[\"c\"]", "prob.get_constraint_by_name(\"c\")"),
 ("prob.constraints.items()", "prob.constraints()  (a list; use c.name)"),
 ("status = prob.solve()", "stats = prob.solve()"),
 ("LpStatus[prob.status]", "stats.status_str"),
 ("prob.status == LpStatusOptimal", "stats.status == LpSolveStatus.Optimal"),
 ("prob.sol_status", "stats.has_solution"),
 ("prob.solutionTime", "stats.time"),
 ("prob.bestBound", "stats.best_bound"),
 ("PULP_CBC_CMD(msg=0)", "COIN_CMD(msg=False)  (pip install \"pulp[cbc]\")"),
 ("getSolver(\"PULP_CBC_CMD\")", "getSolver(\"COIN_CMD\")"),
 ("from pulp.apis.coin_api import …", "from pulp.apis.coin import …"),
 ("makeElasticSubProblem / FixedElasticSubProblem", "explicit slack (deviation) variables"),
 ("prob.extend(…)", "add the constraints explicitly"),
 ("pickle.dumps(prob)", "prob.toDict() / prob.toJson(…)"),
 ("y.cat == \"Binary\"", "y.isBinary()"),
]


def all_entries():
    for gid, title, intro, entries in G:
        for k, e in enumerate(entries, 1):
            yield gid, k, e
