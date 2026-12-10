[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
# 0/1 Knapsack Blitz — Fastest Exact Solver

[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/bal-mond/knapsack-blitz-20261208/rank.svg)](https://make.fun/competition/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/bal-mond/knapsack-blitz-20261208/reward.svg)](https://make.fun/competition/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in Python 3.13 (stdlib only) for the
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/competition/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty. Reads `/input/<id>.in`, writes answers to `/output/<id>.out`.

## Method

Every case meets at least one of four bounds, so the solver picks the
cheapest exact method per case:

| Case | Method |
| --- | --- |
| All usable items fit | Plain sum of values |
| `n * W <= 2,000,000` | DP over capacities |
| `n * total value <= 2,000,000` | DP over values |
| `n <= 30` | Meet in the middle (Pareto-pruned + bisect) |
| Otherwise (never per the rules) | Pareto-frontier DP fallback |

Speed tricks: whole-file byte read + single `split`, per-case dispatch with
cheap bound checks, DP updates as a tight backward loop for small tables and
a walrus list comprehension for large ones (both capped at the cumulative
weight/value so far), meet-in-the-middle with subset pruning at capacity `W`
and a sorted Pareto frontier. No imports beyond `os`, `sys` and `bisect`.
