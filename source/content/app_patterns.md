Each row gives a modelling situation, the standard formulation, and where to see it worked out in full.

| Situation | Standard formulation | See |
|---|---|---|
| choose quantities under resource limits | LP: maximize profit, $\sum_j a_{ij} x_j \le b_i$ | E01, E10 |
| meet requirements at minimum cost | LP: minimize cost, $\sum_j a_{ij} x_j \ge r_i$ | E02, E08 |
| share of a total | $x_i \ge \alpha \sum_j x_j$ | E03 |
| whole units | `cat="Integer"` | E04, E09 |
| yes/no selection under a budget | knapsack: binary $y_i$, $\sum w_i y_i \le W$ | E05, M10, R07 |
| ship from sources to destinations | transportation: $\sum_d x_{sd} \le s_s$, $\sum_s x_{sd} = d_d$ | E06 |
| one-to-one matching | assignment: $\sum_j y_{ij} = 1$, $\sum_i y_{ij} = 1$ | E07 |
| cover time periods with shifts | $\sum_{\text{shifts covering } t} x_s \ge d_t$ | E09, M09, R02 |
| stock carried between periods | $I_{t-1} + x_t - d_t = I_t$ | M01, H04, R05 |
| open facilities with fixed costs | $x_{ij} \le K_i y_i$ (+ $x_{ij} \le d_j y_i$) | M02, H05 |
| serve everyone within a standard | set cover: $\sum_{s \in S(n)} y_s \ge 1$ | M03 |
| best coverage with $p$ facilities | max cover: $z_n \le \sum_{s \in S(n)} y_s$, $\sum y_s = p$ | M03 |
| minimize average distance with $p$ facilities | p-median: $\sum_j x_{ij} = 1$, $x_{ij} \le y_j$, $\sum y_j = p$ | H10, R01 |
| paths and flows in networks | flow conservation: out − in = supply | M04, M05 |
| conflicts (no two together) | $x_{es} + x_{fs} \le 1$ | M06 |
| trade-off between objectives | weighted sum / ε-constraint / lexicographic | M07, R08 |
| identical bins or machines | $\sum_i w_i x_{ib} \le C u_b$, $u_b \ge u_{b+1}$ | M08 |
| fairness | minimize $z$, $z \ge load_k$ | M09, R02 |
| logical rules between decisions | $a \le b$, $a + b \le 1$, $a \le b + c$ | M10, Ch. 8 |
| tours visiting every node | TSP: degree constraints + MTZ or subtour cuts | H01 |
| vehicle routes with capacity | CVRP: load variables $l_j \ge l_i + q_j - Q(1 - x_{ij})$ | H02 |
| machine sequencing | disjunctive big-M with ordering binaries | H03 |
| setups in production | $x_{it} \le M_{it} y_{it}$, setup time in capacity | H04 |
| decisions before uncertainty | two-stage stochastic program; VSS, EVPI | H06 |
| volume discounts, economies of scale | λ-formulation + adjacency binaries (SOS2) | H07 |
| on/off units over time | start indicators, ramping, minimum up-time | H08 |
| huge numbers of possible patterns | column generation with duals | H09 |
| risk aversion over scenarios | CVaR: $\max \eta - \frac{1}{\alpha S}\sum u_s$, $u_s \ge \eta - profit_s$ | R10 |
| priorities from expert judgement | AHP weights → weighted objective | R04 |
| time-discounted allocation | utility $\alpha_i \delta^{t}$ in the objective | R03 |
| estimate parameters, then optimize | regression → optimization → sweep | R08 |
| robust regression | L1 / Chebyshev fits as LPs | Sec. 8.2, 8.3 |
| find conflicting rules | soften with violation variables | Sec. 9.2 |
