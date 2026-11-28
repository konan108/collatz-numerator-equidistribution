"""
EXPERIMENT 3 -- Coupling map for pairs of prime divisors
=========================================================
For each L (k = floor(L log_3 2)) and each pair of primes p < q dividing Delta = 2^L - 3^k
with p*q <= DMAX, compute the full distribution of beta_omega mod p*q by dynamic programming.
From it we get, exactly,
    P_p  = Pr[p | beta],  P_q = Pr[q | beta],  P_pq = Pr[pq | beta]
and the coupling factor  C = P_pq / (P_p * P_q)   (C = 1: independent; C > 1: coupled).
Also recorded: the most extreme residue pairs, to help find the mechanism.

Usage (Windows PowerShell):
    python exp3_coupling.py                 # default: L = 30..90, DMAX = 20,000,000
    python exp3_coupling.py 30 90 10000000   # less memory (~4.5 GB), e.g. when running in parallel
Results: exp3_results.json (saved after every pair; restarts resume).
Memory: about 8 * k * DMAX bytes (up to ~9 GB at the default, reached near L = 90).
Goal: coupling as a function of the size of p*q relative to N = binom(L, k).
"""
import json, math, os, sys, time
import numpy as np
from sympy import factorint

OUT = "exp3_results.json"

def residue_distribution(L, k, m):
    """cnt[r] = #{omega with k ones : beta_omega = r mod m} (float64)."""
    cnt = [np.zeros(m) for _ in range(k + 1)]
    cnt[0][0] = 1.0
    p2 = [pow(2, s, m) for s in range(L)]
    p3 = [pow(3, i, m) for i in range(k + 1)]
    for s in range(L - 1, -1, -1):
        i_hi = min(k - 1, L - 1 - s); i_lo = max(0, k - 1 - s)
        for i in range(i_hi, i_lo - 1, -1):
            if cnt[i].any():
                cnt[i + 1] += np.roll(cnt[i], (p3[i] * p2[s]) % m)
        for i in range(0, max(0, k - s)):
            cnt[i][:] = 0.0
    return cnt[k]

def self_test():
    # L = 54: 3607 and 73013 are coupled (exact counts from Experiment 2), but 3607*73013 is too big
    # for a quick test; use L = 26 instead, where 7*233 = 1631 and 7*14753 are known from v18 data.
    L, k = 26, 16
    c = residue_distribution(L, k, 7 * 14753)
    assert abs(c[0] - 273) < 0.5, c[0]                       # count for d = 103271 (stress test v18)
    assert abs(c.sum() - math.comb(L, k)) < 0.5
    print("self-test passed")

def main():
    LMIN = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    LMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 90
    DMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 20_000_000
    self_test()
    done = json.load(open(OUT)) if os.path.exists(OUT) else []
    seen = {(r["L"], r["p"], r["q"]) for r in done}
    for L in range(LMIN, LMAX + 1):
        k = int(L * math.log(2) / math.log(3)); D = 2**L - 3**k
        primes = sorted(x for x in factorint(D, limit=DMAX) if 5 <= x <= DMAX // 5)
        pairs = [(p, q) for a, p in enumerate(primes) for q in primes[a + 1:] if p * q <= DMAX]
        for p, q in pairs:
            if (L, p, q) in seen: continue
            t = time.time(); m = p * q
            c = residue_distribution(L, k, m); N = c.sum()
            Pp = c[::p].sum() / N; Pq = c[::q].sum() / N; Ppq = c[0] / N
            rec = {"L": L, "k": k, "p": p, "q": q, "N": float(math.comb(L, k)), "pq_over_N": m / math.comb(L, k),
                   "ratio_p": Pp * p, "ratio_q": Pq * q, "ratio_pq": Ppq * m,
                   "coupling": Ppq / (Pp * Pq),
                   "rel_std_pq": float(c.std() / c.mean()),
                   "seconds": round(time.time() - t, 1)}
            done.append(rec); json.dump(done, open(OUT, "w"), indent=1)
            print(f"L={L:3} p={p:>7} q={q:>9}  ratio_p={rec['ratio_p']:.5f} ratio_q={rec['ratio_q']:.5f} "
                  f"coupling={rec['coupling']:.5f}  ({rec['seconds']}s)", flush=True)
    print("finished; results in", OUT)

if __name__ == "__main__":
    main()
