"""Runs the independent C census (c/census) in parallel and compares it with Experiments 8 + 12.
Compile first:  gcc -O2 -o c/census c/census.c -lm      (on Windows: c/census.exe; gcc needed, not MSVC)
Usage (project root):
    python scripts/run_census.py selftest            # q < 400, a few seconds, must report 0 differences
    python scripts/run_census.py run 20000 59999 6   # QLO QHI WORKERS  (LMAX = 1000)
Output: data/census_c_<QLO>_<QHI>.txt (all workers concatenated) and the comparison on screen.
Restart: finished workers are skipped (one file per worker in data/census_parts/)."""
import os, subprocess, sys, time
BIN = os.path.join('c', 'census.exe' if os.name == 'nt' else 'census')
def run(qlo, qhi, nw, lmax=1000):
    os.makedirs('data/census_parts', exist_ok=True)
    # An even worker count admits exactly nw residues prime to 6 modulo 3*nw.
    # q % 6 would leave four of six workers empty.
    modulus = 3 * nw if nw % 2 == 0 else nw
    residues = [r for r in range(modulus) if r % 2 and r % 3] if nw % 2 == 0 else list(range(nw))
    parts = [f'data/census_parts/c_{qlo}_{qhi}_L{lmax}_mod{modulus}_{r}.txt' for r in residues]
    print(f'partition: {nw} workers, modulus {modulus}, residues {residues}', flush=True)
    procs = []
    for w, p in zip(residues, parts):
        if os.path.exists(p + '.done'): continue
        procs.append((subprocess.Popen([BIN, str(qlo), str(qhi), str(lmax), str(modulus), str(w)], stdout=open(p, 'w')), p))
    t0 = time.time()
    while procs:
        time.sleep(30)
        left = []
        for pr, p in procs:
            if pr.poll() is None: left.append((pr, p))
            elif pr.returncode == 0: open(p + '.done', 'w').close()
            else: sys.exit(f'worker failed: {p}')
        procs = left
        done = sum(1 for p in parts for l in open(p) if l.startswith('Q'))
        print(f'{done} values of q finished  [{(time.time()-t0)/60:.1f} min]', flush=True)
    out = f'data/census_c_{qlo}_{qhi}.txt'
    with open(out, 'w') as f:
        for p in parts: f.write(open(p).read())
    r = subprocess.run([sys.executable, 'scripts/compare_census.py', out, str(lmax), str(qlo), str(qhi)])
    if r.returncode != 0: sys.exit('comparison FAILED')
if __name__ == '__main__':
    if not os.path.exists(BIN): sys.exit('compile first:  gcc -O2 -o c/census c/census.c -lm')
    if sys.argv[1] == 'selftest': run(1, 400, 2)
    else: run(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
