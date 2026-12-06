Absolute gap
:   Incumbent value minus best bound, in objective units. Set a tolerance with `gapAbs`.

Affine expression
:   A linear expression plus a constant, such as $3x + 2y - 5$. PuLP's class for it is `LpAffineExpression`.

AHP (Analytic Hierarchy Process)
:   A method for turning pairwise importance judgements into criterion weights (Example R04).

Alternative optima
:   Several different solutions with the same optimal objective value.

Basic feasible solution
:   A corner point (vertex) of an LP's feasible region; the simplex method moves between them.

Big-M
:   A large constant used with a binary variable to switch a constraint on or off (Section 8.1).

Binary variable
:   An integer variable restricted to 0 or 1, used for yes/no decisions.

Binding constraint
:   A constraint satisfied with equality at the solution (zero slack). Also called *tight* or *active*.

Bound (best bound)
:   A value that no feasible solution can beat, obtained from LP relaxations during branch-and-bound.

Branch-and-bound
:   The search method for integer programs: solve relaxations, split on fractional variables, prune hopeless branches (Section 1.6).

CBC
:   COIN-OR Branch and Cut, a free open-source MILP solver; used via `COIN_CMD`.

Column generation
:   Solving a model with very many variables by adding promising ones iteratively, guided by duals (Example H09).

Constraint
:   A rule every acceptable solution must satisfy, written with `<=`, `>=` or `==`.

Continuous variable
:   A variable that may take any real value within its bounds.

Convex
:   A set with no dents (any segment between two of its points stays inside); LP feasible regions are convex, so local optima are global.

Cutting plane (cut)
:   An inequality added to remove fractional LP solutions without removing integer ones.

CVaR (Conditional Value-at-Risk)
:   The average outcome in the worst $\alpha$ fraction of scenarios; can be optimized with linear constraints (Example R10).

Decision variable
:   An unknown quantity chosen by the solver.

Dual / shadow price
:   For an LP constraint, the change in the optimal objective per unit increase in the right-hand side. PuLP: `constraint.pi`.

Duality
:   Every LP has a paired "dual" LP whose optimal value equals the original's; the basis of sensitivity analysis.

EVPI (expected value of perfect information)
:   How much better the expected objective would be with perfect forecasts (Example H06).

Feasible region
:   The set of all solutions satisfying every constraint.

Feasible / infeasible solution
:   A solution that does / does not satisfy all constraints.

Fixed charge
:   A cost paid once if an activity is used at all, modelled with a binary variable (Section 8.6).

Free variable
:   A variable without bounds (it can be negative).

Gap (relative optimality gap)
:   |incumbent − best bound| ÷ |incumbent|. Zero means proven optimal. PuLP: `stats.gap_rel`.

GapLimit
:   PuLP 4 status meaning the solver stopped because the gap tolerance was reached (Section 7.4).

Goal programming
:   Optimizing weighted deviations from targets instead of hard constraints (Section 8.11).

HiGHS
:   A fast free open-source LP/MILP solver; used via `HiGHS` or `HiGHS_CMD`.

Incumbent
:   The best feasible integer solution found so far during a search.

Infeasible model
:   A model whose constraints contradict each other, so no solution exists.

Integer variable
:   A variable restricted to whole numbers.

IIS (irreducible infeasible subsystem)
:   A smallest set of constraints that is infeasible on its own.

Lazy constraint
:   A constraint added only when a solution violates it (Example H01's loop).

Linear program (LP)
:   An optimization model with a linear objective, linear constraints and continuous variables.

Linearization
:   Rewriting a non-linear rule exactly (or approximately) with linear constraints, often with binaries (Chapter 8).

LP file / MPS file
:   Standard text formats for optimization models (`writeLP`, `writeMPS`).

LP relaxation
:   The model with integer requirements removed; gives a bound for the integer problem.

MILP / MIP
:   Mixed-integer (linear) program: some variables integer or binary, the rest continuous.

Modelling language
:   Software that translates a readable model into solver input; PuLP is one.

MTZ constraints
:   Miller–Tucker–Zemlin subtour-elimination constraints using visit-order variables (Example H01).

NP-hard
:   A class of problems for which no polynomial-time algorithm is known; most integer programs belong to it.

Objective function
:   The quantity to minimize or maximize.

Optimal solution / optimal value
:   A feasible solution with the best objective value, and that value.

p-median
:   Choose $p$ facilities minimizing the total (weighted) distance from demand points to their nearest facility (H10, R01).

Parameter
:   A known number (data) in a model, as opposed to a variable.

Pareto optimal
:   A solution that cannot improve one objective without worsening another (Example M07).

Piecewise-linear function
:   A function made of straight segments between breakpoints (Section 8.7, Example H07).

Presolve
:   Simplifications a solver applies before the main algorithm.

Pruning
:   Discarding a branch whose bound cannot beat the incumbent.

Reduced cost
:   For a variable at zero in an LP solution, how much its objective coefficient must improve before it becomes worth using. PuLP: `variable.dj`.

Right-hand side (RHS)
:   The constant side of a constraint, e.g. 240 in $4x + 3y \le 240$.

Scenario
:   One possible realization of uncertain data, with a probability (H06, R10).

Semi-continuous variable
:   A variable that is either 0 or between a lower and an upper bound (Section 8.6).

Sensitivity analysis
:   Studying how the optimal solution changes with the data (duals, reduced costs, ranges, re-solving).

Set covering
:   Choose a minimum-cost collection of sets so that every element is covered (Example M03).

Simplex method
:   The classic LP algorithm that walks along edges of the feasible region from corner to corner.

Slack
:   For a constraint, the unused amount (RHS minus LHS for $\le$). PuLP: `constraint.slack`.

Soft constraint
:   A rule that may be violated at a penalty (Section 8.11).

SOS2 (special ordered set of type 2)
:   A set of variables of which at most two adjacent ones may be non-zero; used for piecewise-linear functions.

Solver
:   The program that runs the optimization algorithms (CBC, HiGHS, Gurobi, …).

Status
:   The solver's report of how a solve ended (Optimal, Infeasible, TimeLimit, …). PuLP 4: `stats.status_str`.

Stochastic programming
:   Optimization with uncertain data represented by scenarios; decisions made before and after uncertainty is revealed (Example H06).

Subtour
:   A closed loop that does not visit all nodes, which must be forbidden in routing models.

Symmetry breaking
:   Constraints that remove equivalent copies of solutions to speed up search (Section 8.12).

Totally unimodular
:   A property of some constraint matrices (transportation, assignment, network flow) that guarantees integer LP solutions for integer data.

Unbounded model
:   A model whose objective can improve without limit, usually because a constraint or bound is missing.

Valid inequality
:   A constraint satisfied by all integer solutions that tightens the LP relaxation.

VSS (value of the stochastic solution)
:   The expected gain from solving the stochastic model instead of planning with average values (Example H06).

Warm start
:   Giving the solver an initial solution to start from (`setInitialValue`, `warmStart=True`).
