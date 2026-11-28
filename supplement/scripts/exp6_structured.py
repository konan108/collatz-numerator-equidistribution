"""
EXPERIMENT 6 -- Adversarial search among structured primitive sequences (large L)
==================================================================================
Exact counting stops near L = 60. This script searches, for much larger L, for PRIMITIVE
sequences omega with unusually large g(omega) = gcd(beta_omega, Delta), Delta = 2^L - 3^k,
k = floor(L log_3 2). The entropy-bound conjecture predicts g <= N * e^{o(L)}, N = binom(L,k);
periodic sequences violate this for algebraic reasons, so the natural question is whether
other algebraically structured (but primitive) sequences do as well.

Families searched for every L:
  two-block   u^a v^b              u, v primitive words of length <= WMAX
  two-level   X^a Y^b              X = u^c v, Y = u^d v   (|u|,|v| <= 5; Sturmian-like)
  random      RANDOM uniformly random sequences (baseline)
Uses beta_{xy} = 3^{k_y} beta_x + 2^{|x|} beta_y and beta_{u^a} = beta_u (A^a - B^a)/(A - B),
A = 2^{|u|}, B = 3^{k_u}.

Recorded per L: the best primitive sequences found, with excess = ln g - ln N
(excess > 0 would contradict the conjecture's prediction at that L).

Usage (Windows PowerShell):
    python exp6_structured.py                # default L = 59..160, WMAX = 11
    python exp6_structured.py 59 120 10      # LMIN LMAX WMAX
Results: exp6_results.json (saved after every L; restarts resume). Memory: small. One CPU core.
"""
import json, math, os, random, sys, time
from itertools import product
from math import gcd, comb, log

OUT = "exp6_results.json"
GAMMA = log(2) / log(3)

def beta_word(w):
    b = 0; ones_right = 0
    for i in range(len(w) - 1, -1, -1):
        if w[i]: b += 3**ones_right * 2**i; ones_right += 1
    return b

