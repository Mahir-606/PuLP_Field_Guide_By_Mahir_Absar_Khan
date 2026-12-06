"""
Chapter 10, section 10.4: Running old code unchanged
Chapter title: Reading Older PuLP Code (2.x and 3.x)
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

NOTE: helper functions that work with both PuLP 4 and PuLP 2.x/3.x.
Copy them into your own code; this file defines functions only.
"""
import pulp

# True on PuLP 4.
V4 = hasattr(pulp.LpProblem, "add_variable")

# Create a family of variables in either version.
def var_dicts(prob, name, idx, **kw):
    if V4:
        return prob.add_variable_dicts(name, idx, **kw)
    return pulp.LpVariable.dicts(name, idx, **kw)

# Solve with CBC and return (status_name, has_solution).
def solve(prob, **kw):
    if V4:
        st = prob.solve(pulp.COIN_CMD(**kw))
        return st.status_str, st.has_solution
    code = prob.solve(pulp.PULP_CBC_CMD(**kw))
    return pulp.LpStatus[code], code == 1
