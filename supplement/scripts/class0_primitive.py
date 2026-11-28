"""Class-0 statistics of beta mod p for PRIMITIVE sequences (re-analysis of Experiment 1).
For the cases of Experiment 1 with measurable deviations, recompute the residue distribution,
remove periodic sequences exactly (Moebius inversion), and record rank and z-score of class 0.
Run from the project root: python3 scripts/class0_primitive.py -> data/class0_primitive.json"""
import json, math, os, sys
import numpy as np
from sympy import divisors, mobius
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from exp1_fluctuations import residue_distribution

def primitive_distribution(L, k, p):
    c = residue_distribution(L, k, p).copy()
    D = 2**L - 3**k
    for m in divisors(math.gcd(L, k)):
        if m == 1 or mobius(m) == 0: continue
        Lp, kp = L // m, k // m
        mult = (D // (2**Lp - 3**kp)) % p
        sub = residue_distribution(Lp, kp, p)
        img = np.zeros(p)
        np.add.at(img, (np.arange(p) * mult) % p, sub)      # residues r -> mult * r
        c += int(mobius(m)) * img
    return c

if __name__ == "__main__":
    e1 = [r for r in json.load(open(os.path.join(ROOT, "data/exp1_results.json")))
          if r["p"] >= 50 and r["rel_std"] > 1e-9]
    out = []
    for r in e1:
        L, k, p = r["L"], r["k"], r["p"]
        c = primitive_distribution(L, k, p); mean = c.mean(); sd = c.std()
        rec = {"L": L, "k": k, "p": p, "gcdLk": math.gcd(L, k),
               "rank0_all": r["rank0"], "z0_all": r["z0"],
               "rank0_prim": int((c > c[0] * (1 + 1e-12)).sum()) + 1,
               "rank0_from_bottom_prim": int((c < c[0] * (1 - 1e-12)).sum()) + 1,
               "z0_prim": float((c[0] - mean) / sd)}
        out.append(rec)
        print(f"L={L:3} p={p:>8} gcd={rec['gcdLk']:2}  all: rank {r['rank0']:>7} z {r['z0']:+7.2f}   "
              f"primitive: rank {rec['rank0_prim']:>7} z {rec['z0_prim']:+7.2f}", flush=True)
    json.dump(out, open(os.path.join(ROOT, "data/class0_primitive.json"), "w"), indent=1)
