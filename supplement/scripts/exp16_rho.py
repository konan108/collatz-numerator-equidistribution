"""
EXPERIMENT 16 -- how soon do orbits of T_q run into themselves?  Real maps against randomised maps.
For a start value y the orbit y, T(y), T^2(y), ... consists of a tail of mu(y) points followed by a cycle of
lam(y) points; rho(y) = mu(y) + lam(y) is the number of distinct points.  For a random mapping of n points,
P(rho > t) = exp(-t^2/(2n)) (hazard growing linearly in t).  Here rho is computed for EVERY odd start y < q,
3 not dividing y, for
   real      T_q(y) = y/2, (3y+q)/2,              q prime,
   surrogate T(y)   = y/2, (3y+q_y)/2,            q_y = q + 6 r_y, r_y random but fixed for each y, |6 r_y| <= W q.
Output: survival function of rho/sqrt(q), of mu/sqrt(q) and lam/sqrt(q), per range of q, and the hazard.

Usage:  python exp16_rho.py            (default: 6 worker processes, about 10-20 minutes)
        python exp16_rho.py 6 200      (workers, maps per case)
Result: exp16_results.json and a table on the screen -- please send both.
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
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True

TB = [0.25, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48]

def one_map(args):
    q, seed, W = args                      # seed = 0: real map
    R = int(W * q / 6)
    info = {}                              # y -> (mu, lam)
    cyc = []                               # cycle lengths
    sq = math.sqrt(q)
    cnt = {'rho': [0] * len(TB), 'mu': [0] * len(TB), 'lam': [0] * len(TB)}
    n = 0; srho = smu = slam = 0.0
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
                qy = q if seed == 0 else q + 6 * (mix(y, seed) % (2 * R + 1) - R)
                y = (3 * y + qy) >> 1
            else:
                y >>= 1
        mu, lam = info[y0]; n += 1; srho += mu + lam; smu += mu; slam += lam
        for name, v in (('rho', mu + lam), ('mu', mu), ('lam', lam)):
            u = v / sq
            for i, t in enumerate(TB):
                if u > t: cnt[name][i] += 1
                else: break
    return {'q': q, 'seed': seed, 'n': n, 'cnt': cnt, 'mean': [srho / n / sq, smu / n / sq, slam / n / sq],
            'cycles': sorted(cyc)}

def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    nmaps = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    cases = []
    for qlo in (2500, 10000, 40000, 160000):
        pr = []; q = qlo
        while len(pr) < max(nmaps, 10):
            q += 1
            if isprime(q): pr.append(q)
        m = max(nmaps, 10) if qlo < 160000 else max(10, nmaps // 4)
        cases.append((f'real      q~{qlo}', [(p, 0, 0.0) for p in pr[:m]]))
        cases.append((f'surrogate q~{qlo} W=0.5', [(pr[i], i + 1, 0.5) for i in range(m)]))
        if qlo == 10000:
            cases.append((f'surrogate q~{qlo} W=0.02', [(pr[i], i + 1, 0.02) for i in range(m)]))
    out = {}; t0 = time.time()
    with Pool(workers) as pool:
        for name, jobs in cases:
            res = pool.map(one_map, jobs, chunksize=1)
            n = sum(r['n'] for r in res)
            S = {k: [sum(r['cnt'][k][i] for r in res) / n for i in range(len(TB))] for k in ('rho', 'mu', 'lam')}
            mean = [sum(r['mean'][j] * r['n'] for r in res) / n for j in range(3)]
            ncyc = sum(len(r['cycles']) for r in res) / len(res)
            out[name] = {'maps': len(res), 'starts': n, 'S': S, 'mean': mean, 'cycles_per_map': ncyc,
                         'cycle_lengths': [(r['q'], r['cycles']) for r in res]}
            print(f'\n{name}: {len(res)} maps, {n} starts, {ncyc:.2f} cycles per map, mean rho/mu/lam over sqrt(q) = '
                  f'{mean[0]:.2f} / {mean[1]:.2f} / {mean[2]:.2f}   [{(time.time()-t0)/60:.1f} min]')
            print('   t        ' + ' '.join(f'{t:7g}' for t in TB))
            for k in ('rho', 'mu', 'lam'):
                print(f'   P({k:3s}>t) ' + ' '.join(f'{v:7.4f}' for v in S[k]))
            hz = []
            for i in range(1, len(TB)):
                a, b = S['rho'][i - 1], S['rho'][i]
                hz.append(math.log(a / b) / (TB[i] - TB[i - 1]) if a > 0 and b > 0 else float('nan'))
            print('   hazard(rho) between t-values: ' + ' '.join(f'{h:6.3f}' for h in hz), flush=True)
            json.dump({'TB': TB, 'cases': out}, open('exp16_results.json', 'w'))
    print('\nfinished: exp16_results.json')

if __name__ == '__main__':
    main()
