"""
Mechanism behind class-0 extremality (Observation obs:class0).

For p | Delta, divisibility p | beta is rotation invariant, so the count of class 0 is
L * (number of rotation classes with p | beta): it fluctuates like L * Poisson(mean/L),
i.e. with variance L * mean. A residue r != 0 is visited by a rotation class at most a few
times, so its count has variance ~ mean. Prediction: z0 = (c0 - mean)/sd has standard
deviation ~ sqrt(L) in the Poisson regime (sd ~ sqrt(mean)), instead of 1.
For primes NOT dividing Delta there is no rotation invariance and class 0 is ordinary.

Run from the project root: python3 scripts/class0_mechanism.py -> data/class0_mechanism.json
"""
import json, math, os, sys
import numpy as np
from sympy import factorint, nextprime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from exp1_fluctuations import residue_distribution

def run(Lmin=24, Lmax=56, pmax=400000):
    rows = []
    for L in range(Lmin, Lmax):
        k = int(L * math.log(2) / math.log(3))
        if math.gcd(L, k) != 1: continue          # coprime (L,k): every sequence is primitive
        D = 2**L - 3**k
        for p in [q for q in factorint(D, limit=pmax) if 50 <= q <= pmax]:
            cands = [("divides", p)] + [("control", q) for q in (nextprime(p), nextprime(nextprime(p))) if D % q]
            for label, q in cands:
                c = residue_distribution(L, k, q); mean = c.mean(); sd = c.std()
                if sd / mean < 1e-9: continue
                rows.append({"type": label, "L": L, "k": k, "p": int(q), "mean": float(mean),
                             "sd_over_sqrt_mean": float(sd / math.sqrt(mean)),
                             "z0": float((c[0] - mean) / sd),
                             "z0_poisson": float((c[0] - mean) / math.sqrt(mean)),
                             "top": bool((c > c[0] * (1 + 1e-12)).sum() == 0),
                             "bottom": bool((c < c[0] * (1 - 1e-12)).sum() == 0)})
    json.dump(rows, open(os.path.join(ROOT, "data/class0_mechanism.json"), "w"), indent=1)
    return rows

if __name__ == "__main__":
    rows = run()
    for lab in ["divides", "control"]:
        s = [r for r in rows if r["type"] == lab]
        pois = [r for r in s if r["sd_over_sqrt_mean"] < 1.5]         # Poisson regime
        print(f"{lab:8}: n={len(s):3} | class 0 top {sum(r['top'] for r in s):2}, bottom {sum(r['bottom'] for r in s):2}"
              f" | Poisson regime n={len(pois)}: rms of z0 = {math.sqrt(np.mean([r['z0']**2 for r in pois])):.2f}, "
              f"rms of z0/sqrt(L) = {math.sqrt(np.mean([r['z0']**2 / r['L'] for r in pois])):.2f}")
