#!/usr/bin/env python3
"""Exact 0/1 knapsack batch solver. stdin: T, then per case N W and N lines weight value.
stdout: max total value per case, one per line."""
import sys
sys.setrecursionlimit(1000000)


def solve_dp_capacity(items, W):
    dp = [0] * (W + 1)
    for wt, val in items:
        if wt > W:
            continue
        prev = dp[:W + 1 - wt]
        cur = dp[wt:]
        dp[wt:] = [a if a >= b + val else b + val for a, b in zip(cur, prev)]
    return dp[W]


def solve_dp_value(items, W):
    total_v = sum(v for _, v in items)
    INF = 10 ** 18
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wt, val in items:
        prev = dp[:total_v + 1 - val]
        cur = dp[val:]
        dp[val:] = [a if a <= b + wt else b + wt for a, b in zip(cur, prev)]
    best = 0
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            best = v
            break
    return best


def solve_mitm(items, W):
    n = len(items)
    half = n // 2
    left, right = items[:half], items[half:]

    def subsets(part):
        out = [(0, 0)]
        for wt, val in part:
            out += [(w + wt, v + val) for w, v in out if w + wt <= W]
        return out

    r = subsets(right)
    r.sort()
    # prune dominated: keep max value so far strictly increasing
    pruned = []
    best_v = -1
    for w, v in r:
        if v > best_v:
            pruned.append((w, v))
            best_v = v
    import bisect
    rw = [w for w, _ in pruned]
    best = 0
    for w, v in subsets(left):
        i = bisect.bisect_right(rw, W - w) - 1
        cand = v + (pruned[i][1] if i >= 0 else 0)
        if cand > best:
            best = cand
    return best


def solve_bnb(items, W):
    # sort by value density descending
    items = sorted(items, key=lambda x: x[1] / x[0], reverse=True)
    n = len(items)
    # suffix fractional bound precompute via prefix sums
    best = [0]
    # greedy lower bound
    w_acc = v_acc = 0
    for wt, val in items:
        if w_acc + wt <= W:
            w_acc += wt
            v_acc += val
    best[0] = v_acc

    def bound(i, cap, val):
        b = val
        while i < n and items[i][0] <= cap:
            cap -= items[i][0]
            b += items[i][1]
            i += 1
        if i < n:
            b += items[i][1] * cap / items[i][0]
        return b

    def dfs(i, cap, val):
        if val > best[0]:
            best[0] = val
        if i >= n:
            return
        if bound(i, cap, val) <= best[0]:
            return
        wt, v = items[i]
        if wt <= cap:
            dfs(i + 1, cap - wt, val + v)
        dfs(i + 1, cap, val)

    dfs(0, W, 0)
    return best[0]


def solve_case(items, W):
    base = 0
    filtered = []
    for wt, val in items:
        if val <= 0:
            continue
        if wt == 0:
            base += val
        elif wt <= W:
            filtered.append((wt, val))
    if not filtered or W == 0:
        return base
    if sum(w for w, _ in filtered) <= W:
        return base + sum(v for _, v in filtered)
    n = len(filtered)
    total_v = sum(v for _, v in filtered)
    # choose cheapest exact method
    cost_cap = n * (W + 1)
    cost_val = n * (total_v + 1)
    if cost_cap <= 60_000_000 and cost_cap <= cost_val:
        return base + solve_dp_capacity(filtered, W)
    if cost_val <= 60_000_000:
        return base + solve_dp_value(filtered, W)
    if n <= 42:
        return base + solve_mitm(filtered, W)
    return base + solve_bnb(filtered, W)


def main():
    import os
    in_path = None
    out_path = None
    try:
        names = [n for n in os.listdir('/input') if n.endswith('.in')]
    except OSError:
        names = []
    if names:
        in_path = '/input/' + names[0]
        out_path = '/output/' + names[0][:-3] + '.out'
        with open(in_path, 'rb') as f:
            raw = f.read()
    else:
        raw = sys.stdin.buffer.read()
    data = list(map(int, raw.split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            n = next(it); W = next(it)
        except StopIteration:
            break
        items = []
        for _ in range(n):
            try:
                wt = next(it); val = next(it)
            except StopIteration:
                break
            items.append((wt, val))
        out.append(str(solve_case(items, W)))
    text = "\n".join(out) + "\n"
    if out_path:
        os.makedirs('/output', exist_ok=True)
        with open(out_path, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
