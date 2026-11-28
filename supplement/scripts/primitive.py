"""
Primitive (aperiodic) counts.

A sequence w in Omega_{L,k} is PERIODIC if w = (w')^m with m > 1; then
    beta_w = (Delta_{L,k} / Delta_{L/m,k/m}) * beta_{w'}          (Lemma lem:periodic)
so periodic sequences divide large parts of Delta automatically, without corresponding to a
new cycle. This module converts every exact count
    A(L,k,d) = #{w in Omega_{L,k} : d | beta_w}
into the count over PRIMITIVE sequences by Moebius inversion over m | gcd(L,k):
    A_prim(L,k,d) = sum_m mu(m) * A(L/m, k/m, d / gcd(d, Delta_{L,k}/Delta_{L/m,k/m})).
The sub-counts (L/m <= 29) are computed exactly here.

Run from the project root:  python3 scripts/primitive.py   -> data/primitive_counts.json
"""
import json, math, os, sys
import numpy as np
from sympy import divisors as sym_divisors, mobius

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from exp2_maxgcd import half_sums, count_divisible

_cache = {}
def count_all(L, k, d):
    """Exact #{w in Omega_{L,k} : d | beta_w} for any modulus d coprime to 6 (small L)."""
    if d == 1: return math.comb(L, k)
    key = (L, k, d)
    if key not in _cache:
        h = L // 2
        left, right = half_sums(range(0, h), d), half_sums(range(h, L), d)
        _cache[key] = count_divisible(k, d, left, right)
    return _cache[key]

def n_primitive(L, k):
    g = math.gcd(L, k)
    return sum(int(mobius(m)) * math.comb(L // m, k // m) for m in sym_divisors(g))

def primitive_count(L, k, d, count_full):
    g = math.gcd(L, k); D = 2**L - 3**k
    total = count_full
    for m in sym_divisors(g):
        if m == 1 or mobius(m) == 0: continue
        Lp, kp = L // m, k // m
        quo = D // (2**Lp - 3**kp)
        total += int(mobius(m)) * count_all(Lp, kp, d // math.gcd(d, quo))
    return total

def load_raw():
    """All exact data: list of {L,k,Delta,N,series,div:{d:count}}."""
    recs = []
    for f in ["scripts/stress_8_20.json", "scripts/stress_21_44.json"]:
        for r in json.load(open(os.path.join(ROOT, f))):
            recs.append({"L": r["L"], "k": r["k"], "Delta": r["Delta"], "N": r["N"], "series": "main",
                         "div": {x["d"]: x["count"] for x in r["divisors"]}})
    for name, series in [("data/exp2_results.json", "main"), ("data/exp4_results.json", "other_k")]:
        for r in json.load(open(os.path.join(ROOT, name))).values():
            recs.append({"L": r["L"], "k": r["k"], "Delta": r["Delta"], "N": r["N"], "series": series,
                         "div": {int(d): v["count"] for d, v in r["divisors"].items()}})
    recs.sort(key=lambda r: (r["series"], r["L"], -r["k"]))
    return recs

def build():
    out = []
    for r in load_raw():
        L, k = r["L"], r["k"]; Np = n_primitive(L, k)
        div = {}
        for d, c in r["div"].items():
            cp = primitive_count(L, k, d, c)
            assert 0 <= cp <= c, (L, k, d, c, cp)
            assert cp % L == 0, ("primitive hits must come in full rotation classes", L, k, d, cp)
            div[str(d)] = {"all": c, "prim": cp, "expected_prim": Np / d}
        hits = [int(d) for d, v in div.items() if v["prim"] > 0]
        hits_all = [int(d) for d, v in div.items() if v["all"] > 0]
        out.append({"L": L, "k": k, "gcdLk": math.gcd(L, k), "series": r["series"], "Delta": r["Delta"],
                    "N": r["N"], "N_prim": Np, "g_all": max(hits_all) if hits_all else 1,
                    "g_prim": max(hits) if hits else 1, "div": div})
        print(f"{r['series']:8} L={L:2} k={k:2} gcd={math.gcd(L,k):2}  Delta/g_all={r['Delta']//out[-1]['g_all']:>16}  "
              f"Delta/g_prim={r['Delta']//out[-1]['g_prim']:>16}", flush=True)
    json.dump(out, open(os.path.join(ROOT, "data/primitive_counts.json"), "w"), indent=1)

if __name__ == "__main__":
    build()
