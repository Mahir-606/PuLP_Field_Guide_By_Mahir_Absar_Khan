<p align="center">
  <img src="assets/cover.png" width="330" alt="PuLP: Linear &amp; Integer Optimization in Python — book cover">
  &nbsp;&nbsp;
  <img src="assets/syntax-reference-cover.png" width="330" alt="PuLP Syntax Reference — cover">
</p>

<h1 align="center">PuLP: Linear &amp; Integer Optimization in Python</h1>
<h3 align="center">A Field Guide &amp; Reference — by Mahir Absar Khan</h3>

<p align="center">
  <img alt="PuLP 4.3.1" src="https://img.shields.io/badge/PuLP-4.3.1-1f7a6d">
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-12324a">
  <img alt="Examples tested" src="https://img.shields.io/badge/examples-91%20runnable%2C%20all%20tested-d48a19">
  <img alt="Code: MIT" src="https://img.shields.io/badge/code-MIT-4a4fb0">
  <img alt="Pages" src="https://img.shields.io/badge/book-256%20pages-b0324a">
</p>

A practical book for students and researchers who build **linear and integer optimization models in Python with PuLP**: for assignments, theses and research projects. It is meant to stay open beside your editor for the moments when you are stuck or cannot remember the syntax.

- **Concepts in plain language**: decision variables, objectives, constraints, LP/IP/MILP, simplex, branch-and-bound, duality, shadow prices, gaps.
- **Every PuLP syntax explained**, written for **PuLP 4** (what `pip install pulp` gives you today), with a full guide to reading older PuLP 2.x/3.x code.
- **40 complete problems**, 10 easy, 10 medium, 10 hard and 10 reconstructed from recent research papers, each with the full question, the model on paper, **every line of code explained beside it**, and the **real output**.
- **A complete syntax reference**: 158 entries with structure, meaning, return value and a tested example.
- Quick Finder, cheat sheet, formulation patterns, glossary, bibliography and a linked index. Every table-of-contents entry is clickable.

## 📘 Download

| | |
|---|---|
| **The book** (256 pages) | [`book/PuLP_Field_Guide_Mahir_Absar_Khan.pdf`](book/PuLP_Field_Guide_Mahir_Absar_Khan.pdf) |
| **Syntax reference** (34 pages, stand-alone) | [`book/PuLP_Syntax_Reference_Mahir_Absar_Khan.pdf`](book/PuLP_Syntax_Reference_Mahir_Absar_Khan.pdf) |
| **All code examples** (91 runnable files) | [`examples/`](examples) |

<p align="center">
  <img src="assets/contents-page.png" width="270" alt="Contents page">
  <img src="assets/sample-example-page.png" width="270" alt="An example page with line-by-line explanations">
  <img src="assets/sample-syntax-page.png" width="270" alt="A syntax reference page">
</p>

## 🚀 Quick start

```bash
git clone https://github.com/Mahir-606/PuLP_Field_Guide_By_Mahir_Absar_Khan.git
cd PuLP_Field_Guide_By_Mahir_Absar_Khan
python -m pip install -r requirements.txt
python examples/01_easy/E01_the_furniture_workshop_your_first_complete_model.py
python examples/run_all.py          # runs every example and reports pass/fail
```

PuLP 4 needs **Python 3.12 or newer**. The `[cbc]` extra installs the free CBC solver; `highspy` adds the HiGHS solver.

## 📑 What's in the book

| Part | Contents |
|---|---|
| **I. Foundations** | 1 Optimization in plain language · 2 Installing PuLP and its solvers · 3 The anatomy of a PuLP model |
| **II. The PuLP Language** | 4 Problems · 5 Decision variables · 6 Expressions, objectives and constraints · 7 Solving and reading results · 8 The modelling toolbox (linearization tricks) · 9 Debugging, errors and performance · 10 Reading older PuLP code (2.x/3.x) |
| **III. Ten Easy Problems** | E01–E10 |
| **IV. Ten Medium Problems** | M01–M10 |
| **V. Ten Hard Problems** | H01–H10 |
| **VI. PuLP in Research** | R01–R10 |
| **VII. Reference** | A Cheat sheet · B Complete PuLP syntax reference · C Formulation patterns · D Glossary · Bibliography · Index |

