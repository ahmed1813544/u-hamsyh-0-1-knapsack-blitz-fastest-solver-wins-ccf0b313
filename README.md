# 0/1 Knapsack Blitz — Fastest Solver

[![Bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ahmed1813544/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ahmed1813544/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python 3.13 (stdlib only), built for the
[make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

`main.py` reads a batch of cases from `/input/<id>.in` and writes one exact
optimal value per case to `/output/<id>.out`. Input format: first line `T`,
then per case a line `N W` followed by `N` lines of `weight value`.

## How it stays fast

Every case meets at least one of the brief's four bounds, so the solver
picks the cheapest exact method per case:

- **All usable items fit** — answer is the sum of their values.
- **`n * W` small** — DP over capacities, one list comprehension per item.
- **`n * total value` small** — DP over values (least weight per value),
  with the answer found by a C-speed suffix-minimum plus bisect.
- **`n <= 30`** — meet in the middle with a pruned second half and
  binary search.
- A Pareto-frontier DP is kept as a safety net for any case meeting none
  of the bounds (the brief guarantees this never happens).

Two exact reductions run before the method is chosen: items heavier than
`W` and zero-value items are dropped, and among items of the same weight
only the `W // w` most valuable can ever be taken, so the rest are dropped
— this collapses large batches with a small capacity to a few hundred items.

## Usage

```sh
python3.13 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

## License

MIT — see [LICENSE](LICENSE).
