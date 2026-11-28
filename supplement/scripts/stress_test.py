"""
Stress test for the entropy-margin conjecture.

Numerator (Syracuse convention, correct form):
    beta_omega = sum_{i=0}^{k-1} 3^{k-1-i} 2^{sigma_i},  sigma_0 < ... < sigma_{k-1}
Denominator: Delta = 2^L - 3^k, with k = floor(L * log 2 / log 3) (so 2^L > 3^k).

For every divisor d > 1 of Delta we count EXACTLY how many omega in the weight
stratum satisfy d | beta_omega (meet-in-the-middle), and compare with the
random-model expectation N/d, N = binom(L, k).
max_gcd(L) = largest d with count > 0.
"""
import numpy as np, math, sys, json
from sympy import factorint, divisors

def half_sums(positions, D):
    """Return dict r -> array of sums over subsets of `positions` with r ones,
    each one at position s contributing 3^{#ones to its right within this block} * 2^s (mod D)."""
    vals = {0: np.array([0], dtype=np.int64)}
    for s in sorted(positions, reverse=True):          # build from the right
        new = {}
        for r, a in vals.items():
            new.setdefault(r, []).append(a)                       # bit = 0
            v = (pow(3, r, D) * pow(2, s, D)) % D                 # bit = 1
            new.setdefault(r + 1, []).append((a + v) % D)
        vals = {r: np.concatenate(x) for r, x in new.items()}
    return vals

def mulmod(arr, c, m):
    """(arr * c) mod m, vectorised, valid for m < 2^47."""
    res = np.zeros_like(arr); x = arr % m; c %= m
    while c:
        limb = c & 0x7FFF
        if limb: res = (res + (x * limb) % m) % m
        x = (x << 15) % m; c >>= 15
    return res

def count_divisible(L, k, d, left, right):
    """# of omega with |omega| = k and d | beta_omega."""
    total = 0
    for i, Lv in left.items():            # i ones in left block
        r = k - i
        if r not in right: continue
        A = (-mulmod(Lv % d, pow(3, r, d), d)) % d     # need 3^r*Lsum + R = 0 mod d
        B = right[r] % d
        Bu, Bc = np.unique(B, return_counts=True)
        idx = np.searchsorted(Bu, A); idx[idx == len(Bu)] = 0
        hit = Bu[idx] == A
        total += int(Bc[idx[hit]].sum())
    return total

def analyse(L):
    k = int(L * math.log(2) / math.log(3))
    if 2**L <= 3**k: k -= 1
    D = 2**L - 3**k
    assert D < 2**47
    N = math.comb(L, k); h = L // 2
    left = half_sums(range(0, h), D); right = half_sums(range(h, L), D)
    rows = []
    for d in sorted(divisors(D))[1:]:
        c = count_divisible(L, k, d, left, right)
        rows.append({"d": d, "count": c, "expected": N / d})
    hits = [r["d"] for r in rows if r["count"] > 0]
    g = max(hits) if hits else 1
    return {"L": L, "k": k, "Delta": D, "N": N, "factor": {str(p): e for p, e in factorint(D).items()},
            "max_gcd": g, "ratio_logDelta": math.log(g) / math.log(D) if g > 1 else 0.0,
            "logN_over_logDelta": math.log(N) / math.log(D), "divisors": rows}

if __name__ == "__main__":
    Ls = range(int(sys.argv[1]), int(sys.argv[2]) + 1)
    out = []
    for L in Ls:
        res = analyse(L); out.append(res)
        print(f"L={L:2} k={res['k']:2} Delta={res['Delta']:>15} N={res['N']:>14} "
              f"maxgcd={res['max_gcd']:>15} log(g)/log(D)={res['ratio_logDelta']:.3f} "
              f"logN/logD={res['logN_over_logDelta']:.3f} full={res['divisors'][-1]['count']}", flush=True)
    json.dump(out, open(f"stress_{Ls.start}_{Ls.stop-1}.json", "w"), indent=1)
