"""
EXPERIMENT 12 -- targeted windows that make the census provably complete up to a given length.
Belaga (2003): a T_q-cycle of length L with k odd members has minimum <= q / (2^(L/k) - 3) =: B(L,k) q.
The census of Experiment 8 (window 300 q) therefore contains every cycle with B(L,k) <= 300.  A cycle of length
L <= LMAX can be missing only if q | 2^L - 3^k for a pair with B(L,k) > 300.  For each such q the search is
repeated with the window W(q) = max of those B(L,k).  Together with Experiment 8 the result is the complete
list of cycles of T_q (gcd(min,q)=1) of length <= LMAX, for QMIN <= q <= QMAX, provided "open" is 0.
Usage (from the scripts folder):  python exp12_targeted_window.py QMIN QMAX LMAX WORKERS
"""
import json, sys, os, time
from fractions import Fraction
from mpmath import mp, mpf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp8_3xq_complete import work
mp.dps = 60

def windows(QMIN, QMAX, LMAX, base=300):
    W = {}; pairs = []
    for L in range(2, LMAX + 1):
        for k in range(1, L):
            D = 2**L - 3**k
            if D <= 0: break
            B = 1 / (mpf(2)**(mpf(L) / k) - 3)
            if B <= base: continue
            w = int(B) + 1; pairs.append((L, k, w))
            for q in range(max(QMIN, 5), QMAX + 1):
                if q % 2 and q % 3 and D % q == 0 and W.get(q, 0) < w: W[q] = w
    return W, pairs

def main():
    QMIN, QMAX, LMAX, WORKERS = (int(x) for x in sys.argv[1:5])
    OUT = f"exp12_results_{QMIN}_{QMAX}_L{LMAX}.json"
    W, pairs = windows(QMIN, QMAX, LMAX)
    todo = sorted(W.items(), key=lambda t: t[0] * t[1])
    print(f"{len(pairs)} pairs with B > 300, {len(todo)} values of q, total work {sum(q*w for q,w in todo):.3e} start values", flush=True)
    res = {"qmin": QMIN, "qmax": QMAX, "lmax": LMAX, "pairs": pairs, "windows": W, "cycles": [], "open": 0, "done": 0}
    t0 = time.time()
    from multiprocessing import Pool
    with Pool(WORKERS) as pool:
        for q, recs, st in pool.imap_unordered(work, todo, chunksize=1):
            res["cycles"] += recs; res["open"] += st["open"]; res["done"] += 1
            new = [r for r in recs if r["min"] > 300 * q]
            print(f"q={q} window={W[q]} cycles={len(recs)} beyond 300q: {[(r['min'], r['L'], r['k']) for r in new]} open={st['open']} [{(time.time()-t0)/60:.1f} min]", flush=True)
            json.dump(res, open(OUT, "w"))
    print("finished", OUT, "open =", res["open"])

if __name__ == "__main__":
    main()
