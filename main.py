"""0/1 Knapsack Blitz: fastest exact solver.

Reads a batch of cases from /input/<id>.in, writes one answer line per case
to /output/<id>.out. Python 3.13, standard library only.

Per case the cheapest exact method is picked:
  * all usable items fit            -> their total value (a plain sum)
  * n * W small                     -> DP over capacities
  * n * total value small           -> DP over values
  * n <= 30                         -> meet in the middle
  * otherwise (never per the rules) -> Pareto-frontier DP fallback
Usable = weight <= W; zero-value items never change an answer and are dropped.

Speed tricks: whole-file byte read + single `split`, per-case dispatch with
cheap bound checks, DP updates as a tight backward loop for small tables
and a walrus list comprehension for large ones (both capped at the
cumulative weight/value so far), meet-in-the-middle with subset pruning
at capacity `W` and a sorted Pareto frontier. No imports beyond
`os`, `sys` and `bisect`.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def _dp_cap(items, W):
    """DP over capacities. dp[c] = best value with capacity at most c.

    Two inner loops, picked by W: a plain backward loop wins while W is
    small (no per-item allocation), a list comprehension wins once W is
    large. Both are capped at the cumulative weight so far; capacities
    above that cap all hold the same best value (old best + this item),
    filled with one C-level slice assignment. The tail value is read
    BEFORE the update -- reading it after would count the item twice.
    """
    dp = [0] * (W + 1)
    if W <= 800:
        hi = 0
        for w, v in items:
            hn = hi + w
            if hn > W:
                hn = W
            tail = dp[hi] + v
            for c in range(hn, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
            if hn < W:
                dp[hn + 1:] = [tail] * (W - hn)
            hi = hn
        return dp[W]
    hi = 0
    for w, v in items:
        hn = hi + w
        if hn > W:
            hn = W
        tail = dp[hi] + v
        # Both slices are snapshots of the old dp, so the in-place
        # assignment is safe; the comprehension runs at C speed.
        dp[w:hn + 1] = [x if x >= (t := y + v) else t
                        for x, y in zip(dp[w:hn + 1], dp[:hn + 1 - w])]
        if hn < W:
            dp[hn + 1:] = [tail] * (W - hn)
        hi = hn
    return dp[W]


def _dp_val(items, W, sumV):
    """DP over values. dp[v] = min weight achieving value v.

    Same hybrid as _dp_cap (loop for small sumV, comprehension above);
    no tail fill here: values above the cumulative sum are unachievable
    and stay INF.
    """
    dp = [INF] * (sumV + 1)
    dp[0] = 0
    if sumV <= 800:
        hi = 0
        for w, v in items:
            hn = hi + v
            for c in range(hn, v - 1, -1):
                nv = dp[c - v] + w
                if nv < dp[c]:
                    dp[c] = nv
            hi = hn
    else:
        hi = 0
        for w, v in items:
            hn = hi + v
            dp[v:hn + 1] = [x if x <= (t := y + w) else t
                            for x, y in zip(dp[v:hn + 1], dp[:hn + 1 - v])]
            hi = hn
    for ans in range(sumV, -1, -1):
        if dp[ans] <= W:
            return ans
    return 0


def _mitm(items, W):
    """Meet in the middle: enumerate both halves, Pareto-prune the second,
    bisect each first-half subset against it."""
    h = len(items) // 2
    first, second = items[:h], items[h:]

    subs = [(0, 0)]
    for w, v in second:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    subs.sort()
    bw = []
    bv = []
    best = -1
    for w, v in subs:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)

    subs_a = [(0, 0)]
    for w, v in first:
        subs_a += [(sw + w, sv + v) for sw, sv in subs_a if sw + w <= W]

    ans = 0
    for w, v in subs_a:
        j = bisect_right(bw, W - w) - 1
        if j >= 0:
            t = v + bv[j]
            if t > ans:
                ans = t
    return ans


def _frontier(items, W):
    """Pareto-frontier DP. Always exact; last resort if no bound applies."""
    front = [(0, 0)]
    for w, v in items:
        add = [(pw + w, pv + v) for pw, pv in front if pw + w <= W]
        if not add:
            continue
        merged = sorted(front + add)
        nf = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                best = pv
                nf.append((pw, pv))
        front = nf
    return front[-1][1] if front else 0


def _solve(items, W, sum_w, sum_v):
    n = len(items)
    if n == 0:
        return 0
    if sum_w <= W:
        return sum_v
    cw = n * W
    cv = n * sum_v
    best = None
    best_cost = None
    if cw <= 2000000:
        best = 0
        best_cost = cw
    if cv <= 2000000 and (best_cost is None or cv < best_cost):
        best = 1
        best_cost = cv
    if n <= 30:
        # ~2^(n/2) subset enumerations per half, each a few Python ops.
        m = (1 << (n // 2 + 1)) * 6
        if best_cost is None or m < best_cost:
            best = 2
            best_cost = m
    if best == 0:
        return _dp_cap(items, W)
    if best == 1:
        return _dp_val(items, W, sum_v)
    if best == 2:
        return _mitm(items, W)
    return _frontier(items, W)


def main():
    argv = sys.argv
    if len(argv) >= 3:
        inpath, outpath = argv[1], argv[2]
    else:
        names = sorted(n for n in os.listdir('/input') if n.endswith('.in'))
        name = names[0]
        inpath = '/input/' + name
        outpath = '/output/' + name[:-3] + '.out'
        os.makedirs('/output', exist_ok=True)

    nums = list(map(int, open(inpath, 'rb').read().split()))
    i = 0
    t = nums[0]
    i = 1
    out = []
    append_out = out.append
    for _ in range(t):
        n_in = nums[i]
        W = nums[i + 1]
        i += 2
        items = []
        ap = items.append
        sum_w = 0
        sum_v = 0
        for _ in range(n_in):
            w = nums[i]
            v = nums[i + 1]
            i += 2
            if w <= W and v:
                ap((w, v))
                sum_w += w
                sum_v += v
        append_out(str(_solve(items, W, sum_w, sum_v)))

    with open(outpath, 'wb') as f:
        f.write(('\n'.join(out) + '\n').encode())


if __name__ == '__main__':
    main()
