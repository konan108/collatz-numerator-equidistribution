"""
EXPERIMENT 9 -- Is the spectral gap of Theorem thm:fixed_d uniform?
===================================================================
M_z = U_0 + z U_1 on functions on Z/d, U_0: x -> x/2, U_1: x -> (3x+1)/2.
kappa(d, r) = max over |z| = r of (spectral radius of M_z on sum-zero functions) / (1 + r).
The theorem needs kappa < 1; a uniform bound sup_d kappa < 1 (for r in an interval around
r_gamma = gamma/(1-gamma) = 1.7095) would give equidistribution for moduli up to exp(cL).

Computed here (floating point, grid of NTHETA angles -> lower bounds for the maximum, not certified):
  * all primes p <= PSMALL at three radii 0.9 r_gamma, r_gamma, 1.1 r_gamma,
  * every STEP-th prime between PSMALL and PMAX at r_gamma,
  * composite moduli coprime to 6 up to CMAX (prime powers and products) at r_gamma.
Usage:  python exp9_spectral_gap.py            # PSMALL=600 PMAX=3000 STEP=8 CMAX=700 WORKERS=4
        python exp9_spectral_gap.py 600 3000 8 700 4
Results: exp9_results.json (saved continuously; a restart resumes). Memory: < 1 GB per worker.
Runtime: the largest primes need a few minutes each; in total a few hours.
"""
import json, math, os, sys, time
import numpy as np

GAMMA = math.log(2) / math.log(3); RG = GAMMA / (1 - GAMMA)
OUT = "exp9_results.json"; NTHETA = 32

def kappa(d, r, ntheta=NTHETA):
    inv2 = pow(2, -1, d); x = np.arange(d)
    a = (x * inv2) % d; b = ((3 * x + 1) * inv2) % d
    P0 = np.zeros((d, d)); P0[x, a] = 1
    P1 = np.zeros((d, d)); P1[x, b] = 1
    J = np.ones((d, d)) / d
    best = 0.0; arg = 0.0
    for t in np.linspace(0, math.pi, ntheta + 1):
        z = r * np.exp(1j * t)
        m = np.abs(np.linalg.eigvals(P0 + z * P1 - (1 + z) * J)).max()
        if m > best: best, arg = float(m), float(t)
    return best / (1 + r), arg

def group_order(d):
    H = set(); todo = [1]
    while todo:
        y = todo.pop()
        if y not in H: H.add(y); todo += [2 * y % d, 3 * y % d]
    return len(H)

def is_prime(n):
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True

def work(job):
    d, r, tag = job
    os.environ["OMP_NUM_THREADS"] = "2"
    k_, t_ = kappa(d, r)
    return {"d": d, "r_over_rgamma": round(r / RG, 3), "kind": tag, "kappa": k_, "theta": t_, "h": group_order(d)}

def self_test():
    k5, _ = kappa(5, RG, 48); k7, _ = kappa(7, RG, 48)
    assert abs(k5 - 0.8359) < 2e-4 and abs(k7 - 0.7166) < 2e-4, (k5, k7)
    print("self-test passed (kappa_5 = 0.8359, kappa_7 = 0.7166)", flush=True)

def main():
    PSMALL = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    PMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    CMAX = int(sys.argv[4]) if len(sys.argv) > 4 else 700
    WORKERS = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    self_test()
    primes = [p for p in range(5, PMAX + 1) if is_prime(p)]
    jobs = []
    for p in primes:
        if p <= PSMALL:
            jobs += [(p, RG, "prime"), (p, 0.9 * RG, "prime"), (p, 1.1 * RG, "prime")]
    jobs += [(d, RG, "composite") for d in range(25, CMAX + 1) if math.gcd(d, 6) == 1 and not is_prime(d)]
    big = [p for p in primes if p > PSMALL]
    jobs += [(p, RG, "prime") for p in big[::STEP]]
    res = json.load(open(OUT)) if os.path.exists(OUT) else []
    done = {(x["d"], x["r_over_rgamma"]) for x in res}
    jobs = [j for j in jobs if (j[0], round(j[1] / RG, 3)) not in done]
    jobs.sort(key=lambda j: j[0])
    print(f"{len(jobs)} computations to do, {WORKERS} worker processes", flush=True)
    t0 = time.time(); worst = max((x["kappa"] for x in res), default=0)
    from multiprocessing import Pool
    with Pool(WORKERS) as pool:
        for i, x in enumerate(pool.imap(work, jobs, chunksize=1)):
            res.append(x)
            if x["kappa"] > worst and x["d"] > 5:
                worst = x["kappa"]; print(f"   new maximum (d > 5): d={x['d']} ({x['kind']}) r/r_gamma={x['r_over_rgamma']} kappa={worst:.4f}", flush=True)
            if i % 20 == 0:
                json.dump(res, open(OUT, "w"))
                print(f"d = {x['d']:5}  kappa = {x['kappa']:.4f}  [{i+1}/{len(jobs)}, {(time.time()-t0)/60:.0f} min]", flush=True)
    json.dump(res, open(OUT, "w")); print("finished; results in", OUT)

if __name__ == "__main__":
    main()
