"""
EXPERIMENT 4 -- Exact divisor counts for k = floor(L log_3 2) - 1 and - 2
=========================================================================
Same exact method as Experiment 2, but for the neighbouring k values. Purpose: many more
cases with ~1 expected hit (the regime where the conjecture could fail), and exact
coupling data for large composite divisors.

(Original description of Experiment 2 follows.)
================================================================
For every divisor d > 1 of Delta = 2^L - 3^k (k = floor(L log_3 2)) count EXACTLY
    #{omega with k ones : d | beta_omega},  beta_omega = sum_i 3^{k-1-i} 2^{sigma_i}
by a meet-in-the-middle join (no enumeration of all omega).
max gcd = largest d with a positive count.  L = 53 is the most interesting case
(Note: L = 53 is NOT special for k = floor(L*gamma) = 33; the convergent of log_2 3 is 84/53,
i.e. L = 84, k = 53. An earlier comment here claimed otherwise.)

Memory: peak about 1 GB at L = 50, roughly 17 GB at L = 57/58 (measured scaling).
Usage (Windows PowerShell):
    python exp2_maxgcd.py            # default: L = 53 first, then 45..58
    python exp2_maxgcd.py 53 53      # only L = 53
Results are written to exp2_results.json after every divisor; restarts resume.
"""
import gc, json, math, os, sys, time
import numpy as np
from sympy import factorint, divisors

OUT = "exp4_results.json"

def half_sums(positions, D):
    """r -> array of sums (mod D) over subsets of `positions` with r ones; a one at
    position s contributes 3^{#ones to its right within the block} * 2^s."""
    vals = {0: np.array([0], dtype=np.int64)}
    for s in sorted(positions, reverse=True):
        new = {}
        for r, a in vals.items():
            new.setdefault(r, []).append(a)
            v = (pow(3, r, D) * pow(2, s, D)) % D
            b = a + v; b[b >= D] -= D
            new.setdefault(r + 1, []).append(b)
        vals = {r: np.concatenate(x) for r, x in new.items()}
        del new; gc.collect()
    return vals

def mulmod(arr, c, m):
    """(arr * c) mod m, vectorised, for m < 2^62 (limb width adapts to m)."""
    w = 62 - m.bit_length()
    assert w >= 1, "modulus too large"
    mask = (1 << w) - 1
    res = np.zeros_like(arr); x = arr % m; c %= m
    while c:
        limb = c & mask
        if limb: res = (res + (x * limb) % m) % m
        x = (x << w) % m; c >>= w
    return res

def count_divisible(k, d, left, right):
    total = 0
    for i, Lv in left.items():
        r = k - i
        if r not in right: continue
        A = (-mulmod(Lv % d, pow(3, r, d), d)) % d
        Bu, Bc = np.unique(right[r] % d, return_counts=True)
        idx = np.searchsorted(Bu, A); idx[idx == len(Bu)] = 0
        hit = Bu[idx] == A
        total += int(Bc[idx[hit]].sum())
    return total

def self_test():
    # L = 30 and 40 from the v18 stress test: max gcd 137264267 and 19401770641
    for L, expect in [(30, 137264267), (40, 19401770641)]:
        k = int(L * math.log(2) / math.log(3)); D = 2**L - 3**k; h = L // 2
        left, right = half_sums(range(0, h), D), half_sums(range(h, L), D)
        assert count_divisible(k, expect, left, right) > 0
        bigger = [d for d in divisors(D) if d > expect]
        assert all(count_divisible(k, d, left, right) == 0 for d in bigger)
    print("self-test passed (L = 30, 40 reproduced)")

def main():
    if len(sys.argv) > 2:
        Ls = list(range(int(sys.argv[1]), int(sys.argv[2]) + 1))
    else:                                   # default: L = 30..58, small L first
        Ls = list(range(30, 59))
    self_test()
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    jobs = [(L, int(L * math.log(2) / math.log(3)) - off) for L in Ls for off in (1, 2)]
    for L, k in jobs:
        D = 2**L - 3**k; N = math.comb(L, k)
        key = f"{L},{k}"; rec = res.get(key, {"L": L, "k": k, "Delta": D, "N": N,
                                          "factor": {str(p): e for p, e in factorint(D).items()},
                                          "divisors": {}})
        divs = sorted(divisors(D))[1:]
        if all(str(d) in rec["divisors"] for d in divs):
            print(f"L={L} k={k}: already done"); continue
        t = time.time(); h = L // 2
        left = half_sums(range(0, h), D); right = half_sums(range(h, L), D)
        print(f"L={L} k={k} Delta={D} N={N}: halves built in {time.time()-t:.0f}s, {len(divs)} divisors", flush=True)
        for d in divs:
            if str(d) in rec["divisors"]: continue
            c = count_divisible(k, d, left, right)
            rec["divisors"][str(d)] = {"count": c, "expected": N / d}
            res[key] = rec; json.dump(res, open(OUT, "w"), indent=1)
            print(f"   d={d:>20}  count={c:>14}  expected={N/d:16.2f}", flush=True)
        hits = [int(d) for d, v in rec["divisors"].items() if v["count"] > 0]
        g = max(hits) if hits else 1
        rec["max_gcd"] = g; res[key] = rec; json.dump(res, open(OUT, "w"), indent=1)
        print(f"L={L} k={k}: max gcd = {g}, log(maxgcd)/log(Delta) = {math.log(g)/math.log(D) if g>1 else 0:.3f}, "
              f"log N/log Delta = {math.log(N)/math.log(D):.3f}  ({time.time()-t:.0f}s)", flush=True)
        del left, right; gc.collect()
    print("finished; results in", OUT)

if __name__ == "__main__":
    main()
