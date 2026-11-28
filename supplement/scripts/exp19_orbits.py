"""
EXPERIMENT 19 -- Experiments 16 and 18 extended to q ~ 10^7, with fresh primes and seeds.
For each range of q (about 10^4 ... 10^7, factor 4 apart) and each of M primes in it, the C program c/orbits
computes the mean tail mu, cycle lam and rho = mu + lam over S start values (odd, 3 not dividing y, y < q;
all of them if S = 0) for six maps: T_q, the randomised map (W = 0.5), and the four 2x2 families of Exp 18.
Uncertainties are standard errors over the primes q (start values of one map are not independent).
Growth of rho/sqrt(q) for T_q: models  rho = a q^b  and  rho = c sqrt(q) ln q  are fitted on the ranges
q <= FITMAX and their predictions compared with the held-out larger ranges.

Usage (project root, after compiling with gcc, e.g.  gcc -O2 -o c/orbits c/orbits.c   -- on Windows the result is c/orbits.exe;
MSVC cannot be used because the program needs unsigned __int128):
    python scripts/exp19_orbits.py pilot              # a few q per range, prints time per run and a time estimate
    python scripts/exp19_orbits.py run M S WORKERS    # e.g.  run 100 20000 6
    python scripts/exp19_orbits.py summary data/exp19_results_S20000_v2.json
Results: data/exp19_results_S<S>_v2.json (appended while running; a restart skips finished (map, q, seed, S)).
Primes used in Experiments 16-18 are excluded.  Both growth models are fitted by least squares to log(rho/sqrt q)
over the individual primes of the ranges <= FITMAX; bootstrap intervals over primes (2000 resamples) are confidence intervals of the fitted curves,
not prediction intervals for new primes.
"""
import json, math, os, subprocess, sys, time
from multiprocessing import Pool
RANGES = [10000, 40000, 160000, 640000, 2560000, 10240000]
MAPS = [('real', 0, 0.0), ('randomised', 1, 0.5), ('F11 kept/injective', 2, 0), ('F10 kept/merged', 3, 0),
        ('F01 broken/injective', 4, 0), ('F00 broken/merged', 5, 0)]
FITMAX = 160000
VERSION = 2
OUT = None   # set in main: data/exp19_results_S<S>_v<VERSION>.json
BIN = os.path.join('c', 'orbits.exe' if os.name == 'nt' else 'orbits')
def isprime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0: return False
        i += 2
    return True
def earlier_primes():
    # primes used in Experiments 16, 17 and 18 (first 200 primes above 2500, 10000, 40000; first 200 above 160000)
    used = set()
    for lo in (2500, 10000, 40000, 160000):
        q = lo; c = 0
        while c < 200:
            q += 1
            if isprime(q): used.add(q); c += 1
    return used
EARLIER = None
def primes_near(lo, m, skip=7):
    # every 'skip'-th prime above 1.07*lo, so that the primes differ from those of Exp 16/18
    out = []; q = int(lo * 1.07); k = 0
    while len(out) < m:
        q += 1
        if q % 6 in (1, 5) and isprime(q):
            if k % skip == 0 and q not in EARLIER: out.append(q)
            k += 1
    return out
def job(a):
    name, mode, W, seed, S, q = a
    t0 = time.time()
    r = subprocess.run([BIN, str(mode), str(W), str(seed), str(S), str(q)], capture_output=True, text=True, check=True).stdout.split()
    return {'map': name, 'q': int(r[0]), 'n': int(r[1]), 'mu': float(r[2]), 'lam': float(r[3]), 'rho': float(r[4]),
            'overflow': int(r[5]), 'seed': seed, 'S': S, 'sec': time.time() - t0}
