"""
EXPERIMENT 1 -- Fluctuations of beta mod p for large L
=======================================================
For each L in [LMIN, LMAX] (k = floor(L log_3 2)) and each prime p | Delta = 2^L - 3^k
with 5 <= p <= PMAX, compute the FULL distribution of
    beta_omega mod p,   beta_omega = sum_{i} 3^{k-1-i} 2^{sigma_i},
over all omega with exactly k ones (dynamic programming over residues, no enumeration).

Question: does count(p | beta)/(N/p) stay close to 1 as L grows, or do the
deviations grow?  (N = binom(L, k))

Usage (Windows PowerShell):
    python exp1_fluctuations.py              # default: L = 45..300, PMAX = 5,000,000
    python exp1_fluctuations.py 45 120 1000000
Results are appended to exp1_results.json after every single (L, p); a restart
skips everything already computed.
"""
import json, math, os, sys, time
import numpy as np
from sympy import factorint

OUT = "exp1_results.json"

def residue_distribution(L, k, p):
    """cnt[r] = #{omega in stratum : beta_omega = r mod p}, as float64 (relative precision ~1e-16).
    Positions are processed from right to left; a one placed at position s while i ones
    already lie to its right contributes 3^i * 2^s."""
    cnt = [np.zeros(p) for _ in range(k + 1)]
    cnt[0][0] = 1.0
    p2 = [pow(2, s, p) for s in range(L)]
    p3 = [pow(3, i, p) for i in range(k + 1)]
    for s in range(L - 1, -1, -1):
        placed_right = L - 1 - s                     # positions already processed
        i_hi = min(k - 1, placed_right)
        i_lo = max(0, k - 1 - s)                     # need enough positions left
        for i in range(i_hi, i_lo - 1, -1):          # descending: in-place safe
            v = (p3[i] * p2[s]) % p
            if cnt[i].any():
                cnt[i + 1] += np.roll(cnt[i], v)
        # sequences that keep fewer than (k - #positions left) ones are dead; drop them
        for i in range(0, max(0, k - s)):
            cnt[i][:] = 0.0
    return cnt[k]

def self_test():
    # known exact values from the v18 stress test (brute force confirmed)
    for L, k, p, expect in [(20, 12, 1753, 250), (26, 16, 14753, 1599), (28, 17, 332447, 28)]:
        c = residue_distribution(L, k, p)
        assert abs(c[0] - expect) < 0.5, (L, p, c[0], expect)
        assert abs(c.sum() - math.comb(L, k)) / math.comb(L, k) < 1e-9
    print("self-test passed (3 known exact values reproduced)")

def main():
    LMIN = int(sys.argv[1]) if len(sys.argv) > 1 else 45
    LMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    PMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 5_000_000
    self_test()
    done = json.load(open(OUT)) if os.path.exists(OUT) else []
    seen = {(r["L"], r["p"]) for r in done}
    for L in range(LMIN, LMAX + 1):
        k = int(L * math.log(2) / math.log(3))
        D = 2**L - 3**k
        primes = sorted(q for q in factorint(D, limit=PMAX) if 5 <= q <= PMAX)
        for p in primes:
            if (L, p) in seen: continue
            t = time.time()
            c = residue_distribution(L, k, p)
            N = float(math.comb(L, k)); mean = N / p
            rank0 = int((c > c[0]).sum()) + 1        # 1 = class 0 is the most frequent
            rec = {"L": L, "k": k, "p": p, "N": N, "count0": float(c[0]), "expected": mean,
                   "ratio0": float(c[0] / mean), "rel_std": float(c.std() / mean),
                   "rel_max": float(c.max() / mean), "rel_min": float(c.min() / mean),
                   "z0": float((c[0] - mean) / c.std()) if c.std() > 0 else 0.0,
                   "rank0": rank0, "seconds": round(time.time() - t, 1)}
            done.append(rec)
            json.dump(done, open(OUT, "w"), indent=1)
            print(f"L={L:3} p={p:>8}  count0/expected={rec['ratio0']:8.4f}  "
                  f"z0={rec['z0']:+7.2f}  rank of class 0: {rank0:>8}/{p}  ({rec['seconds']}s)", flush=True)
    print("finished; results in", OUT)

if __name__ == "__main__":
    main()