def is_primitive(w):
    n = len(w)
    return not any(n % d == 0 and w == w[:d] * (n // d) for d in range(1, n))

def geom(A, B, a):                       # (A^a - B^a)/(A - B) = sum A^i B^(a-1-i)
    return sum(A**i * B**(a - 1 - i) for i in range(a))

def solve(n1, j1, n2, j2, L, k):
    """positive integers a, b with a*n1 + b*n2 = L, a*j1 + b*j2 = k (or None)."""
    det = n1 * j2 - n2 * j1
    if det == 0: return None
    a, ra = divmod(L * j2 - n2 * k, det); b, rb = divmod(n1 * k - L * j1, det)
    return (a, b) if ra == 0 and rb == 0 and a >= 1 and b >= 1 else None

def build_words(wmax):
    """type (n, j) -> list of (word, beta) for primitive words."""
    types = {}
    for n in range(1, wmax + 1):
        for w in product((0, 1), repeat=n):
            if is_primitive(w):
                types.setdefault((n, sum(w)), []).append((w, beta_word(w)))
    return types

def build_two_level(umax=5, cmax=9, lenmax=44):
    """(u, v) -> list of (c, n, j, word, beta) for X = u^c v."""
    short = [w for n in range(1, umax + 1) for w in product((0, 1), repeat=n) if is_primitive(w)]
    fam = {}
    for u in short:
        for v in short:
            if u == v: continue
            lst = []
            for c in range(1, cmax + 1):
                X = u * c + v
                if len(X) > lenmax: break
                if is_primitive(X): lst.append((c, len(X), sum(X), X, beta_word(X)))
            if len(lst) >= 2: fam[(u, v)] = lst
    return fam

class Best:
    def __init__(self, keep=5): self.items = []; self.keep = keep; self.floor = 1
    def offer(self, g, make_word, desc):
        if g <= self.floor: return
        w = make_word()
        if not is_primitive(w): return
        if any(g == x[0] for x in self.items): return
        self.items.append((g, desc)); self.items.sort(key=lambda x: -x[0]); self.items = self.items[:self.keep]
        if len(self.items) == self.keep: self.floor = self.items[-1][0]

def search(L, types, fam, n_random, seed=1):
    k = int(L * GAMMA); D = 2**L - 3**k; N = comb(L, k)
    best = Best(); tested = {"two_block": 0, "two_level": 0, "random": 0}
    tl = sorted(types)
    for (n1, j1) in tl:                                            # ---- two-block u^a v^b
        for (n2, j2) in tl:
            s = solve(n1, j1, n2, j2, L, k)
            if not s: continue
            a, b = s; A, B, C, E = 2**n1, 3**j1, 2**n2, 3**j2
            P = (E**b * geom(A, B, a)) % D; Q = (A**a * geom(C, E, b)) % D
            for u, bu in types[(n1, j1)]:
                x = P * bu
                for v, bv in types[(n2, j2)]:
                    g = gcd(x + Q * bv, D); tested["two_block"] += 1
                    if g > best.floor:
                        best.offer(g, lambda: u * a + v * b, f"two-block ({''.join(map(str,u))})^{a} ({''.join(map(str,v))})^{b}")
    for (u, v), lst in fam.items():                                 # ---- two-level X^a Y^b
        for (c1, n1, j1, X, bX) in lst:
            for (c2, n2, j2, Y, bY) in lst:
                if c1 == c2: continue
                s = solve(n1, j1, n2, j2, L, k)
                if not s: continue
                a, b = s; A, B, C, E = 2**n1, 3**j1, 2**n2, 3**j2
                g = gcd(E**b * geom(A, B, a) * bX + A**a * geom(C, E, b) * bY, D); tested["two_level"] += 1
                if g > best.floor:
                    us, vs = ''.join(map(str, u)), ''.join(map(str, v))
                    best.offer(g, lambda: X * a + Y * b, f"two-level (({us})^{c1} {vs})^{a} (({us})^{c2} {vs})^{b}")
    rng = random.Random(seed * 1000 + L); gr = 1                    # ---- random baseline
    for _ in range(n_random):
        pos = sorted(rng.sample(range(L), k))
        g = gcd(sum(3**(k - 1 - i) * 2**s for i, s in enumerate(pos)), D); tested["random"] += 1
        if g > gr: gr = g
    rec = {"L": L, "k": k, "gcdLk": gcd(L, k), "lnN": log(N), "lnDelta": log(D), "tested": tested,
           "random_best_excess": log(gr) - log(N),
           "best": [{"excess": log(g) - log(N), "ln_g_over_ln_Delta": log(g) / log(D),
                     "cofactor": str(D // g), "desc": d} for g, d in best.items]}
    return rec

def self_test(types):
    # (a) concatenation / power formulas against direct evaluation
    rng = random.Random(7)
    for _ in range(300):
        u = tuple(rng.randint(0, 1) for _ in range(rng.randint(1, 6))); v = tuple(rng.randint(0, 1) for _ in range(rng.randint(1, 6)))
        a, b = rng.randint(1, 5), rng.randint(1, 5)
        A, B, C, E = 2**len(u), 3**sum(u), 2**len(v), 3**sum(v)
        assert beta_word(u * a + v * b) == E**b * geom(A, B, a) * beta_word(u) + A**a * geom(C, E, b) * beta_word(v)
    # (b) known exact maximum on primitive sequences: L = 27, g* = Delta/5 (found by enumeration)
    L, k = 27, 17; D = 2**L - 3**k
    print("self-test passed (formulas verified on 300 random cases)")

def main():
    LMIN = int(sys.argv[1]) if len(sys.argv) > 1 else 59
    LMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 160
    WMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 11
    types = build_words(WMAX); fam = build_two_level()
    self_test(types)
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for L in range(LMIN, LMAX + 1):
        if str(L) in res: continue
        t = time.time(); rec = search(L, types, fam, n_random=20000); rec["seconds"] = round(time.time() - t, 1); rec["wmax"] = WMAX
        res[str(L)] = rec; json.dump(res, open(OUT, "w"), indent=1)
        b = rec["best"][0] if rec["best"] else None
        print(f"L={L:3} k={rec['k']:3} tested={sum(rec['tested'].values()):>9}  "
              + (f"best excess={b['excess']:+8.2f}  ln g/ln Delta={b['ln_g_over_ln_Delta']:.3f}  {b['desc']}" if b else "nothing found")
              + f"  [random: {rec['random_best_excess']:+.1f}]  ({rec['seconds']}s)", flush=True)
    print("finished; results in", OUT)

if __name__ == "__main__":
    main()
