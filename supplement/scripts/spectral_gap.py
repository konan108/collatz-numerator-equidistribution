"""
Spectral data for Theorem thm:fixed_d (equidistribution of beta mod a fixed d).
M_z = P_0 + z P_1 on functions on Z/d, P_0: x -> x/2, P_1: x -> (3x+1)/2.  Constants are an eigenvector
with eigenvalue 1+z.  kappa(d) := max_theta rho(M_{r e^{i theta}} | sum-zero functions) / (1+r),
r = gamma/(1-gamma) (the saddle point for k/L = gamma).
Usage: python3 scripts/spectral_gap.py [PMAX] [NTHETA]  -> data/spectral_gap.json
"""
import json, math, os, sys
import numpy as np
from sympy import primerange
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMMA = math.log(2) / math.log(3); R = GAMMA / (1 - GAMMA)

def perms(d):
    inv2 = pow(2, -1, d); x = np.arange(d)
    return (x * inv2) % d, ((3 * x + 1) * inv2) % d

def kappa(d, ntheta=48, r=R):
    a, b = perms(d); idx = np.arange(d)
    P0 = np.zeros((d, d)); P0[idx, a] = 1          # (P0 f)(x) = f(x/2)
    P1 = np.zeros((d, d)); P1[idx, b] = 1
    J = np.ones((d, d)) / d                        # projection on constants; commutes with P0, P1
    best = 0.0; arg = 0.0
    for t in np.linspace(0, math.pi, ntheta + 1):  # theta -> -theta is complex conjugation
        z = r * np.exp(1j * t)
        ev = np.linalg.eigvals(P0 + z * P1 - (1 + z) * J)   # removes the eigenvalue 1+z, keeps the rest
        m = np.abs(ev).max()
        if m > best: best, arg = m, t
    return best / (1 + r), arg

if __name__ == "__main__":
    PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 443
    NT = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    out = []
    for p in primerange(5, PMAX + 1):
        k_, t_ = kappa(p, NT)
        H = set(); todo = [1]
        while todo:
            y = todo.pop()
            if y not in H: H.add(y); todo += [2 * y % p, 3 * y % p]
        out.append({"p": int(p), "kappa": k_, "theta": t_, "h": len(H)})
        print(p, f"{k_:.4f}", f"theta={t_:.3f}", "h=", len(H), flush=True)
    json.dump(out, open(os.path.join(ROOT, "data/spectral_gap.json"), "w"), indent=1)
