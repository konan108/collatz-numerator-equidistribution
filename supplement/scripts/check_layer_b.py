"""
Checks for sections/layer_b.tex.  Run from the project root:  python3 scripts/check_layer_b.py
"""
import math, random, sys
from itertools import combinations
FAIL = []
def check(name, cond):
    print(f"[{'ok' if cond else 'FAIL'}] {name}")
    if not cond: FAIL.append(name)
def beta(w): return sum(3**sum(w[j+1:]) * 2**j for j in range(len(w)) if w[j])
def seqs(L, k):
    for pos in combinations(range(L), k):
        w = [0]*L
        for s in pos: w[s] = 1
        yield w

# lem:injective  and the range of beta
ok = True
for L in range(2, 15):
    for k in range(1, L):
        b = [beta(w) for w in seqs(L, k)]
        ok &= len(set(b)) == len(b) and min(b) == 3**k - 2**k and max(b) == 2**(L-k) * (3**k - 2**k)
check("lem:injective  beta injective on Omega_{L,k}; min = 3^k-2^k, max = 2^(L-k)(3^k-2^k)  (L<=14)", ok)

# lem:slides
ok1 = ok0 = True
for _ in range(20000):
    L = random.randint(3, 40); k = random.randint(1, L-1)
    w = [1]*k + [0]*(L-k); random.shuffle(w)
    s = random.randrange(L); t = random.randint(1, L)
    if s + t < L and w[s] == 1 and all(x == 0 for x in w[s+1:s+t+1]):          # 1 0^t -> 0^t 1
        v = w[:]; v[s], v[s+t] = 0, 1
        ok1 &= beta(v) - beta(w) == 3**sum(w[s+t+1:]) * 2**s * (2**t - 1)
    if s + t < L and w[s] == 0 and all(x == 1 for x in w[s+1:s+t+1]):          # 0 1^t -> 1^t 0
        v = w[:]; v[s:s+t+1] = [1]*t + [0]
        ok0 &= beta(w) - beta(v) == 3**sum(w[s+t+1:]) * 2**s * (3**t - 2**t)
check("lem:slides (a)  slide of a one across t zeros:  difference 3^n 2^s (2^t - 1)", ok1)
check("lem:slides (b)  slide of a zero across t ones:  difference 3^n 2^s (3^t - 2^t)", ok0)

# prop:coprime  adjacent-swap neighbours have coprime gcds with Delta; product divides Delta
ok = True; pairs = 0
for L in range(4, 17):
    k = int(L * math.log(2) / math.log(3)); D = 2**L - 3**k
    for w in seqs(L, k):
        g = math.gcd(beta(w), D)
        for j in range(L - 1):
            if w[j] != w[j+1]:
                v = w[:]; v[j], v[j+1] = v[j+1], v[j]
                g2 = math.gcd(beta(v), D); pairs += 1
                ok &= math.gcd(g, g2) == 1 and D % (g * g2) == 0
check(f"prop:coprime  on all {pairs} swap pairs, L = 4..16", ok)

# cor:cycle_neighbours on real cycles (negative cycles of T, where Delta | beta)
def T(x): return (3*x+1)//2 if x % 2 else x//2
ok = True
for n in [-5, -17]:
    w = []; x = n
    while True:
        w.append(x % 2); x = T(x)
        if x == n: break
    L, k = len(w), sum(w); D = 2**L - 3**k
    assert beta(w) % D == 0
    for j in range(L - 1):
        if w[j] != w[j+1]:
            v = w[:]; v[j], v[j+1] = v[j+1], v[j]
            ok &= math.gcd(beta(v), D) == 1
check("cor:cycle_neighbours  every swap neighbour of the cycles of -5 and -17 has gcd 1", ok)

