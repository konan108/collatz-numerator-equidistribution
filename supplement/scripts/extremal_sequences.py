"""
Lists the actual sequences behind the largest gcds.

For (L, k = floor(L log_3 2)) and every divisor d of Delta that is attained by at most CAP
sequences, output all omega with d | beta_omega (meet-in-the-middle with subset masks),
reduced to rotation classes, with a primitivity flag.

Usage:  python3 scripts/extremal_sequences.py LMIN LMAX [CAP]   -> data/extremal_L{L}.json
A sequence is stored as an integer mask: bit s set  <=>  omega_s = 1.
"""
import gc, json, math, os, sys, time
import numpy as np
from sympy import divisors
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from exp2_maxgcd import mulmod

def half_sums_masks(positions, D):
    vals = {0: (np.array([0], dtype=np.int64), np.array([0], dtype=np.int64))}
    for s in sorted(positions, reverse=True):
        new = {}
        for r, (a, m) in vals.items():
            new.setdefault(r, []).append((a, m))
            b = a + (pow(3, r, D) * pow(2, s, D)) % D; b[b >= D] -= D
            new.setdefault(r + 1, []).append((b, m | (1 << s)))
        vals = {r: (np.concatenate([x[0] for x in lst]), np.concatenate([x[1] for x in lst])) for r, lst in new.items()}
        del new; gc.collect()
    return vals

def hits(k, d, left, right, cap):
    """all masks omega with d | beta_omega, or None if there are more than cap."""
    out = []
    for i, (Lv, Lm) in left.items():
        r = k - i
        if r not in right: continue
        Rv, Rm = right[r]
        A = (-mulmod(Lv % d, pow(3, r, d), d)) % d
        B = Rv % d; order = np.argsort(B, kind="stable"); Bs = B[order]
        lo = np.searchsorted(Bs, A, side="left"); hi = np.searchsorted(Bs, A, side="right")
        idx = np.nonzero(hi > lo)[0]
        if int((hi[idx] - lo[idx]).sum()) + len(out) > cap: return None
        for t in idx:
            for q in order[lo[t]:hi[t]]:
                out.append(int(Lm[t]) | int(Rm[q]))
    return out

def canon(mask, L):
    full = (1 << L) - 1; best = mask; x = mask; period = L
    for j in range(1, L):
        x = ((x >> 1) | ((x & 1) << (L - 1))) & full
        if x == mask and period == L: period = j
        if x < best: best = x
    return best, period

def run(L, cap):
    k = int(L * math.log(2) / math.log(3)); D = 2**L - 3**k; h = L // 2
    left = half_sums_masks(range(0, h), D); right = half_sums_masks(range(h, L), D)
    rec = {"L": L, "k": k, "Delta": D, "N": math.comb(L, k), "divisors": {}}
    for d in sorted(divisors(D), reverse=True):
        if d == 1: break
        hs = hits(k, d, left, right, cap)
        if hs is None: break                       # smaller divisors have even more hits
        classes = {}
        for m in hs:
            c, per = canon(m, L)
            classes[c] = per
        rec["divisors"][str(d)] = {"count": len(hs),
                                   "classes": [{"mask": c, "period": p, "primitive": p == L} for c, p in sorted(classes.items())]}
    return rec

if __name__ == "__main__":
    LMIN, LMAX = int(sys.argv[1]), int(sys.argv[2]); CAP = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
    for L in range(LMIN, LMAX + 1):
        out = os.path.join(ROOT, f"data/extremal/extremal_L{L}.json")
        if os.path.exists(out): continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        t = time.time(); rec = run(L, CAP); json.dump(rec, open(out, "w"))
        nd = len(rec["divisors"]); npr = sum(c["primitive"] for v in rec["divisors"].values() for c in v["classes"])
        print(f"L={L} k={rec['k']}: {nd} divisors listed, {npr} primitive class entries ({time.time()-t:.0f}s)", flush=True)
