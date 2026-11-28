"""
EXPERIMENT 18 -- 2x2 design: congruence mod q (A) and injectivity on odd numbers (I), varied independently.
Odd numbers are grouped in disjoint pairs {a, b = a + 2s}; u = T_q(a), v = T_q(b) = u + 3s.  For each pair a
fair coin (fixed for the map) decides:
   injective variant:      images (u, v) or (v, u)           merged variant:   images (u, u) or (v, v)
so each single point has the same image distribution (u or v with probability 1/2) in both variants.
   s = q        : v = u (mod q), the relation T(y) = 3y/2 (mod q) is preserved  (A = 1)
   s = q+1 or q+2 (not divisible by 3): the relation is broken                     (A = 0)
Pairs whose partner is divisible by 3 (never visited by an orbit) are left unchanged, in all families alike.
Even numbers are halved as in T_q.  Measured as in Exp 16/17: rho, mu (tail), lam (cycle), all odd starts
y < q, 3 not dividing y, q prime.  For A = 1 every cycle is checked to satisfy 2^L = 3^k (mod q).
Usage: python exp18_factorial.py 6 200
"""
import json, math, sys, time
from multiprocessing import Pool
M64 = (1 << 64) - 1
def mix(y, seed):
    z = (y + seed * 0x9E3779B97F4A7C15) & M64
    z ^= z >> 30; z = (z * 0xBF58476D1CE4E5B9) & M64
    z ^= z >> 27; z = (z * 0x94D049BB133111EB) & M64
    return z ^ (z >> 31)
def isprime(n):
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return n > 1
def one_map(args):
    q, seed, A, I = args                   # A, I in {0, 1}; A = I = None: real map
    s = q if A else (q + 1 if (q + 1) % 3 else q + 2)
    info = {}; sq = math.sqrt(q); n = 0; tot = [0.0, 0.0, 0.0]; ncyc = 0; bad = 0; npert = 0; nodd = 0
    for y0 in range(1, q, 2):
        if y0 % 3 == 0: continue
        path = []; pos = {}; y = y0
        while True:
            if y in info:
                mu, lam = info[y]; L = len(path)
                for i in range(L): info[path[i]] = (mu + L - i, lam)
                break
            if y in pos:
                j = pos[y]; L = len(path); lam = L - j; ncyc += 1
                if A:
                    k = sum(1 for i in range(j, L) if path[i] & 1)
                    if (pow(2, lam, q) - pow(3, k, q)) % q: bad += 1
                for i in range(j, L): info[path[i]] = (0, lam)
                for i in range(j): info[path[i]] = (j - i, lam)
                break
            pos[y] = len(path); path.append(y)
            if y & 1:
                nodd += 1
                if A is None:
                    y = (3 * y + q) >> 1
                else:
                    first = (y // (2 * s)) % 2 == 0
                    lo = y if first else y - 2 * s
                    if (lo + 2 * s) % 3 == 0 or lo % 3 == 0:
                        y = (3 * y + q) >> 1
                    else:
                        npert += 1
                        u = (3 * lo + q) >> 1; c = mix(lo, seed) & 1
                        if I: y = u + 3 * s if (c ^ (0 if first else 1)) else u
                        else: y = u + 3 * s if c else u
            else:
                y >>= 1
        mu, lam = info[y0]; n += 1; tot[0] += mu + lam; tot[1] += mu; tot[2] += lam
    return {'n': n, 'mean': [v / n / sq for v in tot], 'ncyc': ncyc, 'bad': bad, 'pert': npert / max(nodd, 1)}
def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    nmaps = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    out = {}; t0 = time.time()
    with Pool(workers) as pool:
        for qlo in (10000, 40000):
            pr = []; q = qlo
            while len(pr) < nmaps:
                q += 1
                if isprime(q): pr.append(q)
            for name, A, I in (('real', None, None), ('F11 A kept, injective', 1, 1), ('F10 A kept, merged', 1, 0),
                               ('F01 A broken, injective', 0, 1), ('F00 A broken, merged', 0, 0)):
                res = pool.map(one_map, [(pr[i], i + 1, A, I) for i in range(nmaps)], chunksize=1)
                n = sum(r['n'] for r in res); mean = [sum(r['mean'][j] * r['n'] for r in res) / n for j in range(3)]
                import statistics
                se = [statistics.pstdev([r['mean'][j] for r in res]) / math.sqrt(nmaps) for j in range(3)]
                key = f'q~{qlo} {name}'
                out[key] = {'maps': nmaps, 'mean': mean, 'se': se, 'cycles_per_map': sum(r['ncyc'] for r in res) / nmaps,
                            'congruence_violations': sum(r['bad'] for r in res), 'perturbed_share': sum(r['pert'] for r in res) / nmaps}
                print(f'{key:34s} rho {mean[0]:5.2f}±{se[0]:.2f}  mu {mean[1]:5.2f}±{se[1]:.2f}  lam {mean[2]:5.2f}±{se[2]:.2f}  cyc/map {out[key]["cycles_per_map"]:.2f}  '
                      f'perturbed {out[key]["perturbed_share"]:.2f}  viol {out[key]["congruence_violations"]}  [{(time.time()-t0)/60:.1f} min]', flush=True)
                json.dump(out, open('exp18_results.json', 'w'))
if __name__ == '__main__':
    main()
