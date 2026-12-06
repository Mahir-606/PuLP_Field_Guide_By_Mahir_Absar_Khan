# Code examples

Every code listing from the book, as a runnable Python file. The line-by-line explanations printed beside the code in the book are included as comments, and each file starts with the full problem statement.

```bash
python -m pip install -r ../requirements.txt
python 01_easy/E01_the_furniture_workshop_your_first_complete_model.py
python run_all.py              # run everything and report pass/fail
python run_all.py 03_hard      # run one folder
```

Requires **Python 3.12+** and **PuLP 4** (`pip install "pulp[cbc]"`). All files were tested with PuLP 4.3.1 and the CBC and HiGHS solvers. Code is MIT-licensed.

| Folder | Contents |
|---|---|
| [`00_chapters`](00_chapters) | listings from Chapters 1–10 (concepts, syntax, toolbox, debugging, old-version code) |
| [`01_easy`](01_easy) | 10 easy problems (E01–E10) |
| [`02_medium`](02_medium) | 10 medium problems (M01–M10) |
| [`03_hard`](03_hard) | 10 hard problems (H01–H10) |
| [`04_research`](04_research) | 10 models reconstructed from published research (R01–R10) |
| [`05_syntax_reference`](05_syntax_reference) | every entry of Appendix B (the complete syntax reference), one file per group |

## Easy problems

| ID | Title | File |
|---|---|---|
| **E01** | The Furniture Workshop: Your First Complete Model | [`E01_the_furniture_workshop_your_first_complete_model.py`](01_easy/E01_the_furniture_workshop_your_first_complete_model.py) |
| **E02** | The Student Diet: Data in Dictionaries | [`E02_the_student_diet_data_in_dictionaries.py`](01_easy/E02_the_student_diet_data_in_dictionaries.py) |
| **E03** | Splitting an Investment: Percentage Rules | [`E03_splitting_an_investment_percentage_rules.py`](01_easy/E03_splitting_an_investment_percentage_rules.py) |
| **E04** | Buses for a School Trip: Integer Variables | [`E04_buses_for_a_school_trip_integer_variables.py`](01_easy/E04_buses_for_a_school_trip_integer_variables.py) |
| **E05** | Packing a Hiking Bag: Binary Choices | [`E05_packing_a_hiking_bag_binary_choices.py`](01_easy/E05_packing_a_hiking_bag_binary_choices.py) |
| **E06** | Shipping Cement Across Bangladesh: The Transportation Problem | [`E06_shipping_cement_across_bangladesh_the_transporta.py`](01_easy/E06_shipping_cement_across_bangladesh_the_transporta.py) |
| **E07** | Assigning Analysts to Tasks: The Assignment Problem | [`E07_assigning_analysts_to_tasks_the_assignment_probl.py`](01_easy/E07_assigning_analysts_to_tasks_the_assignment_probl.py) |
| **E08** | Mixing Poultry Feed: The Blending Problem | [`E08_mixing_poultry_feed_the_blending_problem.py`](01_easy/E08_mixing_poultry_feed_the_blending_problem.py) |
| **E09** | Staffing a 24-Hour Help Desk: Covering Shifts | [`E09_staffing_a_24_hour_help_desk_covering_shifts.py`](01_easy/E09_staffing_a_24_hour_help_desk_covering_shifts.py) |
| **E10** | What Is One More Hour Worth? Shadow Prices and Slack | [`E10_what_is_one_more_hour_worth_shadow_prices_and_sl.py`](01_easy/E10_what_is_one_more_hour_worth_shadow_prices_and_sl.py) |

## Medium problems

