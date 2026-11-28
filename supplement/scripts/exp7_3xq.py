"""
EXPERIMENT 7 -- Cycles of the 3x+q maps (tests the entropy bound far beyond L = 58)
====================================================================================
Background. For a parity sequence omega with x = beta_omega/Delta = n/q in lowest terms,
n lies on a cycle of   T_q(x) = x/2 (x even), (3x+q)/2 (x odd),   and
    gcd(beta_omega, Delta) = Delta / q.
So "large gcd" means "cycle of a 3x+q map with small q". The entropy-bound conjecture says:
a cycle of T_q (elements coprime to q) of length L with k odd elements has
    excess := ln(Delta_{L,k}) - ln(q) - ln(binom(L,k))  <=  o(L),
in other words cycles of 3x+q are short: roughly L <= 29 * ln q.

This script finds, for every q <= QMAX coprime to 6, all cycles of T_q whose minimum is
at most XFACTOR * q, and records (q, minimum, L, k, excess). The result is a sample of rational
cycles, not a test of the asymptotic statement: without an explicit error term, a single cycle
with positive excess neither contradicts nor confirms an o(L) bound.

Usage (Windows PowerShell):
    python exp7_3xq.py                  # default QMAX = 30000, XFACTOR = 300, 8 worker processes
    python exp7_3xq.py 30000 300 6      # QMAX XFACTOR WORKERS
Results: exp7_results.json (saved every 100 values of q; restarts resume).
Memory: well below 1 GB per worker. Runtime grows like XFACTOR * QMAX^2 / WORKERS.
"""
import json, math, os, sys, time
import numpy as np

OUT = "exp7_results.json"
GAMMA = math.log(2) / math.log(3)
MAXSTEPS = 100000
LIMIT = np.int64(2**60)

def cycles_for_q(q, xmax, batch=2_000_000):
    """All cycles of T_q with minimum n <= xmax, gcd(n, q) = 1. Returns (list of (n, L, k), unresolved)."""
    found = []; unresolved = 0
    for lo in range(1, xmax + 1, 2 * batch):
        s = np.arange(lo, min(lo + 2 * batch, xmax + 1), 2, dtype=np.int64)       # odd starts
        s = s[np.gcd(s, q) == 1]
        x = s.copy(); steps = np.zeros(len(s), dtype=np.int32); odd = np.zeros(len(s), dtype=np.int32)
        start = s
        for _ in range(MAXSTEPS):
            if len(x) == 0: break
            isodd = (x & 1) == 1
            x = np.where(isodd, (3 * x + q) >> 1, x >> 1)
            steps += 1; odd += isodd
            closed = x == start
            if closed.any():
                for n, L, k in zip(start[closed], steps[closed], odd[closed]):
                    found.append((int(n), int(L), int(k)))
            over = x > LIMIT
            unresolved += int(over.sum())
            keep = (x > start) & ~over                 # x < start: joins an orbit with a smaller minimum
            if not keep.all():
                x = x[keep]; start = start[keep]; steps = steps[keep]; odd = odd[keep]
        unresolved += len(x)
    return found, unresolved

def describe(q, n, L, k):
    D = 2**L - 3**k
    assert D > 0 and D % q == 0, (q, n, L, k)           # q must divide Delta_{L,k}
    return {"q": q, "min": n, "L": L, "k": k, "main": k == int(L * GAMMA),
            "excess": math.log(D) - math.log(q) - math.log(math.comb(L, k)),
            "deficit": math.log(D) - math.log(math.comb(L, k))}

def self_test():
    # known cycles of 3x+5 (shortcut map): minima 1, 19, 23, 187, 347; the last two have L = 27, k = 17
    f, u = cycles_for_q(5, 5000)
    assert sorted(n for n, _, _ in f) == [1, 19, 23, 187, 347], f
    assert {(n, L, k) for n, L, k in f if n in (187, 347)} == {(187, 27, 17), (347, 27, 17)}
    # 3x+1: only the trivial cycle below 10^6
    f, u = cycles_for_q(1, 10**6)
    assert f == [(1, 2, 1)] and u == 0
    print("self-test passed (3x+5 cycles 1, 19, 23, 187, 347 and the trivial 3x+1 cycle reproduced)")

def work(args):
    q, xf = args
    f, u = cycles_for_q(q, xf * q)
    return q, [describe(q, n, L, k) for n, L, k in f], u

def main():
    QMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 30000
    XF = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    self_test()
    res = json.load(open(OUT)) if os.path.exists(OUT) else {"xfactor": XF, "done_q": [], "cycles": [], "unresolved": 0}
    assert res["xfactor"] == XF, "exp7_results.json was produced with a different XFACTOR; move it away first"
    done = set(res["done_q"])
    todo = [(q, XF) for q in range(1, QMAX + 1) if q % 2 and q % 3 and q not in done]
    print(f"{len(todo)} values of q to do, {WORKERS} worker processes", flush=True)
    t0 = time.time(); since_save = 0; best = None
    from multiprocessing import Pool
    with Pool(WORKERS) as pool:
        for q, recs, u in pool.imap(work, todo, chunksize=1):
            res["cycles"] += recs; res["unresolved"] += u; res["done_q"].append(q); since_save += 1
            for r in recs:
                if r["main"] and r["L"] >= 60 and (best is None or r["excess"] > best["excess"]):
                    best = r
                    print(f"   new record (k = floor(L*gamma), L >= 60): q={r['q']} L={r['L']} k={r['k']} "
                          f"min={r['min']} excess={r['excess']:+.2f}", flush=True)
            if since_save >= 100:
                json.dump(res, open(OUT, "w")); since_save = 0
                longest = max(res["cycles"], key=lambda r: r["L"])
                print(f"q <= {q:6} done  cycles so far: {len(res['cycles']):6}  longest L = {longest['L']}  "
                      f"[{(time.time()-t0)/60:.0f} min]", flush=True)
    json.dump(res, open(OUT, "w"))
    print("finished; results in", OUT)

if __name__ == "__main__":
    main()