# example in the text: L = 10, k = 6, Delta = 295 = 5 * 59
D = 2**10 - 3**6
ex = [w for w in seqs(10, 6) if beta(w) % 59 == 0]
doubl = sorted(w*2 for w in seqs(5, 3))
check("example (10,6): Delta = 295 = 5*59; the sequences with 59 | beta are exactly the 10 doublings of Omega_{5,3}",
      D == 295 and D // (2**5 - 3**3) == 59 and sorted(ex) == doubl and len(ex) == 10)


# prop:lattice -- relation lattice of <2,3> modulo p | Delta
from sympy import primefactors
ok_idx = True; ok_b = True; nrel = 0
for L in range(8, 61):
    k = int(L * math.log(2) / math.log(3)); D = 2**L - 3**k
    for pr in primefactors(D):
        if pr < 5 or pr > 10**7: continue
        H = set(); x = 1; todo = [1]
        while todo:
            y = todo.pop()
            if y in H: continue
            H.add(y); todo += [2*y % pr, 3*y % pr]
        h_p = len(H)
        ok_idx &= (pow(2, L, pr) * pow(pow(3, k, pr), -1, pr)) % pr == 1
        for u in range(-14, 15):
            for v in range(-14, 15):
                if (u, v) == (0, 0) or L*v + k*u == 0: continue
                val = (pow(2, u, pr) * pow(3, v, pr)) % pr
                if val == 1: ok_b &= (L*v + k*u) % h_p == 0; nrel += 1
                if val == pr - 1: ok_b &= (2*(L*v + k*u)) % h_p == 0; nrel += 1
check(f"prop:lattice  (L,-k) in Lambda_p and h_p | Lv+ku (resp. 2(Lv+ku) for -1 relations); {nrel} relations tested", ok_idx and ok_b and nrel > 50)

# cor:close_swaps -- the key identity: two disjoint swaps change beta by +-3^a 2^s +- 3^c 2^t with the stated counts
import random
random.seed(5); ok = True
for _ in range(3000):
    L = random.randint(8, 30); k = random.randint(2, L-2)
    w = [1]*k + [0]*(L-k); random.shuffle(w)
    cand = [j for j in range(L-1) if w[j] != w[j+1]]
    if len(cand) < 2: continue
    j1 = random.choice(cand); c2 = [j for j in cand if j > j1+1]
    if not c2: continue
    j2 = random.choice(c2)
    v = w[:]; v[j1], v[j1+1] = v[j1+1], v[j1]; v[j2], v[j2+1] = v[j2+1], v[j2]
    a1 = sum(w[j1+2:]); a2 = sum(w[j2+2:])
    s1 = 1 if w[j1] == 1 else -1; s2 = 1 if w[j2] == 1 else -1     # 10 -> 01 raises beta, 01 -> 10 lowers it
    ok &= beta(v) - beta(w) == s1*3**a1*2**j1 + s2*3**a2*2**j2
check("prop:two_swaps  beta changes by +-3^{a1}2^{s1} +- 3^{a2}2^{s2} under two disjoint swaps (3000 random cases)", ok)


# prop:two_swaps / cor:close_swaps -- exact formula with eta, and exhaustive collision test
from sympy import primefactors as _pf
ok_formula = True; ok_iff = True; ok_bound = True; ncoll = 0
for L in range(6, 17):
    for k in range(2, L - 1):
        D = abs(2**L - 3**k); primes = [q for q in _pf(D) if q >= 5]
        if not primes: continue
        for w in seqs(L, k):
            w = list(w); bw = beta(w)
            cand = [j for j in range(L - 1) if w[j] != w[j+1]]
            for i1, j1 in enumerate(cand):
                for j2 in cand[i1+1:]:
                    if j2 <= j1 + 1: continue
                    v2 = w[:]; v2[j1], v2[j1+1] = v2[j1+1], v2[j1]; v2[j2], v2[j2+1] = v2[j2+1], v2[j2]
                    t = j2 - j1; v = sum(w[j1+2:j2+2]); a = sum(w[j2+2:])
                    eta = 1 if (w[j1], w[j1+1]) == (w[j2], w[j2+1]) else -1
                    diff = beta(v2) - bw
                    ok_formula &= abs(diff) == 3**a * 2**j1 * abs(3**v + eta * 2**t)
                    for q in primes:
                        if bw % q == 0:
                            coll = beta(v2) % q == 0
                            ok_iff &= coll == ((3**v + eta * 2**t) % q == 0)
                            if coll: ncoll += 1; ok_bound &= q <= 3**v + 2**t
check("prop:two_swaps  |beta'' - beta| = 3^a 2^{s1} |3^v + eta 2^t| for all pairs of disjoint swaps, L <= 16", ok_formula)
check(f"prop:two_swaps / cor:close_swaps  collision iff p | 3^v + eta 2^t; p <= 3^v + 2^t in all {ncoll} collisions", ok_iff and ok_bound and ncoll > 100)


# example ex:two_swaps (found by the external reviewer): two swaps preserving the common factor 5
w1 = [int(c) for c in "1111001100"]; w2 = [int(c) for c in "1110101010"]
rots = [w1[i:] + w1[:i] for i in range(10)]
check("ex:two_swaps  beta = 905, 1105, both gcd 5 with Delta = 295, difference 200 = 2^3 (3^2 + 2^4), not rotations",
      beta(w1) == 905 and beta(w2) == 1105 and math.gcd(905, 295) == 5 and math.gcd(1105, 295) == 5
      and beta(w2) - beta(w1) == 2**3 * (3**2 + 2**4) and w2 not in rots)


# prop:swap_cube and rem:young (v18.7)
random.seed(11); okc = True; oky = True; okd = True
for _ in range(2000):
    L = random.randint(6, 40); k = random.randint(1, L - 1)
    w = [1]*k + [0]*(L-k); random.shuffle(w)
    pos = [j for j in range(L - 1) if w[j] == 1 and w[j+1] == 0]
    u = [3**sum(w[j+2:]) * 2**j for j in pos]
    E = [i for i in range(len(pos)) if random.random() < 0.5]
    v = w[:]
    for i in E: v[pos[i]], v[pos[i]+1] = 0, 1
    okc &= beta(v) == beta(w) + sum(u[i] for i in E)
    sig = [j for j in range(L) if w[j]]
    oky &= beta(w) == 3**k - 2**k + sum(3**(k-1-i) * 2**b for i in range(k) for b in range(i, sig[i]))
check("prop:swap_cube  beta(omega_E) = beta(omega) + sum of labels (2000 random cases)", okc)
check("rem:young  beta = 3^k - 2^k + sum over diagram cells of 3^{k-1-i} 2^b (2000 random cases)", oky)
import numpy as _np
okS = True
for d in (7, 11, 23, 101):
    inv2 = pow(2, -1, d); x = _np.arange(d)
    P0 = _np.zeros((d, d)); P0[x, (x * inv2) % d] = 1
    P1 = _np.zeros((d, d)); P1[x, ((3 * x + 1) * inv2) % d] = 1
    Mm = (P0 + 1.7095 * P1) / 2.7095 - _np.ones((d, d)) / d
    okS &= abs(_np.linalg.svd(Mm, compute_uv=False)[0] - 1) < 1e-9 and abs(_np.linalg.eigvals(Mm)).max() < 0.9
check("prob:uniform_gap  largest singular value on V equals 1 while the spectral radius is < 0.9 (p = 7, 11, 23, 101)", okS)

print("\nALL CHECKS PASSED" if not FAIL else f"\n{len(FAIL)} CHECK(S) FAILED")
sys.exit(1 if FAIL else 0)
