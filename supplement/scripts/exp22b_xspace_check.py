"""
Independent cross-check for Experiment 22b (not part of the pre-specified experiment).
Recomputes kappa at the stored best angle in the ORIGINAL basis (functions on Z/pZ with sum zero),
without the Fourier reduction used in exp22_kappa.py:
    (M_z f)(x) = f(x/2) + z f((3x+1)/2),   f -> f - mean(f) after each step.
For prime p the sum-zero space equals W_p, so the values must agree with data/exp22b_main.jsonl.

  python3 scripts/exp22b_xspace_check.py [--n 600] [--count 10] [--seed 7]
"""
import argparse, json, math, os, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def kappa_x(p, z, n, seed):
    inv2 = pow(2, -1, p); x = np.arange(p)
    A = (x * inv2) % p; B = ((3 * x + 1) * inv2) % p
    rng = np.random.default_rng(seed)
    f = rng.standard_normal(p) + 1j * rng.standard_normal(p); f -= f.mean(); f /= np.linalg.norm(f)
    logs = 0.0; mark = None
    for j in range(1, n + 1):
        f = f[A] + z * f[B]; f -= f.mean()
        s = np.linalg.norm(f); logs += math.log(s); f /= s
        if j == n // 2: mark = logs
    return math.exp((logs - mark) / (n - n // 2)) / (1 + abs(z))

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=600); ap.add_argument("--count", type=int, default=10)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
L = json.load(open(os.path.join(ROOT, "data", "exp22b_moduli.json")))
M = {}
for line in open(os.path.join(ROOT, "data", "exp22b_main.jsonl")):
    o = json.loads(line); M[o["key"]] = o
rng = np.random.default_rng(a.seed)
idx = rng.choice(len(L["H2_pairs"]), a.count, replace=False)
gamma = math.log(2) / math.log(3); r = gamma / (1 - gamma)
worst = 0
for i in sorted(idx):
    for d, role in zip(L["H2_pairs"][i], ("H2S", "H2C")):
        rec = M[f"{role}:{d}"]["recs"][0]
        n = max(a.n, rec["n_used"])
        v = kappa_x(d, r * np.exp(1j * rec["theta_best"]), n, 99)
        dev = abs(v - rec["kappa_new"]); worst = max(worst, dev)
        print(f"{role} p={d}: stored {rec['kappa_new']:.5f}  x-space {v:.5f}  diff {dev:.5f}  (n={n})", flush=True)
print(f"largest difference {worst:.5f}")
