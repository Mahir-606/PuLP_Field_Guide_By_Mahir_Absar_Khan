"""
Chapter 8, section 8.1: The big-M idea
Chapter title: The Modelling Toolbox: Linearization Tricks
From the book: PuLP: Linear & Integer Optimization in Python - A Field Guide & Reference
Author: Mahir Absar Khan

NOTE: this is a template / fragment for reference.
Fill in the '...' parts before running it.
"""
# Generic switch: active only when the binary y is 1.
prob += a_x <= b + M * (1 - y)
# Special case "x can be positive only if y = 1", with U = an upper bound on
# x.
prob += x <= U * y
