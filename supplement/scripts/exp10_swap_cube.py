"""
EXPERIMENT 10 -- Swap cubes: how many of the labels u_j = 3^a 2^s are "independent" modulo p?
==========================================================================================
For a parity sequence omega with pairs "10" at positions s_1 < ... < s_m, swapping any subset E of
these pairs changes the numerator by the subset sum of the labels u_j = 3^{a_j} 2^{s_j}
(a_j = number of ones to the right of the pair).  A set R of labels is DISSOCIATED modulo p if all
2^|R| subset sums are distinct modulo p; then at most one of the 2^|R| sequences of that cube has
p | beta.  Trivially |R| <= log2(p).  Question: is the largest dissociated set close to
min(m, log2 p), as it would be for random residues?

For each (L, k = floor(L log_3 2)), each prime p | 2^L - 3^k that the factorisation finds, and
WORDS random sequences, the script computes
   g_real  = size of a greedy dissociated subset of the real labels (best of 3 orders),
   g_ctrl  = the same for m random residues modulo p (control),
both capped at RMAX, and the number of sequences of the cube spanned by the first RMAX labels
with p | beta (to be compared with 2^r / p).

Usage:  python exp10_swap_cube.py            # LMIN=40 LMAX=200 WORDS=40 RMAX=20 WORKERS=4
        python exp10_swap_cube.py 40 200 40 20 4
Results: exp10_results.json (saved after every L; a restart resumes).
Memory: well below 1 GB per worker for RMAX = 20 (doubles with every +1).  Runtime: about an hour.
"""
import json, math, os, random, sys, time
import numpy as np
from sympy import factorint, isprime

GAMMA = math.log(2) / math.log(3)
OUT = "exp10_results.json"
PMAX = 2**60

def primes_of_delta(L, k):
    D = 2**L - 3**k
    f = factorint(D) if L <= 110 else factorint(D, limit=2**22)
    return sorted(int(q) for q in f if q >= 5 and isprime(q) and q < PMAX)

def labels(w):
    L = len(w); out = []
    ones_right = [0] * (L + 2)
    for j in range(L - 1, -1, -1): ones_right[j] = ones_right[j + 1] + w[j]
    for j in range(L - 1):
        if w[j] == 1 and w[j + 1] == 0:
            out.append((ones_right[j + 2], j))            # (a_j, s_j)
    return out

def beta_mod(w, p):
    k = sum(w); i = 0; b = 0
    for j, bit in enumerate(w):
        if bit: b = (b + pow(3, k - 1 - i, p) * pow(2, j, p)) % p; i += 1
    return b

def greedy(vals, p, rmax):
    """Greedy dissociated subset: keep v if all subset sums stay distinct modulo p. Returns (size, sums)."""
    S = np.zeros(1, dtype=np.int64); r = 0
    for v in vals:
        if r >= rmax or 2 * len(S) > p: break
        T = S + np.int64(v); T[T >= p] -= p
        if v % p == 0 or np.intersect1d(S, T, assume_unique=True).size: continue
        S = np.concatenate([S, T]); S.sort(); r += 1
    return r, S

def best_greedy(vals, p, rmax, rnd):
    best = 0
    for attempt in range(3):
        order = list(vals)
        if attempt == 1: order.reverse()
        if attempt == 2: rnd.shuffle(order)
        best = max(best, greedy(order, p, rmax)[0])
    return best

def cube_hits(vals, p, target, rmax):
    """Number of subsets E of the first min(len, rmax) labels with sum = target (mod p), by meet in the middle."""
    v = [x % p for x in vals[:rmax]]; r = len(v); h = r // 2
    def sums(part):
        S = np.zeros(1, dtype=np.int64)
        for x in part:
            T = S + np.int64(x); T[T >= p] -= p; S = np.concatenate([S, T])
        return S
    A = sums(v[:h]); B = np.sort(sums(v[h:]))
    need = (np.int64(target) - A) % p
    return r, int((np.searchsorted(B, need, side="right") - np.searchsorted(B, need, side="left")).sum())

def work(args):
    L, words, rmax = args
    k = int(L * GAMMA); rnd = random.Random(1000 * L + 7); rows = []
    try: ps = primes_of_delta(L, k)
    except Exception: ps = []
    for p in ps:
        for _ in range(words):
            w = [1] * k + [0] * (L - k); rnd.shuffle(w)
            lab = labels(w); m = len(lab)
            vals = [pow(3, a, p) * pow(2, s, p) % p for a, s in lab]
            ctrl = [rnd.randrange(1, p) for _ in range(m)]
            cap = min(m, int(math.log2(p)), rmax)
            g_real = best_greedy(vals, p, rmax, rnd); g_ctrl = best_greedy(ctrl, p, rmax, rnd)
            r, hits = cube_hits(vals, p, (-beta_mod(w, p)) % p, rmax)
            rows.append({"L": L, "k": k, "p": p, "log2p": math.log2(p), "m": m, "cap": cap,
                         "g_real": g_real, "g_ctrl": g_ctrl, "cube_dim": r, "cube_hits": hits,
                         "cube_expected": 2.0**r / p})
    return L, rows

def self_test():
    # labels reproduce the cube identity on a small example
    w = [1, 0, 1, 1, 0, 0, 1, 0]
    def beta(w): return sum(3**sum(w[j+1:]) * 2**j for j in range(len(w)) if w[j])
    lab = labels(w); u = [3**a * 2**s for a, s in lab]
    for mask in range(2**len(lab)):
        v = w[:]
        for i, (a, s) in enumerate(lab):
            if mask >> i & 1: v[s], v[s+1] = 0, 1
        assert beta(v) == beta(w) + sum(u[i] for i in range(len(lab)) if mask >> i & 1)
    # greedy: 1, 2, 4 are dissociated modulo 11, and 3 = 1 + 2 is rejected
    assert greedy([1, 2, 3, 4], 11, 10)[0] == 3
    r, hits = cube_hits([1, 2, 4], 11, 7, 10); assert (r, hits) == (3, 1)
    r, hits = cube_hits([1, 2, 3], 11, 3, 10); assert hits == 2
    assert beta_mod(w, 10**9 + 7) == beta(w) % (10**9 + 7)
    print("self-test passed", flush=True)

def main():
    LMIN = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    LMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    WORDS = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    RMAX = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    WORKERS = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    self_test()
    res = json.load(open(OUT)) if os.path.exists(OUT) else {"rmax": RMAX, "done_L": [], "rows": []}
    assert res["rmax"] == RMAX, "exp10_results.json was produced with a different RMAX; move it away first"
    todo = [(L, WORDS, RMAX) for L in range(LMIN, LMAX + 1) if L not in res["done_L"]]
    print(f"{len(todo)} values of L to do, {WORKERS} worker processes", flush=True)
    t0 = time.time()
    from multiprocessing import Pool
    with Pool(WORKERS) as pool:
        for L, rows in pool.imap_unordered(work, todo, chunksize=1):
            res["rows"] += rows; res["done_L"].append(L)
            json.dump(res, open(OUT, "w"))
            R = [x for x in res["rows"] if x["cap"] >= 8]
            if R:
                fr = sum(x["g_real"] / x["cap"] for x in R) / len(R); fc = sum(x["g_ctrl"] / x["cap"] for x in R) / len(R)
                print(f"L = {L:4} done ({len(rows):3} cases) | so far: mean g/cap  real = {fr:.3f}  control = {fc:.3f}  "
                      f"[{(time.time()-t0)/60:.0f} min]", flush=True)
    print("finished; results in", OUT)

if __name__ == "__main__":
    main()
