"""
EXPERIMENT 8 -- Complete census of the cycles of the 3x+q maps in a window
==========================================================================
T_q(y) = y/2 (y even), (3y+q)/2 (y odd), q coprime to 6.
For every q in [QMIN, QMAX] this script finds ALL cycles of T_q whose minimum n satisfies
n <= XFACTOR * q and gcd(n, q) = 1.  Unlike Experiment 7 it leaves no start value undecided
without saying so: start values whose orbit leaves the 64-bit range or runs long are re-examined
with exact big-integer arithmetic and cycle detection (Brent), and classified as
   joined   -- the orbit drops below the start value (so the start is not a cycle minimum),
   foreign  -- the orbit enters a cycle that does not contain the start value,
   open     -- undecided after BIGSTEPS exact steps (reported per q; expected to be 0).
The census for a given q is complete in the window if and only if its "open" count is 0.

Usage (Windows PowerShell):
    python exp8_3xq_complete.py 1 30000          # QMIN QMAX  (XFACTOR = 300, 8 workers)
    python exp8_3xq_complete.py 30001 60000 300 8
Results: exp8_results_<QMIN>_<QMAX>.json, saved every 100 values of q; a restart resumes.
Runtime grows like XFACTOR * (QMAX^2 - QMIN^2) / WORKERS; 1..30000 takes about as long as Experiment 7.
"""
import json, math, os, sys, time
import numpy as np

FASTSTEPS = 20000            # vectorised 64-bit pass
LIMIT = np.int64(2**60)
BIGSTEPS = 5_000_000         # exact pass per remaining start value

def fast_pass(q, xmax, batch=2_000_000):
    """Returns (cycles [(n, L, k)], leftover start values that need the exact pass)."""
    found = []; left = []
    for lo in range(1, xmax + 1, 2 * batch):
        s = np.arange(lo, min(lo + 2 * batch, xmax + 1), 2, dtype=np.int64)
        s = s[np.gcd(s, q) == 1]
        x = s.copy(); steps = np.zeros(len(s), dtype=np.int32); odd = np.zeros(len(s), dtype=np.int32)
        start = s
        for _ in range(FASTSTEPS):
            if len(x) == 0: break
            isodd = (x & 1) == 1
            x = np.where(isodd, (3 * x + q) >> 1, x >> 1)
            steps += 1; odd += isodd
            closed = x == start
            if closed.any():
                for n, L, k in zip(start[closed], steps[closed], odd[closed]):
                    found.append((int(n), int(L), int(k)))
            over = x > LIMIT
            if over.any(): left.extend(int(v) for v in start[over])
            keep = (x > start) & ~over
            if not keep.all():
                x = x[keep]; start = start[keep]; steps = steps[keep]; odd = odd[keep]
        left.extend(int(v) for v in start)
    return found, left

def exact_pass(q, n):
    """Exact orbit of n under T_q. Returns ('joined',), ('cycle', L, k), ('foreign', min of that cycle) or ('open',)."""
    x = n; L = k = 0
    power = lam = 1; tortoise = n
    while L < BIGSTEPS:
        if x & 1: x = (3 * x + q) >> 1; k += 1
        else: x >>= 1
        L += 1
        if x == n: return ("cycle", L, k)
        if x < n: return ("joined",)
        if x == tortoise:                       # Brent: a cycle not containing n
            m = x; y = x
            while True:
                y = (3 * y + q) >> 1 if y & 1 else y >> 1
                if y == x: break
                if y < m: m = y
            return ("foreign", m)
        if lam == power: tortoise = x; power *= 2; lam = 0
        lam += 1
    return ("open",)

def describe(q, n, L, k):
    D = 2**L - 3**k
    assert D > 0 and D % q == 0, (q, n, L, k)
    return {"q": q, "min": n, "L": L, "k": k,
            "main": 3**k < 2**L < 3**(k + 1),                       # k = floor(L log_3 2), exact
            "unif": 100 * k >= 62 * L,                              # 0.62 <= k/L (< gamma since D > 0)
            "excess": math.log(D) - math.log(q) - math.log(math.comb(L, k))}