### Easy problems
| ID | Problem |
|---|---|
| [E01](examples/01_easy/E01_the_furniture_workshop_your_first_complete_model.py) | The Furniture Workshop: Your First Complete Model |
| [E02](examples/01_easy/E02_the_student_diet_data_in_dictionaries.py) | The Student Diet: Data in Dictionaries |
| [E03](examples/01_easy/E03_splitting_an_investment_percentage_rules.py) | Splitting an Investment: Percentage Rules |
| [E04](examples/01_easy/E04_buses_for_a_school_trip_integer_variables.py) | Buses for a School Trip: Integer Variables |
| [E05](examples/01_easy/E05_packing_a_hiking_bag_binary_choices.py) | Packing a Hiking Bag: Binary Choices |
| [E06](examples/01_easy/E06_shipping_cement_across_bangladesh_the_transporta.py) | Shipping Cement Across Bangladesh: The Transportation Problem |
| [E07](examples/01_easy/E07_assigning_analysts_to_tasks_the_assignment_probl.py) | Assigning Analysts to Tasks: The Assignment Problem |
| [E08](examples/01_easy/E08_mixing_poultry_feed_the_blending_problem.py) | Mixing Poultry Feed: The Blending Problem |
| [E09](examples/01_easy/E09_staffing_a_24_hour_help_desk_covering_shifts.py) | Staffing a 24-Hour Help Desk: Covering Shifts |
| [E10](examples/01_easy/E10_what_is_one_more_hour_worth_shadow_prices_and_sl.py) | What Is One More Hour Worth? Shadow Prices and Slack |

### Medium problems
| ID | Problem |
|---|---|
| [M01](examples/02_medium/M01_six_months_in_a_garment_factory_production_and_i.py) | Six Months in a Garment Factory: Production and Inventory Over Time |
| [M02](examples/02_medium/M02_where_to_open_warehouses_capacitated_facility_lo.py) | Where to Open Warehouses: Capacitated Facility Location |
| [M03](examples/02_medium/M03_ambulance_stations_set_covering_and_maximal_cove.py) | Ambulance Stations: Set Covering and Maximal Covering |
| [M04](examples/02_medium/M04_the_fastest_route_shortest_path_as_a_network_flo.py) | The Fastest Route: Shortest Path as a Network-Flow LP |
| [M05](examples/02_medium/M05_relief_supplies_through_hubs_minimum_cost_flow_w.py) | Relief Supplies Through Hubs: Minimum-Cost Flow with Capacities |
| [M06](examples/02_medium/M06_scheduling_exams_without_clashes_graph_colouring.py) | Scheduling Exams Without Clashes: Graph Colouring |
| [M07](examples/02_medium/M07_cost_or_carbon_multi_objective_optimization.py) | Cost or Carbon? Multi-Objective Optimization |
| [M08](examples/02_medium/M08_loading_trucks_bin_packing_with_a_heuristic_warm.py) | Loading Trucks: Bin Packing with a Heuristic Warm-Up |
| [M09](examples/02_medium/M09_a_fair_nurse_roster_min_max_objectives_and_prefe.py) | A Fair Nurse Roster: Min–Max Objectives and Preferences |
| [M10](examples/02_medium/M10_choosing_research_projects_logical_rules_as_line.py) | Choosing Research Projects: Logical Rules as Linear Constraints |

### Hard problems
| ID | Problem |
|---|---|
| [H01](examples/03_hard/H01_the_travelling_salesperson_subtour_elimination_t_part1.py) | The Travelling Salesperson: Subtour Elimination Two Ways |
| [H02](examples/03_hard/H02_delivering_with_a_small_fleet_capacitated_vehicl.py) | Delivering with a Small Fleet: Capacitated Vehicle Routing |
| [H03](examples/03_hard/H03_job_shop_scheduling_disjunctive_constraints_and_.py) | Job-Shop Scheduling: Disjunctive Constraints and Makespan |
| [H04](examples/03_hard/H04_lot_sizing_with_setups_when_to_switch_production.py) | Lot Sizing with Setups: When to Switch Production Lines |
| [H05](examples/03_hard/H05_designing_a_two_echelon_supply_chain.py) | Designing a Two-Echelon Supply Chain |
| [H06](examples/03_hard/H06_deciding_capacity_before_demand_is_known_two_sta.py) | Deciding Capacity Before Demand Is Known: Two-Stage Stochastic Programming |
| [H07](examples/03_hard/H07_volume_discounts_piecewise_linear_costs_with_bin.py) | Volume Discounts: Piecewise-Linear Costs with Binary Variables |
| [H08](examples/03_hard/H08_keeping_the_lights_on_a_small_unit_commitment_mo.py) | Keeping the Lights On: A Small Unit-Commitment Model |
| [H09](examples/03_hard/H09_cutting_paper_rolls_column_generation.py) | Cutting Paper Rolls: Column Generation |
| [H10](examples/03_hard/H10_engineering_a_large_model_p_median_on_120_locati.py) | Engineering a Large Model: p-Median on 120 Locations |