| ID | Title | File |
|---|---|---|
| **M01** | Six Months in a Garment Factory: Production and Inventory Over Time | [`M01_six_months_in_a_garment_factory_production_and_i.py`](02_medium/M01_six_months_in_a_garment_factory_production_and_i.py) |
| **M02** | Where to Open Warehouses: Capacitated Facility Location | [`M02_where_to_open_warehouses_capacitated_facility_lo.py`](02_medium/M02_where_to_open_warehouses_capacitated_facility_lo.py) |
| **M03** | Ambulance Stations: Set Covering and Maximal Covering | [`M03_ambulance_stations_set_covering_and_maximal_cove.py`](02_medium/M03_ambulance_stations_set_covering_and_maximal_cove.py) |
| **M04** | The Fastest Route: Shortest Path as a Network-Flow LP | [`M04_the_fastest_route_shortest_path_as_a_network_flo.py`](02_medium/M04_the_fastest_route_shortest_path_as_a_network_flo.py) |
| **M05** | Relief Supplies Through Hubs: Minimum-Cost Flow with Capacities | [`M05_relief_supplies_through_hubs_minimum_cost_flow_w.py`](02_medium/M05_relief_supplies_through_hubs_minimum_cost_flow_w.py) |
| **M06** | Scheduling Exams Without Clashes: Graph Colouring | [`M06_scheduling_exams_without_clashes_graph_colouring.py`](02_medium/M06_scheduling_exams_without_clashes_graph_colouring.py) |
| **M07** | Cost or Carbon? Multi-Objective Optimization | [`M07_cost_or_carbon_multi_objective_optimization.py`](02_medium/M07_cost_or_carbon_multi_objective_optimization.py) |
| **M08** | Loading Trucks: Bin Packing with a Heuristic Warm-Up | [`M08_loading_trucks_bin_packing_with_a_heuristic_warm.py`](02_medium/M08_loading_trucks_bin_packing_with_a_heuristic_warm.py) |
| **M09** | A Fair Nurse Roster: Min–Max Objectives and Preferences | [`M09_a_fair_nurse_roster_min_max_objectives_and_prefe.py`](02_medium/M09_a_fair_nurse_roster_min_max_objectives_and_prefe.py) |
| **M10** | Choosing Research Projects: Logical Rules as Linear Constraints | [`M10_choosing_research_projects_logical_rules_as_line.py`](02_medium/M10_choosing_research_projects_logical_rules_as_line.py) |

## Hard problems

| ID | Title | File |
|---|---|---|
| **H01** | The Travelling Salesperson: Subtour Elimination Two Ways (part 1) | [`H01_the_travelling_salesperson_subtour_elimination_t_part1.py`](03_hard/H01_the_travelling_salesperson_subtour_elimination_t_part1.py) |
| **H01** | The Travelling Salesperson: Subtour Elimination Two Ways (part 2) | [`H01_the_travelling_salesperson_subtour_elimination_t_part2.py`](03_hard/H01_the_travelling_salesperson_subtour_elimination_t_part2.py) |
| **H02** | Delivering with a Small Fleet: Capacitated Vehicle Routing | [`H02_delivering_with_a_small_fleet_capacitated_vehicl.py`](03_hard/H02_delivering_with_a_small_fleet_capacitated_vehicl.py) |
| **H03** | Job-Shop Scheduling: Disjunctive Constraints and Makespan | [`H03_job_shop_scheduling_disjunctive_constraints_and_.py`](03_hard/H03_job_shop_scheduling_disjunctive_constraints_and_.py) |
| **H04** | Lot Sizing with Setups: When to Switch Production Lines | [`H04_lot_sizing_with_setups_when_to_switch_production.py`](03_hard/H04_lot_sizing_with_setups_when_to_switch_production.py) |
| **H05** | Designing a Two-Echelon Supply Chain | [`H05_designing_a_two_echelon_supply_chain.py`](03_hard/H05_designing_a_two_echelon_supply_chain.py) |
| **H06** | Deciding Capacity Before Demand Is Known: Two-Stage Stochastic Programming | [`H06_deciding_capacity_before_demand_is_known_two_sta.py`](03_hard/H06_deciding_capacity_before_demand_is_known_two_sta.py) |
| **H07** | Volume Discounts: Piecewise-Linear Costs with Binary Variables | [`H07_volume_discounts_piecewise_linear_costs_with_bin.py`](03_hard/H07_volume_discounts_piecewise_linear_costs_with_bin.py) |
| **H08** | Keeping the Lights On: A Small Unit-Commitment Model | [`H08_keeping_the_lights_on_a_small_unit_commitment_mo.py`](03_hard/H08_keeping_the_lights_on_a_small_unit_commitment_mo.py) |
| **H09** | Cutting Paper Rolls: Column Generation | [`H09_cutting_paper_rolls_column_generation.py`](03_hard/H09_cutting_paper_rolls_column_generation.py) |
| **H10** | Engineering a Large Model: p-Median on 120 Locations | [`H10_engineering_a_large_model_p_median_on_120_locati.py`](03_hard/H10_engineering_a_large_model_p_median_on_120_locati.py) |