def work(args):
    q, xf = args; xmax = xf * q
    found, left = fast_pass(q, xmax)
    stat = {"joined": 0, "foreign_in": 0, "foreign_out": 0, "open": 0, "late_cycles": 0}
    mins = {n for n, _, _ in found}; foreign = set()
    for n in left:
        r = exact_pass(q, n)
        if r[0] == "joined": stat["joined"] += 1
        elif r[0] == "cycle":
            if n not in mins: found.append((n, r[1], r[2])); mins.add(n); stat["late_cycles"] += 1
        elif r[0] == "foreign":
            foreign.add(r[1])
            stat["foreign_in" if r[1] <= xmax else "foreign_out"] += 1
        else: stat["open"] += 1
    # a foreign cycle whose minimum lies in the window must have been found from its own minimum
    for m in foreign:
        if m <= xmax and math.gcd(m, q) == 1 and m not in mins:
            r = exact_pass(q, m)
            if r[0] == "cycle": found.append((m, r[1], r[2])); mins.add(m); stat["late_cycles"] += 1
            else: stat["open"] += 1
    return q, [describe(q, n, L, k) for n, L, k in sorted(found)], stat

def self_test():
    q, recs, st = work((5, 1000))
    assert sorted(r["min"] for r in recs) == [1, 19, 23, 187, 347], recs
    assert {(r["min"], r["L"], r["k"]) for r in recs if r["min"] in (187, 347)} == {(187, 27, 17), (347, 27, 17)}
    q, recs, st = work((1, 200000))
    assert [(r["min"], r["L"], r["k"]) for r in recs] == [(1, 2, 1)] and st["open"] == 0
    assert exact_pass(5, 9) == ("joined",) and exact_pass(5, 1) == ("cycle", 3, 1)   # 9 -> 16 -> 8;  1 -> 4 -> 2 -> 1
    assert exact_pass(5, 3) == ("foreign", 19)                                   # 3 -> 7 -> 13 -> 22 -> 11 -> 19 -> ... -> 19
    print("self-test passed", flush=True)

def main():
    QMIN = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    QMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 30000
    XF = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    WORKERS = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    OUT = f"exp8_results_{QMIN}_{QMAX}.json"
    self_test()
    res = json.load(open(OUT)) if os.path.exists(OUT) else \
        {"xfactor": XF, "qmin": QMIN, "qmax": QMAX, "done_q": [], "cycles": [], "open_q": [],
         "stats": {"joined": 0, "foreign_in": 0, "foreign_out": 0, "open": 0, "late_cycles": 0}}
    assert res["xfactor"] == XF
    done = set(res["done_q"])
    todo = [(q, XF) for q in range(QMIN, QMAX + 1) if q % 2 and q % 3 and q not in done]
    print(f"{len(todo)} values of q to do, {WORKERS} worker processes", flush=True)
    t0 = time.time(); since = 0; best = -1e9
    from multiprocessing import Pool
    with Pool(WORKERS) as pool:
        for q, recs, st in pool.imap(work, todo, chunksize=1):
            res["cycles"] += recs; res["done_q"].append(q); since += 1
            for key in st: res["stats"][key] += st[key]
            if st["open"]: res["open_q"].append(q)
            for r in recs:
                if (r["main"] or r["unif"]) and r["L"] >= 60 and r["excess"] > best:
                    best = r["excess"]
                    print(f"   record in the conjecture range: q={r['q']} L={r['L']} k={r['k']} excess={r['excess']:+.2f}", flush=True)
            if since >= 100:
                json.dump(res, open(OUT, "w")); since = 0
                rel = [r for r in res["cycles"] if r["main"] or r["unif"]]
                print(f"q <= {q:6}  cycles {len(res['cycles']):7}  in range {len(rel):6}  "
                      f"longest in range L = {max((r['L'] for r in rel), default=0)}  open = {res['stats']['open']}  "
                      f"[{(time.time()-t0)/60:.0f} min]", flush=True)
    json.dump(res, open(OUT, "w"))
    print("finished:", OUT, "| complete in the window:", res["stats"]["open"] == 0, "| stats:", res["stats"])

if __name__ == "__main__":
    main()
