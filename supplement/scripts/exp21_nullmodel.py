"""
EXPERIMENT 21 -- block-randomised null models (pre-registered: NULLMODEL_PLAN_2026-10-08.md, changes 1-3).
Four models A-D (congruence kept/broken x independent/permutation selection), J in {1, 4, 16}, and T_q itself,
on 100 fresh primes in each of four ranges.  The C program c/nullmodel does the orbit computation.

Usage (project root; compile first:  gcc -O2 -o c/nullmodel c/nullmodel.c  -- on Windows c/nullmodel.exe, not MSVC):
    python scripts/exp21_nullmodel.py test               # built-in self-test of the C program (must pass)
    python scripts/exp21_nullmodel.py config             # writes data/exp21_config.json (primes, seeds, settings, checksums)
    python scripts/exp21_nullmodel.py pilot WORKERS      # run-time pilot: 2 extra primes per range, J = 16 + T_q, S = 1000;
                                                         # fixes S (target number of starts), the binary checksum,
                                                         # the number of workers and the environment
    python scripts/exp21_nullmodel.py run WORKERS        # main run (same WORKERS and environment as the pilot),
                                                         # appends to data/exp21_results.json (resumable)
    python scripts/exp21_nullmodel.py summary            # pre-registered evaluation -> data/exp21_summary.json
The configuration is written once and never overwritten.  Pilot, run and summary refuse to work if the C source,
this script or (after the pilot) the compiled program differ from the checksums stored in the configuration, or if a
result file contains rows that are not planned, duplicated, or inconsistent with the configuration.
Random choices in the C program are pseudorandom (64-bit hashes); they approximate the ideal model of the plan.
"""
import hashlib, json, math, os, platform, random, subprocess, sys, time
from multiprocessing import Pool

RANGES = [10000, 160000, 2560000, 10240000]
MODELS = ['A', 'B', 'C', 'D']          # A kept/indep, B broken/perm, C kept/perm, D broken/indep
JS = [1, 4, 16]
M_PER_RANGE = 100
S_CANDIDATES = [20000, 10000, 5000, 2000, 1000]   # main-run S = largest whose pilot estimate <= BUDGET_H
S_PILOT = 1000
BUDGET_H = 1.5                                     # 2 h minus a 25 % margin for the variation between q
MASTER = 2110081
BOOT = 2000
BOOTSEED = 21100821
CONFIG = os.path.join('data', 'exp21_config.json')
OUT = os.path.join('data', 'exp21_results.json')
PILOT_OUT = os.path.join('data', 'exp21_pilot.json')
SUMMARY = os.path.join('data', 'exp21_summary.json')
BIN = os.path.join('c', 'nullmodel.exe' if os.name == 'nt' else 'nullmodel')
CSRC = os.path.join('c', 'nullmodel.c')
PYSRC = os.path.join('scripts', 'exp21_nullmodel.py')
EXP19 = os.path.join('data', 'exp19_results_S20000_v2.json')
M64 = (1 << 64) - 1
ERRS = ('overflow', 'undecided', 'violations')

def mix(y, seed):      # splitmix64, identical to the C programs
    z = (y + seed * 0x9E3779B97F4A7C15) & M64
    z ^= z >> 30; z = (z * 0xBF58476D1CE4E5B9) & M64; z ^= z >> 27; z = (z * 0x94D049BB133111EB) & M64
    return z ^ (z >> 31)

def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()

def isprime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0: return False
        i += 2
    return True

def earlier_primes():
    used = set()
    for lo in (2500, 10000, 40000, 160000):           # Exp 16-18 (as in exp19_orbits.py)
        q = lo; c = 0
        while c < 200:
            q += 1
            if isprime(q): used.add(q); c += 1
    if not os.path.exists(EXP19): sys.exit(f'{EXP19} is needed to exclude the Exp 19 primes')
    used |= {r['q'] for r in json.load(open(EXP19))}
    return used

def select_primes():
    used = earlier_primes(); main, pilot = {}, {}
    for lo in RANGES:
        q = int(lo * 1.13); k = 0; mp, pp = [], []
        while len(mp) < M_PER_RANGE or len(pp) < 2:
            q += 1
            if q % 6 in (1, 5) and isprime(q) and q not in used:
                if k % 5 == 0 and len(mp) < M_PER_RANGE: mp.append(q)
                elif k % 5 == 2 and len(pp) < 2: pp.append(q)
                k += 1
        main[lo], pilot[lo] = mp, pp
    return main, pilot, used

def seed_for(model, J, q):
    code = 'TABCD'.index(model) * 32 + J
    return mix(q, MASTER * 64 + code) % 10**15