## Research models

| ID | Title | File |
|---|---|---|
| **R01** | Where Should Children's Hospitals Be? A p-Median Study of Travel Times | [`R01_where_should_children_s_hospitals_be_a_p_median_.py`](04_research/R01_where_should_children_s_hospitals_be_a_p_median_.py) |
| **R02** | Rostering an Emergency Unit: Reproducing a Published Nurse-Scheduling ILP | [`R02_rostering_an_emergency_unit_reproducing_a_publis.py`](04_research/R02_rostering_an_emergency_unit_reproducing_a_publis.py) |
| **R03** | Rationing Vaccines Fairly Over Time: A Dynamic Allocation LP | [`R03_rationing_vaccines_fairly_over_time_a_dynamic_al.py`](04_research/R03_rationing_vaccines_fairly_over_time_a_dynamic_al.py) |
| **R04** | Allocating COVID-19 Vaccines with AHP and Integer Programming | [`R04_allocating_covid_19_vaccines_with_ahp_and_intege.py`](04_research/R04_allocating_covid_19_vaccines_with_ahp_and_intege.py) |
| **R05** | Production, Inventory and Distribution with a Carbon Price | [`R05_production_inventory_and_distribution_with_a_car.py`](04_research/R05_production_inventory_and_distribution_with_a_car.py) |
| **R06** | Planning Biscuit Production in Nepal: Reproducing a Factory ILP | [`R06_planning_biscuit_production_in_nepal_reproducing.py`](04_research/R06_planning_biscuit_production_in_nepal_reproducing.py) |
| **R07** | Defence Investment Portfolios as a Set-Union Knapsack | [`R07_defence_investment_portfolios_as_a_set_union_kna.py`](04_research/R07_defence_investment_portfolios_as_a_set_union_kna.py) |
| **R08** | Energy-Aware LLM Serving: Assigning Queries to Models | [`R08_energy_aware_llm_serving_assigning_queries_to_mo.py`](04_research/R08_energy_aware_llm_serving_assigning_queries_to_mo.py) |
| **R09** | Checking LLM-Generated Optimization Models: Execution Accuracy with PuLP | [`R09_checking_llm_generated_optimization_models_execu.py`](04_research/R09_checking_llm_generated_optimization_models_execu.py) |
| **R10** | Crop Planning Under Uncertainty: Monte Carlo Scenarios and a Risk-Averse Objective | [`R10_crop_planning_under_uncertainty_monte_carlo_scen.py`](04_research/R10_crop_planning_under_uncertainty_monte_carlo_scen.py) |

## Chapter listings

