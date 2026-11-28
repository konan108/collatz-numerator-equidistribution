"""
EXPERIMENT 17 -- which property of T_q keeps orbits from running into themselves?
Same measurement as Experiment 16 (rho = number of distinct points of an orbit, mu = tail, lam = cycle), for
   real        T_q
   inj B       y odd -> (3 s(y) + q)/2, where s permutes the odd numbers inside blocks of B numbers of the same
               residue mod 6 (a random affine permutation per block).  INJECTIVE on odd numbers like T_q, same
               sizes, but the exact relation (2^L - 3^k) y = q beta is destroyed.
   frac p      y odd -> (3y + q_y)/2 with q_y = q + 6 r_y (|6 r_y| <= 0.5 q) for a random proportion p of the odd
               numbers and q_y = q otherwise.  NOT injective on the perturbed points.
Usage: python exp17_cause.py 6 200      (workers, maps per case);  result: exp17_results.json + table on screen.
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
    q, seed, mode, par = args
    R = int(0.5 * q / 6); info = {}; cyc = []; sq = math.sqrt(q); n = 0; s = [0.0, 0.0, 0.0]
    for y0 in range(1, q, 2):
        if y0 % 3 == 0: continue
        path = []; pos = {}; y = y0
        while True:
            if y in info:
                mu, lam = info[y]; L = len(path)
                for i in range(L): info[path[i]] = (mu + L - i, lam)
                break
            if y in pos:
                j = pos[y]; L = len(path); lam = L - j; cyc.append(lam)
                for i in range(j, L): info[path[i]] = (0, lam)
                for i in range(j): info[path[i]] = (j - i, lam)
                break
            pos[y] = len(path); path.append(y)
            if y & 1:
                if mode == 'real':
                    y = (3 * y + q) >> 1
                elif mode == 'inj':
                    B = par; c = y % 6; m = y // 6; blk = m // B; idx = m % B
                    h = mix(blk * 2 + (c == 5), seed)
                    a = 2 * (h % (B // 2)) + 1 if B > 2 else 1; b = (h >> 20) % B
                    y = (3 * (6 * (blk * B + (a * idx + b) % B) + c) + q) >> 1
                else:
                    h = mix(y, seed)
                    qy = q + 6 * ((h >> 12) % (2 * R + 1) - R) if (h % 100000) < par * 100000 else q
                    y = (3 * y + qy) >> 1
            else:
                y >>= 1
        mu, lam = info[y0]; n += 1; s[0] += mu + lam; s[1] += mu; s[2] += lam
    return {'q': q, 'n': n, 'mean': [v / n / sq for v in s], 'ncyc': len(cyc)}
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
            for mode, par in (('real', 0), ('inj', 2), ('inj', 16), ('inj', 256), ('frac', 0.001), ('frac', 0.01), ('frac', 0.1), ('frac', 1.0)):
                res = pool.map(one_map, [(pr[i], i + 1, mode, par) for i in range(nmaps)], chunksize=1)
                n = sum(r['n'] for r in res); mean = [sum(r['mean'][j] * r['n'] for r in res) / n for j in range(3)]
                name = f'q~{qlo} {mode} {par}'
                out[name] = {'maps': nmaps, 'mean_rho_mu_lam_over_sqrt_q': mean, 'cycles_per_map': sum(r['ncyc'] for r in res) / nmaps}
                print(f'{name:22s} rho {mean[0]:6.2f}  mu {mean[1]:6.2f}  lam {mean[2]:6.2f}  (in units of sqrt(q))   cycles/map {out[name]["cycles_per_map"]:.2f}   [{(time.time()-t0)/60:.1f} min]', flush=True)
                json.dump(out, open('exp17_results.json', 'w'))
if __name__ == '__main__':
    main()