def maps():
    return [('T', 0)] + [(m, J) for m in MODELS for J in JS]

def total_starts(q):      # odd y < q with 3 not dividing y
    return q // 2 - (q + 3) // 6

def job(a):
    model, J, seed, s, q = a
    t0 = time.time()
    r = subprocess.run([BIN, model, str(J), str(seed), str(s), str(q)], capture_output=True, text=True, check=True).stdout.split()
    if len(r) != 10: raise RuntimeError(f'unexpected output of {BIN}: {r}')
    return {'model': model, 'J': J, 'q': int(r[0]), 'n': int(r[1]), 'mu': float(r[2]), 'lam': float(r[3]), 'rho': float(r[4]),
            'overflow': int(r[5]), 'undecided': int(r[6]), 'violations': int(r[7]), 'nsel': int(r[8]), 'starthash': r[9],
            'seed': seed, 'S': s, 'sec': time.time() - t0}

def load(path):
    return json.load(open(path)) if os.path.exists(path) else []

# ---------------- integrity checks (plan, change 3) ----------------
def load_config(stage):
    if not os.path.exists(CONFIG): sys.exit(f'{CONFIG} missing: run "config" first')
    cfg = json.load(open(CONFIG))
    for path, key in ((CSRC, 'sha256_nullmodel_c'), (PYSRC, 'sha256_exp21_script')):
        if sha(path) != cfg[key]: sys.exit(f'{path} differs from the version bound in {CONFIG} -- abort')
    for k, v in cfg['seeds'].items():
        mj, q = k.split(); m, J = mj[0], int(mj[1:])
        if v != seed_for(m, J, int(q)): sys.exit(f'stored seed {k} disagrees with the seed rule -- abort')
    if stage in ('run', 'summary'):
        if cfg.get('S') is None: sys.exit('run the pilot first: it fixes S')
        if stage == 'run' and sha(BIN) != cfg.get('sha256_binary'): sys.exit(f'{BIN} differs from the program used in the pilot -- abort')
    return cfg

def validate(res, planned, label):
    """planned: dict (model, J, q) -> (seed, S).  Every row must be planned, consistent and unique; per q all maps
    must have used the same start values.  Returns the rows by key.  Any problem stops the program."""
    rows, problems = {}, []
    for r in res:
        key = (r['model'], r['J'], r['q'])
        if key not in planned: problems.append(f'unplanned row {key}'); continue
        if (r['seed'], r['S']) != planned[key]: problems.append(f'row {key}: seed/S {r["seed"], r["S"]} != planned {planned[key]}'); continue
        if key in rows: problems.append(f'duplicate row {key}'); continue
        if r['nsel'] != r['n'] + r['overflow'] + r['undecided']: problems.append(f'row {key}: start counts inconsistent')
        rows[key] = r
    byq = {}
    for (m, J, q), r in rows.items(): byq.setdefault(q, set()).add((r['nsel'], r['starthash']))
    for q, v in byq.items():
        if len(v) > 1: problems.append(f'q = {q}: maps used different start values {sorted(v)}')
        else:
            nsel = next(iter(v))[0]; S = next(r['S'] for (m, J, qq), r in rows.items() if qq == q); tot = total_starts(q)
            if S >= tot:
                if nsel != tot: problems.append(f'q = {q}: {nsel} starts, expected all {tot}')
            elif abs(nsel - S) > 8 * math.sqrt(S * (1 - S / tot)) + 1:
                problems.append(f'q = {q}: {nsel} starts, implausible for target S = {S}')
    if problems:
        print(f'{label}: {len(problems)} integrity problem(s); nothing is changed or evaluated:')
        for p in problems[:20]: print('   ', p)
        sys.exit(1)
    return rows

def run_jobs(jobs, path, workers, label):
    planned = {(m, J, q): (seed, s) for (m, J, seed, s, q) in jobs}
    res = load(path); rows = validate(res, planned, label)
    todo = [j for j in jobs if (j[0], j[1], j[4]) not in rows]
    todo.sort(key=lambda j: -j[4])      # largest q first: better load balance
    print(f'{len(todo)} of {len(jobs)} runs to do'); t0 = time.time()
    with Pool(workers) as p:
        for i, r in enumerate(p.imap_unordered(job, todo), 1):
            res.append(r)
            if i % 20 == 0 or i == len(todo):
                json.dump(res, open(path + '.tmp', 'w')); os.replace(path + '.tmp', path)
                print(f'  {i}/{len(todo)}  {time.time() - t0:7.0f} s', flush=True)
    json.dump(res, open(path + '.tmp', 'w')); os.replace(path + '.tmp', path)
    validate(res, planned, label)
    return res