| Chapter | Section | File |
|---|---|---|
| 1 | The geometry of a linear program | [`ch01_01_the_geometry_of_a_linear_program.py`](00_chapters/ch01_01_the_geometry_of_a_linear_program.py) |
| 2 | Checking that a solver is available | [`ch02_01_checking_that_a_solver_is_available.py`](00_chapters/ch02_01_checking_that_a_solver_is_available.py) |
| 3 | A first model, step by step | [`ch03_01_a_first_model_step_by_step.py`](00_chapters/ch03_01_a_first_model_step_by_step.py) |
| 3 | Looking inside the model | [`ch03_02_looking_inside_the_model.py`](00_chapters/ch03_02_looking_inside_the_model.py) |
| 3 | A template to copy *(reference only)* | [`ch03_03_a_template_to_copy.py`](00_chapters/ch03_03_a_template_to_copy.py) |
| 4 | Creating a problem | [`ch04_01_creating_a_problem.py`](00_chapters/ch04_01_creating_a_problem.py) |
| 4 | Adding things with += | [`ch04_02_adding_things_with.py`](00_chapters/ch04_02_adding_things_with.py) |
| 4 | Inspecting a problem | [`ch04_03_inspecting_a_problem.py`](00_chapters/ch04_03_inspecting_a_problem.py) |
| 4 | Copying a problem | [`ch04_04_copying_a_problem.py`](00_chapters/ch04_04_copying_a_problem.py) |
| 4 | Saving and loading models | [`ch04_05_saving_and_loading_models.py`](00_chapters/ch04_05_saving_and_loading_models.py) |
| 5 | Creating one variable | [`ch05_01_creating_one_variable.py`](00_chapters/ch05_01_creating_one_variable.py) |
| 5 | Families of variables: add_variable_dicts | [`ch05_02_families_of_variables_add_variable_dicts.py`](00_chapters/ch05_02_families_of_variables_add_variable_dicts.py) |
| 5 | add_variable_dict, add_variable_matrix and comprehensions | [`ch05_03_add_variable_dict_add_variable_matrix_and_compre.py`](00_chapters/ch05_03_add_variable_dict_add_variable_matrix_and_compre.py) |
| 5 | Attributes and methods of a variable | [`ch05_04_attributes_and_methods_of_a_variable.py`](00_chapters/ch05_04_attributes_and_methods_of_a_variable.py) |
| 5 | Column-wise modelling and removing variables | [`ch05_05_column_wise_modelling_and_removing_variables.py`](00_chapters/ch05_05_column_wise_modelling_and_removing_variables.py) |
| 5 | Building variables from pandas | [`ch05_06_building_variables_from_pandas.py`](00_chapters/ch05_06_building_variables_from_pandas.py) |
| 6 | Building expressions with ordinary arithmetic | [`ch06_01_building_expressions_with_ordinary_arithmetic.py`](00_chapters/ch06_01_building_expressions_with_ordinary_arithmetic.py) |
| 6 | lpSum and lpDot | [`ch06_02_lpsum_and_lpdot.py`](00_chapters/ch06_02_lpsum_and_lpdot.py) |
| 6 | Writing constraints | [`ch06_03_writing_constraints.py`](00_chapters/ch06_03_writing_constraints.py) |
| 6 | The LpConstraint object | [`ch06_04_the_lpconstraint_object.py`](00_chapters/ch06_04_the_lpconstraint_object.py) |
| 6 | Objectives | [`ch06_05_objectives.py`](00_chapters/ch06_05_objectives.py) |
| 7 | Solver options you will actually use | [`ch07_01_solver_options_you_will_actually_use.py`](00_chapters/ch07_01_solver_options_you_will_actually_use.py) |
| 7 | Status codes and checking for success | [`ch07_02_status_codes_and_checking_for_success.py`](00_chapters/ch07_02_status_codes_and_checking_for_success.py) |
| 7 | Reading results | [`ch07_03_reading_results.py`](00_chapters/ch07_03_reading_results.py) |
| 7 | Several objectives: sequentialSolve | [`ch07_04_several_objectives_sequentialsolve.py`](00_chapters/ch07_04_several_objectives_sequentialsolve.py) |
| 8 | The big-M idea *(reference only)* | [`ch08_01_the_big_m_idea.py`](00_chapters/ch08_01_the_big_m_idea.py) |
| 8 | Absolute values | [`ch08_02_absolute_values.py`](00_chapters/ch08_02_absolute_values.py) |
| 8 | Minimum and maximum | [`ch08_03_minimum_and_maximum.py`](00_chapters/ch08_03_minimum_and_maximum.py) |
| 8 | Logical conditions with binary variables | [`ch08_04_logical_conditions_with_binary_variables.py`](00_chapters/ch08_04_logical_conditions_with_binary_variables.py) |
| 8 | Fixed costs, minimum batches and semi-continuous variables | [`ch08_05_fixed_costs_minimum_batches_and_semi_continuous_.py`](00_chapters/ch08_05_fixed_costs_minimum_batches_and_semi_continuous_.py) |
| 8 | Products of variables | [`ch08_06_products_of_variables.py`](00_chapters/ch08_06_products_of_variables.py) |
| 8 | Soft constraints and goal programming | [`ch08_07_soft_constraints_and_goal_programming.py`](00_chapters/ch08_07_soft_constraints_and_goal_programming.py) |
| 9 | Diagnosing infeasibility | [`ch09_01_diagnosing_infeasibility.py`](00_chapters/ch09_01_diagnosing_infeasibility.py) |
| 10 | The same model in both styles *(reference only)* | [`ch10_01_the_same_model_in_both_styles.py`](00_chapters/ch10_01_the_same_model_in_both_styles.py) |
| 10 | The same model in both styles | [`ch10_02_the_same_model_in_both_styles.py`](00_chapters/ch10_02_the_same_model_in_both_styles.py) |
| 10 | Running old code unchanged *(reference only)* | [`ch10_03_running_old_code_unchanged.py`](00_chapters/ch10_03_running_old_code_unchanged.py) |

