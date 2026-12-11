# 0/1 Knapsack Blitz — exact solver

Python 3.13, standard library only, no network.
Reads T then per case `N W` and N lines of `weight value` from stdin;
writes the exact maximum total value per case to stdout.

Method chosen per case by size: DP by capacity, DP by value,
meet-in-the-middle, or branch-and-bound — all exact.
