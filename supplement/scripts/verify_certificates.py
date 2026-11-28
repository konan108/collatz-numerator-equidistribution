"""
Independent check of the certified lower bounds in Table 1 (Example 3.5), in exact rational arithmetic only
(no floating point, no mpmath). It takes the stored exact integer errors E_p(L,k) from
data/certified_lower_bounds.json and checks, for every table entry (p, L, value v), the inequality

    (p-1) * v^L * (1+r_hi)^L  <=  |Tr|_lo ,

where |Tr|_lo is a rigorous lower bound for |sum_k r^k E_p(L,k)| over the whole interval r in [r_lo, r_hi]
containing r = gamma/(1-gamma), gamma = log_3 2. This certifies rho(M_r|V)/(1+r) >= v by Corollary 3.4(ii).

The interval for gamma is itself certified by integer comparisons: gamma < m/n  <=>  2^n < 3^m.
The integer counts are NOT recomputed here (that is done by certified_lower_bounds.py and was reproduced
independently); this script checks only the evaluation step.

  python3 scripts/verify_certificates.py
"""
import json, os, sys
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def gamma_bounds(n=2_000_000):
    """rational lo < gamma < hi with hi - lo = 1/n, certified by 2^n vs 3^m."""
    # find m with 3^m <= 2^n < 3^(m+1), i.e. m = floor(n*gamma)
    two = 2 ** n
    m = int(n * 0.6309297535714574) - 2
    while 3 ** (m + 1) <= two:
        m += 1
    assert 3 ** m < two < 3 ** (m + 1)        # strict: 2^n is never a power of 3
    return F(m, n), F(m + 1, n)                 # m/n < gamma < (m+1)/n


def main():
    d = json.load(open(os.path.join(ROOT, "data", "certified_lower_bounds.json")))
    g_lo, g_hi = gamma_bounds()
    r_lo, r_hi = g_lo / (1 - g_lo), g_hi / (1 - g_hi)
    ok = True
    for p_str, v in d["results"].items():
        p = int(p_str)
        best = v["best"]
        L = best["L"]
        claimed = F(int(best["lower_bound"] * 1000), 1000)      # the table value, rounded down to 3 decimals
        lo = hi = F(0)
        for k, e in zip(best["lattice_k"], best["errors"]):
            e = int(e)
            a, b = (r_lo ** k) * e, (r_hi ** k) * e               # term is monotone in r > 0
            lo += min(a, b); hi += max(a, b)
        if lo <= 0 <= hi:
            print(p, "trace interval contains 0: FAIL"); ok = False; continue
        tr_lo = min(abs(lo), abs(hi))
        holds = (p - 1) * claimed ** L * (1 + r_hi) ** L <= tr_lo
        ok &= holds
        print(f"p={p} L={L} table value {float(claimed):.3f}: {'certified' if holds else 'FAIL'}")
    print("all certified" if ok else "SOME CHECKS FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