def main_jobs(cfg):
    return [(m, J, cfg['seeds'][f'{m}{J} {q}'], cfg['S'], q) for lo in RANGES for q in cfg['primes'][str(lo)] for (m, J) in maps()]

# ---------------- evaluation (pre-registered: plan section 5 as changed by changes 1 and 3) ----------------
def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p; f = math.floor(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)

def summary():
    cfg = load_config('summary'); jobs = main_jobs(cfg)
    rows = validate(load(OUT), {(m, J, q): (seed, s) for (m, J, seed, s, q) in jobs}, OUT)
    allmaps = maps(); primes = {int(k): v for k, v in cfg['primes'].items()}
    missing = [(m, J, q) for (m, J, seed, s, q) in jobs if (m, J, q) not in rows]
    if missing: sys.exit(f'{len(missing)} runs missing, e.g. {missing[:3]} -- evaluation needs the complete main run')
    X = {k: r['rho'] / math.sqrt(r['q']) for k, r in rows.items()}
    err = {mj: {e: sum(rows[(mj[0], mj[1], q)][e] for lo in RANGES for q in primes[lo]) for e in ERRS} for mj in allmaps}
    valid = {mj: not any(err[mj].values()) for mj in allmaps}
    lo0, hi0 = RANGES[0], RANGES[-1]
    def stats(idx):
        return {mj: {lo: sum(X[(mj[0], mj[1], q)] for q in idx[lo]) / len(idx[lo]) for lo in RANGES} for mj in allmaps}
    T_ok = valid[('T', 0)]
    # Only quantities whose inputs are all valid are computed (no ratio with an invalid reference; plan, change 4).
    prim_ok = {(m, J): T_ok and valid[(m, J)] for m in MODELS for J in JS}
    cont_ok = {(kind, J): valid[(kp, J)] and valid[(br, J)] for kind, (kp, br) in (('Kinj', ('C', 'B')), ('Kmer', ('A', 'D'))) for J in JS}
    def derived(mean):
        d = {}
        if T_ok: d['GT'] = mean[('T', 0)][hi0] - mean[('T', 0)][lo0]
        for m in MODELS:
            for J in JS:
                if not prim_ok[(m, J)]: continue
                mm = mean[(m, J)]; G = mm[hi0] - mm[lo0]
                for lo in RANGES: d[f'R {m}{J} {lo}'] = mm[lo] / mean[('T', 0)][lo]
                d[f'G {m}{J}'] = G; d[f'c50 {m}{J}'] = G - 0.5 * d['GT']; d[f'c25 {m}{J}'] = G - 0.25 * d['GT']
        for J in JS:
            for lo in RANGES:
                if cont_ok[('Kinj', J)]: d[f'Kinj {J} {lo}'] = mean[('C', J)][lo] - mean[('B', J)][lo]
                if cont_ok[('Kmer', J)]: d[f'Kmer {J} {lo}'] = mean[('A', J)][lo] - mean[('D', J)][lo]
        return d
    point = derived(stats(primes))
    rng = random.Random(BOOTSEED); boots = []
    for _ in range(BOOT):
        idx = {lo: [rng.choice(primes[lo]) for _ in primes[lo]] for lo in RANGES}   # paired: all maps per drawn q
        boots.append(derived(stats(idx)))
    ci = {k: (pct([b[k] for b in boots], 0.025), pct([b[k] for b in boots], 0.975)) for k in point}
    out = {'point': point, 'ci95': ci, 'errors': {f'{m}{J}': err[(m, J)] for (m, J) in allmaps},
           'classification': {}, 'contrast': {}, 'q_spans': {str(lo): [min(primes[lo]), max(primes[lo])] for lo in RANGES}}
    print('q spans: ' + ', '.join(f'{lo}: {a}..{b}' for lo, (a, b) in out['q_spans'].items()))
    if not T_ok:
        print(f'REFERENCE T_q NOT EVALUABLE {err[("T", 0)]}: no classification that depends on T_q')
        gt_state = 'not evaluable'
    elif ci['GT'][0] > 0: gt_state = 'positive'
    elif ci['GT'][1] < 0: gt_state = 'negative'
    else: gt_state = 'contains 0'
    out['GT_state'] = gt_state
    if T_ok:
        print(f"T_q: G_T = {point['GT']:.3f}  CI [{ci['GT'][0]:.3f}, {ci['GT'][1]:.3f}]  -> {gt_state}" +
              ('' if gt_state == 'positive' else ': growth criterion unclear, "reproduces" impossible'))
    print(f"\n{'M/J':5s} " + ' '.join(f'{"R " + str(lo):>22s}' for lo in RANGES) + f"   {'G_M-0.5G_T':>22s} {'G_M-0.25G_T':>22s}  class")
    for m in MODELS:
        for J in JS:
            key = f'{m}{J}'
            if not T_ok: cls = 'not evaluable (reference T_q invalid)'
            elif not valid[(m, J)]: cls = f'not evaluable {err[(m, J)]}'
            else:
                Rci = [ci[f'R {key} {lo}'] for lo in RANGES]; gt = gt_state == 'positive'
                rep = gt and all(0.85 <= l and h <= 1.15 for l, h in Rci) and ci[f'c50 {key}'][0] >= 0
                nrep = sum(1 for l, h in Rci if h < 0.70 or l > 1.30) >= 2 or (gt and ci[f'c25 {key}'][1] <= 0)
                cls = 'reproduces' if rep else ('does not reproduce' if nrep else 'unclear')
            out['classification'][key] = cls
            if prim_ok[(m, J)]:
                line = f'{key:5s} ' + ' '.join(f"{point[f'R {key} {lo}']:6.3f} [{ci[f'R {key} {lo}'][0]:5.3f},{ci[f'R {key} {lo}'][1]:5.3f}]" for lo in RANGES)
                line += f"   {point[f'c50 {key}']:6.2f} [{ci[f'c50 {key}'][0]:6.2f},{ci[f'c50 {key}'][1]:6.2f}]"
                line += f" {point[f'c25 {key}']:6.2f} [{ci[f'c25 {key}'][0]:6.2f},{ci[f'c25 {key}'][1]:6.2f}]  {cls}"
            else:
                line = f'{key:5s} (no ratios computed)  {cls}'
            print(line)
    print('\nCongruence contrasts (secondary): K_inj = C - B, K_mer = A - D, in rho/sqrt(q)')
    for kind in ('Kinj', 'Kmer'):
        for J in JS:
            if not cont_ok[(kind, J)]:
                c = 'not evaluable'; print(f'{kind} J={J:2d} (not computed)  {c}')
            else:
                cis = [ci[f'{kind} {J} {lo}'] for lo in RANGES]
                if all(l > 0 for l, h in cis): c = 'kept'
                elif sum(1 for l, h in cis if h < 0) >= 2: c = 'reversed'
                else: c = 'unclear'
                print(f'{kind} J={J:2d} ' + ' '.join(f"{point[f'{kind} {J} {lo}']:6.2f} [{l:6.2f},{h:6.2f}]" for lo, (l, h) in zip(RANGES, cis)) + f'  {c}')
            out['contrast'][f'{kind} J={J}'] = c
    print('\nDescriptive: range means of rho/sqrt(q); B and D split by q mod 6')
    for (m, J) in allmaps:
        line = f'{m}{J:<3d} ' + ' '.join(f'{sum(X[(m, J, q)] for q in primes[lo]) / len(primes[lo]):7.2f}' for lo in RANGES)
        if m in 'BD':
            for rr in (1, 5):
                line += f'   q%6={rr}: ' + ' '.join(f'{st:6.2f}' for st in
                    [(lambda v: sum(v) / len(v) if v else float("nan"))([X[(m, J, q)] for q in primes[lo] if q % 6 == rr]) for lo in RANGES])
        if not valid[(m, J)]: line += f'   ERRORS {err[(m, J)]}'
        print(line)
    print('  (randomised map of Exp 16/19 for comparison: about 3.3-4.0; descriptive only, no criterion)')
    json.dump(out, open(SUMMARY, 'w'), indent=1); print(f'\nwritten {SUMMARY}')

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'test':
        sys.exit(subprocess.run([BIN, 'test']).returncode)
    if cmd == 'config':
        if os.path.exists(CONFIG): sys.exit(f'{CONFIG} exists; it is not overwritten')
        os.makedirs('data', exist_ok=True)
        main_p, pilot_p, used = select_primes()
        cfg = {'experiment': 21, 'plan': 'NULLMODEL_PLAN_2026-10-08.md (changes 1-3, 8 Oct 2026)', 'ranges': RANGES, 'models': MODELS,
               'J': JS, 'S': None, 'S_meaning': 'target number of start values per q (hash selection; the actual number varies)',
               'S_candidates': S_CANDIDATES, 'S_pilot': S_PILOT, 'budget_hours': BUDGET_H, 'master_seed': MASTER,
               'bootstrap': BOOT, 'bootstrap_seed': BOOTSEED, 'maxsteps_per_orbit': 10**8, 'overflow_if_value_at_least': '2^120',
               'primes': {str(k): v for k, v in main_p.items()}, 'pilot_primes': {str(k): v for k, v in pilot_p.items()},
               'excluded_earlier_primes': len(used), 'sha256_exp19_input': sha(EXP19),
               'sha256_nullmodel_c': sha(CSRC), 'sha256_exp21_script': sha(PYSRC), 'sha256_binary': None,
               'seeds': {f'{m}{J} {q}': seed_for(m, J, q) for lo in RANGES for q in main_p[lo] for (m, J) in maps()},
               'created': time.strftime('%Y-%m-%d %H:%M:%S')}
        json.dump(cfg, open(CONFIG, 'w'), indent=1)
        print(f'written {CONFIG}: ' + ', '.join(f'{lo}: {v[0]}..{v[-1]}' for lo, v in main_p.items())); return
    if cmd in ('pilot', 'run'):
        workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
        cfg = load_config(cmd)
        if subprocess.run([BIN, 'test'], capture_output=True).returncode != 0: sys.exit('self-test failed -- abort')
        if cmd == 'pilot':
            if cfg.get('S') is not None: sys.exit(f'S already fixed in {CONFIG}: {cfg["S"]} (pilot not repeated)')
            jobs = [(m, J, seed_for(m, J, q), S_PILOT, q) for lo in RANGES for q in cfg['pilot_primes'][str(lo)]
                    for (m, J) in [('T', 0)] + [(m, 16) for m in MODELS]]
            t0 = time.time(); res = run_jobs(jobs, PILOT_OUT, workers, PILOT_OUT); wall = time.time() - t0
            print(f'\nwall time {wall:.0f} s for {len(jobs)} runs')
            bad = [(r['model'], r['J'], r['q'], {e: r[e] for e in ERRS}) for r in res if any(r[e] for e in ERRS)]
            est = {s: 0.0 for s in S_CANDIDATES}
            for lo in RANGES:
                for m in ['T'] + MODELS:
                    rs = [r for r in res if r['model'] == m and r['q'] in cfg['pilot_primes'][str(lo)]]
                    t = sum(r['sec'] for r in rs) / len(rs)
                    print(f'  range {lo:9d} {m}: {t:7.2f} s per run (S = {S_PILOT})')
                    for s in S_CANDIDATES:
                        f = sum(min(s, total_starts(r['q'])) / r['nsel'] for r in rs) / len(rs)    # time ~ number of starts
                        est[s] += t * f * M_PER_RANGE * (1 if m == 'T' else len(JS))
            for s in S_CANDIDATES: print(f'  S = {s:6d}: estimate {est[s] / workers / 3600:6.2f} h on {workers} workers (J = 16 time used for all J)')
            if bad:
                print(f'PILOT ERRORS (overflow/undecided/violations) in {len(bad)} runs: {bad[:5]}')
                print('S is NOT fixed; the main run stays blocked (plan, change 3). Report this.'); sys.exit(1)
            ok = [s for s in S_CANDIDATES if est[s] / workers / 3600 <= BUDGET_H]
            if not ok: print('no candidate S fits the budget -> abort Experiment 21 (plan, section 7)'); sys.exit(1)
            cfg['S'] = max(ok); cfg['sha256_binary'] = sha(BIN); cfg['workers'] = workers
            cfg['environment'] = {'platform': platform.platform(), 'processor': platform.processor() or platform.machine(),
                                  'cpu_count': os.cpu_count(), 'python': platform.python_version()}
            cfg['S_fixed'] = time.strftime('%Y-%m-%d %H:%M:%S') + f' by pilot on {workers} workers, estimate {est[cfg["S"]] / workers / 3600:.2f} h'
            json.dump(cfg, open(CONFIG, 'w'), indent=1)
            print(f'S = {cfg["S"]} written to {CONFIG}; record it as a dated entry in the change log of the plan')
            return
        if workers != cfg['workers']: sys.exit(f'the pilot fixed {cfg["workers"]} workers; run with the same number')
        env = (platform.platform(), os.cpu_count())
        if env != (cfg['environment']['platform'], cfg['environment']['cpu_count']):
            sys.exit(f'environment {env} differs from the pilot environment {cfg["environment"]} -- abort')
        run_jobs(main_jobs(cfg), OUT, workers, OUT); return
    if cmd == 'summary':
        summary(); return
    print(__doc__)

if __name__ == '__main__':
    main()