def summary(res):
    print(f"\n{'map':22s} {'range':>9s} {'maps':>5s}   rho/sqrt(q)        mu/sqrt(q)        lam/sqrt(q)     overflow")
    for name, _, _ in MAPS:
        for lo in RANGES:
            rs = [r for r in res if r['map'] == name and r['range'] == lo]
            if len(rs) < 2: continue
            line = f'{name:22s} {lo:9d} {len(rs):5d} '
            for k in ('rho', 'mu', 'lam'):
                v = [r[k] / math.sqrt(r['q']) for r in rs]; m = sum(v) / len(v)
                se = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
                line += f'  {m:7.2f} +- {se:5.2f}'
            print(line + f'   {sum(r["overflow"] for r in rs)}')
    rs = [r for r in res if r['map'] == 'real']
    fit = [r for r in rs if r['range'] <= FITMAX]; held = [r for r in rs if r['range'] > FITMAX]
    if len(fit) > 3 and held:
        import random
        def fitmodels(sample):
            # both models fitted by least squares to log(rho/sqrt q) over the individual primes
            Y = [math.log(r['rho'] / math.sqrt(r['q'])) for r in sample]
            XA = [math.log(r['q']) for r in sample]; n = len(Y); mx = sum(XA) / n; my = sum(Y) / n
            sxx = sum((x - mx) ** 2 for x in XA)
            bA = sum((x - mx) * (y - my) for x, y in zip(XA, Y)) / sxx; aA = my - bA * mx
            cB = my - sum(math.log(math.log(r['q'])) for r in sample) / n
            rssA = sum((y - aA - bA * x) ** 2 for x, y in zip(XA, Y))
            rssB = sum((y - cB - math.log(math.log(r['q']))) ** 2 for r, y in zip(sample, Y))
            return aA, bA, cB, rssA, rssB
        aA, bA, cB, rssA, rssB = fitmodels(fit)
        print(f'\nfit on ranges <= {FITMAX} ({len(fit)} primes), target log(rho/sqrt q):')
        print(f'  power law     rho/sqrt(q) = {math.exp(aA):.3f} q^{bA:.3f}      (rho ~ q^{bA+0.5:.3f}),  RSS {rssA:.2f}')
        print(f'  log law       rho/sqrt(q) = {math.exp(cB):.3f} ln q              RSS {rssB:.2f}')
        random.seed(12345); boots = []
        byrange = {}
        for r in fit: byrange.setdefault(r['range'], []).append(r)
        for _ in range(2000):
            sample = [random.choice(v) for v in byrange.values() for _ in v]   # resample primes within each range
            boots.append(fitmodels(sample))
        print('  held-out ranges (geometric mean of rho/sqrt q, i.e. exp of mean log):')
        for lo in RANGES:
            h = [r for r in held if r['range'] == lo]
            if not h: continue
            ly = [math.log(r['rho'] / math.sqrt(r['q'])) for r in h]; m = sum(ly) / len(ly)
            se = math.sqrt(sum((x - m) ** 2 for x in ly) / max(1, len(ly) - 1) / len(ly))
            lq = sum(math.log(r['q']) for r in h) / len(h); llq = sum(math.log(math.log(r['q'])) for r in h) / len(h)
            pA = [a + b * lq for a, b, c, _, _ in boots]; pB = [c + llq for a, b, c, _, _ in boots]
            def ci(v):
                v = sorted(v); return v[int(0.025 * len(v))], v[int(0.975 * len(v))]
            la, ha = ci(pA); lb, hb = ci(pB)
            print(f'    range {lo:9d} ({len(h)} primes): observed {math.exp(m):6.2f} [{math.exp(m-2*se):.2f}, {math.exp(m+2*se):.2f}]'
                  f'   power law {math.exp(aA+bA*lq):6.2f} [{math.exp(la):.2f}, {math.exp(ha):.2f}]'
                  f'   log law {math.exp(cB+llq):6.2f} [{math.exp(lb):.2f}, {math.exp(hb):.2f}]')
def main():
    if not os.path.exists(BIN): sys.exit('compile first:  gcc -O2 -o c/orbits c/orbits.c')
    if sys.argv[1] == 'pilot':
        for lo in RANGES:
            q = primes_near(lo, 1)[0]
            for name, mode, W in MAPS[:3]:
                r = job((name, mode, W, 99, 20000 if lo > 100000 else 0, q))
                print(f'{name:22s} q={q:9d} starts={r["n"]:7d} {r["sec"]:6.1f} s  rho/sqrt(q)={r["rho"]/math.sqrt(q):6.2f}  overflow={r["overflow"]}', flush=True)
        print('\nTime estimate for "run M S W": about (sum of the times above for one map, per range) x 2 x M / W.')
        return
    global OUT
    M, S, WK = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    os.makedirs('data', exist_ok=True)
    OUT = f'data/exp19_results_S{S}_v{VERSION}.json'
    res = json.load(open(OUT)) if os.path.exists(OUT) else []
    done = {(r['map'], r['q'], r['seed'], r['S']) for r in res}
    jobs = []
    for lo in RANGES:
        for i, q in enumerate(primes_near(lo, M)):
            for name, mode, W in MAPS:
                seed = 1000003 + 7919 * i + 104729 * mode; SS = S if q > 4 * S else 0
                if (name, q, seed, SS) not in done:
                    jobs.append((name, mode, W, seed, SS, q))
    rng = {q: lo for lo in RANGES for q in primes_near(lo, M)}
    print(f'{len(jobs)} runs to do', flush=True); t0 = time.time()
    with Pool(WK) as pool:
        for k, r in enumerate(pool.imap_unordered(job, jobs), 1):
            r['range'] = rng[r['q']]; res.append(r)
            if k % 20 == 0 or k == len(jobs):
                json.dump(res, open(OUT, 'w'))
                print(f'{k}/{len(jobs)} runs  [{(time.time()-t0)/60:.1f} min]', flush=True)
    for r in res: r['range'] = rng.get(r['q'], r.get('range'))
    json.dump(res, open(OUT, 'w')); summary(res)
if __name__ == '__main__':
    EARLIER = earlier_primes()
    if len(sys.argv) > 2 and sys.argv[1] == 'summary': summary(json.load(open(sys.argv[2])))
    else: main()