### Research models
Each one states the research problem, cites the paper, summarises what the authors did, and builds a compact, runnable reconstruction of their model.

| ID | Problem |
|---|---|
| [R01](examples/04_research/R01_where_should_children_s_hospitals_be_a_p_median_.py) | Where Should Children's Hospitals Be? A p-Median Study of Travel Times |
| [R02](examples/04_research/R02_rostering_an_emergency_unit_reproducing_a_publis.py) | Rostering an Emergency Unit: Reproducing a Published Nurse-Scheduling ILP |
| [R03](examples/04_research/R03_rationing_vaccines_fairly_over_time_a_dynamic_al.py) | Rationing Vaccines Fairly Over Time: A Dynamic Allocation LP |
| [R04](examples/04_research/R04_allocating_covid_19_vaccines_with_ahp_and_intege.py) | Allocating COVID-19 Vaccines with AHP and Integer Programming |
| [R05](examples/04_research/R05_production_inventory_and_distribution_with_a_car.py) | Production, Inventory and Distribution with a Carbon Price |
| [R06](examples/04_research/R06_planning_biscuit_production_in_nepal_reproducing.py) | Planning Biscuit Production in Nepal: Reproducing a Factory ILP |
| [R07](examples/04_research/R07_defence_investment_portfolios_as_a_set_union_kna.py) | Defence Investment Portfolios as a Set-Union Knapsack |
| [R08](examples/04_research/R08_energy_aware_llm_serving_assigning_queries_to_mo.py) | Energy-Aware LLM Serving: Assigning Queries to Models |
| [R09](examples/04_research/R09_checking_llm_generated_optimization_models_execu.py) | Checking LLM-Generated Optimization Models: Execution Accuracy with PuLP |
| [R10](examples/04_research/R10_crop_planning_under_uncertainty_monte_carlo_scen.py) | Crop Planning Under Uncertainty: Monte Carlo Scenarios and a Risk-Averse Objective |

## 🗂️ Repository structure

```
book/        the book and the stand-alone syntax reference (PDF)
examples/    every code listing as a runnable, commented .py file, plus run_all.py
source/      the book's Markdown source and build scripts (WeasyPrint)
assets/      images used in this README
LICENSE      MIT License (code)
LICENSE-BOOK.md   all rights reserved (book text, figures, PDFs)
```

To rebuild the PDFs from source, see [`source/README.md`](source/README.md). The build runs every listing, so the printed outputs are always real.

## ⚖️ License

- **Code** (everything in `examples/` and the scripts in `source/`): [MIT License](LICENSE). Use it freely in your projects, assignments and research.
- **Book** (PDFs, text, figures, covers): © 2026 Mahir Absar Khan, **all rights reserved**. See [LICENSE-BOOK.md](LICENSE-BOOK.md). You are welcome to read and download it for personal study.

## 📎 Citation

If this book or its code helps your work, please cite it (GitHub's "Cite this repository" button uses [`CITATION.cff`](CITATION.cff)):

```bibtex
@book{khan2026pulp,
  author    = {Khan, Mahir Absar},
  title     = {PuLP: Linear \& Integer Optimization in Python --- A Field Guide \& Reference},
  year      = {2026},
  url       = {https://github.com/Mahir-606/PuLP_Field_Guide_By_Mahir_Absar_Khan}
}
```

## 👤 About the author

**Mahir Absar Khan** is an industrial and production engineer and a Research Assistant at the Computational Intelligence and Operations Laboratory. He researches machine learning and LLMs in supply chains, manufacturing, and healthcare, and has co-authored papers at ACM, ICML, IJCAI, and AAAI venues.

Corrections and suggestions are welcome: please open an [issue](https://github.com/Mahir-606/PuLP_Field_Guide_By_Mahir_Absar_Khan/issues).
