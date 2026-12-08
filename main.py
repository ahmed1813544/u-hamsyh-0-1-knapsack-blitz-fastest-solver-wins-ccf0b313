"""0/1 knapsack blitz solver.

Reads one batch of cases from /input/<id>.in and writes one answer line
per case to /output/<id>.out.  Each case is solved exactly by the cheapest
method that case's bounds allow:

  * every usable item fits            -> sum of values
  * n * W small                        -> DP over capacities
  * n * total value small              -> DP over values (min weight)
  * n <= 30                            -> meet in the middle
  * otherwise (never happens per the brief) -> Pareto frontier DP

Stdlib only.  No stdin/stdout use: stdin is closed and stdout is not read.
"""

import os
from bisect import bisect_right
from itertools import accumulate

INF = 10 ** 30
CELL_LIMIT = 2_000_000


def solve_capacity(items, cap):
    """DP over capacities.  dp[c] = best value with weight exactly <= c.

    items are (weight, value) with 0 < weight <= cap and value > 0.
    The per-item update is one list comprehension, so the inner loop
    runs at C speed; total work is about n * cap element updates.
    """
    dp = [0] * (cap + 1)
    for w, v in items:
        # new dp[c] = max(dp[c], dp[c - w] + v) for c >= w.
        # zip(dp[w:], dp) pairs dp[c] with dp[c - w]; the slice on the
        # left is a copy, so the right-hand side reads the old values.
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp)]
    return dp[cap]


def solve_value(items, cap, total_value):
    """DP over values.  dp[v] = least weight reaching exactly value v.

    items are (weight, value) with 0 < weight <= cap and value > 0.
    The answer is the largest v whose least weight fits in cap; it is
    found with a suffix-minimum (C-speed accumulate) plus bisect, so
    no Python-level scan over the value range is needed.
    """
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        # new dp[x] = min(dp[x], dp[x - v] + w) for x >= v.
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp)]
    # suff[v] = min weight reaching some value >= v; non-decreasing in v.
    suff = list(accumulate(dp[::-1], min))[::-1]
    return bisect_right(suff, cap) - 1


def solve_mitm(items, cap):
    """Meet in the middle for n <= 30."""
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        subs = [(0, 0)]
        for w, v in part:
            subs += [(pw + w, pv + v) for pw, pv in subs if pw + w <= cap]
        return subs

    first = subsets(left)
    second = subsets(right)
    second.sort(key=lambda p: p[0])
    # Keep only the Pareto-optimal second-half subsets: increasing
    # weight with strictly increasing value, plus prefix-max values.
    bw = []
    bv = []
    best = -1
    for w, v in second:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for wa, va in first:
        i = bisect_right(bw, cap - wa) - 1
        if i >= 0:
            tot = va + bv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_pareto(items, cap):
    """Pareto-frontier DP.  Safety net only: the brief guarantees one
    of the four bounds for every case, so this should never run."""
    frontier = [(0, 0)]
    for w, v in items:
        new = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= cap]
        merged = sorted(frontier + new)
        pruned = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                best = fv
                pruned.append((fw, fv))
        frontier = pruned
    return frontier[-1][1]


def solve_case(raw_items, cap):
    """Exact optimum for one case.  raw_items are (weight, value)."""
    if cap == 0:
        return 0
    usable = [(w, v) for w, v in raw_items if w <= cap and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= cap:
        return total_v
    # Dominance reduction: items of the same weight are interchangeable
    # except for value, and at most cap // w of them can ever be taken,
    # so only the cap // w most valuable of each weight can appear in
    # an optimum.  Dropping the rest is exact, and it can shrink n
    # enormously when the capacity is small and N is large (e.g. twenty
    # thousand items at W = 60 collapse to a few hundred).
    by_w = {}
    for w, v in usable:
        group = by_w.get(w)
        if group is None:
            by_w[w] = [v]
        else:
            group.append(v)
    if len(by_w) < len(usable):
        reduced = []
        for w, vs in by_w.items():
            m = cap // w
            if len(vs) > m:
                vs.sort(reverse=True)
                vs = vs[:m]
            reduced.extend((w, v) for v in vs)
        usable = reduced
        total_v = 0
        for _, v in usable:
            total_v += v
    n = len(usable)
    cap_cost = n * cap
    val_cost = n * total_v
    method = None
    cost = None
    if cap_cost <= CELL_LIMIT:
        method, cost = "cap", cap_cost
    if val_cost <= CELL_LIMIT and (cost is None or val_cost < cost):
        method, cost = "val", val_cost
    if n <= 30:
        # Rough element cost of meet in the middle: two halves of
        # 2**(n/2) subsets, each built and then sorted / searched.
        mitm_cost = (1 << (n // 2 + 1)) * n
        if cost is None or mitm_cost < cost:
            method, cost = "mitm", mitm_cost
    if method == "cap":
        return solve_capacity(usable, cap)
    if method == "val":
        return solve_value(usable, cap, total_v)
    if method == "mitm":
        return solve_mitm(usable, cap)
    return solve_pareto(usable, cap)


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        cap = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        out.append(str(solve_case(items, cap)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