## Syntax reference

| Group | Title | Entries | File |
|---|---|---|---|
| **A** | Importing PuLP and its constants | 10 | [`A_importing_pulp_and_its_constants.py`](05_syntax_reference/A_importing_pulp_and_its_constants.py) |
| **B** | Creating and managing the problem | 24 | [`B_creating_and_managing_the_problem.py`](05_syntax_reference/B_creating_and_managing_the_problem.py) |
| **C** | Saving, loading and exporting models | 6 | [`C_saving_loading_and_exporting_models.py`](05_syntax_reference/C_saving_loading_and_exporting_models.py) |
| **D** | Creating variables | 10 | [`D_creating_variables.py`](05_syntax_reference/D_creating_variables.py) |
| **E** | Variable attributes and methods | 16 | [`E_variable_attributes_and_methods.py`](05_syntax_reference/E_variable_attributes_and_methods.py) |
| **F** | Building expressions | 15 | [`F_building_expressions.py`](05_syntax_reference/F_building_expressions.py) |
| **G** | Constraints | 11 | [`G_constraints.py`](05_syntax_reference/G_constraints.py) |
| **H** | Solving | 13 | [`H_solving.py`](05_syntax_reference/H_solving.py) |
| **I** | Solver options (keyword arguments) | 13 | [`I_solver_options_keyword_arguments.py`](05_syntax_reference/I_solver_options_keyword_arguments.py) |
| **J** | Results: the LpSolveStats object | 12 | [`J_results_the_lpsolvestats_object.py`](05_syntax_reference/J_results_the_lpsolvestats_object.py) |
| **K** | Status codes: LpSolveStatus | 8 | [`K_status_codes_lpsolvestatus.py`](05_syntax_reference/K_status_codes_lpsolvestatus.py) |
| **L** | Values and utility functions | 7 | [`L_values_and_utility_functions.py`](05_syntax_reference/L_values_and_utility_functions.py) |
| **M** | Exceptions | 3 | [`M_exceptions.py`](05_syntax_reference/M_exceptions.py) |
| **N** | Python patterns used with PuLP | 10 | [`N_python_patterns_used_with_pulp.py`](05_syntax_reference/N_python_patterns_used_with_pulp.py) |

Files marked *reference only* show old PuLP 2.x/3.x syntax or a template with `...` placeholders; `run_all.py` skips them.
