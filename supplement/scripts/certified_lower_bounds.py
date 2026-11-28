"""
Certified lower bounds for the spectral constant of Theorem 3.2 (Lemma tr_lattice, Corollary kappa_exact).

For a prime p >= 5 and words omega in {0,1}^L with k ones, F_omega(x) = (3^k x + beta_omega)/2^L mod p.
Lemma: Tr(M_z^L | V) = sum over k with p | 2^L - 3^k of z^k * (p*Z(L,k) - C(L,k)),
       Z(L,k) = #{omega in Omega_{L,k} : p | beta_omega}.
Corollary: rho(M_z|V) >= (|Tr(M_z^L|V)| / (p-1))^(1/L) for every L.

Z(L,k) is computed EXACTLY (Python integers) by dynamic programming over the translation constant
c of F_omega: appending a letter maps c to c/2 (letter 0) or (3c+1)/2 (letter 1); only the counts at
c = 0 matter, and they are exact integers. The final bound is evaluated in interval arithmetic
(mpmath.iv, 60 digits) at z = r = gamma/(1-gamma), gamma = log_3 2, so the printed lower bound is rigorous.

  python3 scripts/certified_lower_bounds.py [p ...] [--L 200]
Writes data/certified_lower_bounds.json.
"""
import sys, json, math, os, argparse
import numpy as np
from mpmath import iv, mp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lattice_ks(p, L):
    a = pow(2, L, p)
    return [k for k in range(L + 1) if pow(3, k, p) == a]


def bounds(p, Lmax):
    inv2 = pow(2, -1, p)
    idx = np.arange(p)
    mapA = (idx * inv2) % p
    mapB = ((3 * idx + 1) * inv2) % p
    cur = [np.zeros(p, dtype=object)]
    cur[0][0] = 1
    iv.dps = 60
    g = iv.log(2) / iv.log(3)
    r = g / (1 - g)
    out = []
    for L in range(1, Lmax + 1):
        new = [np.zeros(p, dtype=object) for _ in range(L + 1)]
        for k, arr in enumerate(cur):
            np.add.at(new[k], mapA, arr)
            np.add.at(new[k + 1], mapB, arr)
        cur = new
        ks = lattice_ks(p, L)
        if not ks:
            continue
        terms = [(k, p * int(cur[k][0]) - math.comb(L, k)) for k in ks]
        tr = iv.mpf(0)
        for k, e in terms:
            tr += r**k * e
        if 0 in tr:                       # trace not certified to be non-zero: no bound
            continue
        lb = (abs(tr) / (p - 1)) ** (iv.mpf(1) / L) / (1 + r)
        out.append({"L": L, "lattice_k": ks, "errors": [str(e) for _, e in terms],
                    "lower_bound": float(lb.a), "lower_bound_interval": [str(lb.a), str(lb.b)]})
    return out


def shortest_relation(p, Lmax=200):
    for l in range(1, Lmax + 1):
        ks = [k for k in lattice_ks(p, l) if k >= 1]
        if ks:
            return l, ks[0]
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("primes", nargs="*", type=int, default=[2699, 8609, 857, 3539, 4993, 2003, 1009])
    ap.add_argument("--L", type=int, default=200)
    a = ap.parse_args()
    res = {}
    for p in a.primes:
        b = bounds(p, a.L)
        best = max(b, key=lambda x: x["lower_bound"]) if b else None
        rel = shortest_relation(p)
        res[str(p)] = {"shortest_relation_1<=m<=l": rel, "best": best, "all": b}
        print(p, "relation", rel, "best certified lower bound",
              (round(best["lower_bound"], 4), best["L"]) if best else None, flush=True)
    path = os.path.join(ROOT, "data", "certified_lower_bounds.json")
    json.dump({"Lmax": a.L, "z": "r = gamma/(1-gamma) (real)", "results": res}, open(path, "w"), indent=1)
    print("written", path)
