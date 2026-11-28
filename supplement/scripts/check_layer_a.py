"""
Checks for sections/layer_a.tex.  Run from the project root:  python3 scripts/check_layer_a.py
"""
import math, sys
from fractions import Fraction
from itertools import product, combinations
FAIL = []
def check(name, cond):
    print(f"[{'ok' if cond else 'FAIL'}] {name}")
    if not cond: FAIL.append(name)

def beta(w): return sum(3**sum(w[j+1:]) * 2**j for j in range(len(w)) if w[j])
def T(x): return x // 2 if x % 2 == 0 else (3*x + 1) // 2
def parities(x, m):
    out = []
    for _ in range(m): out.append(x % 2); x = T(x)
    return tuple(out)
def x_mod(w, m):
    """x_omega modulo 2^m as an integer residue."""
    L, k = len(w), sum(w); D = 2**L - 3**k
    return (beta(w) * pow(D, -1, 2**m)) % 2**m

# prop:conjugacy -- x = y mod 2^m  <=>  first m parities agree (Terras), m <= 12
ok = True
for m in range(1, 13):
    seen = {}
    for x in range(2**m):
        seen.setdefault(parities(x, m), []).append(x)
    ok &= len(seen) == 2**m
    ok &= all(parities(x, m) == parities(x + 2**m * 7, m) for x in range(0, 2**m, max(1, 2**m // 64)))
check("prop:conjugacy  parity map Z/2^m -> {0,1}^m is bijective and well defined, m <= 12", ok)

# cor:periodic_points -- x_omega pairwise incongruent mod 2^L; x_omega mod 2^m has parities omega_0..omega_{m-1}
ok1 = ok2 = True
for L in range(1, 13):
    res = {}
    for w in product((0, 1), repeat=L):
        r = x_mod(w, L); res[r] = w
        ok2 &= parities(r, L) == w
    ok1 &= len(res) == 2**L
check("cor:periodic_points  the 2^L points x_omega are pairwise incongruent mod 2^L, L <= 12", ok1)
check("cor:periodic_points  x_omega mod 2^L has parity vector omega, L <= 12", ok2)

# cor:two_adic_strata (a) -- beta = -3^k x_omega mod 2^L and injective on strata
ok = True
for L in range(2, 15):
    for k in range(1, L):
        vals = set()
        for pos in combinations(range(L), k):
            w = [1 if i in pos else 0 for i in range(L)]
            b = beta(w) % 2**L; vals.add(b)
            ok &= b == (-3**k * x_mod(w, L)) % 2**L
        ok &= len(vals) == math.comb(L, k)
check("cor:two_adic_strata (a)  beta = -3^k x_omega mod 2^L, injective on every stratum, L <= 14", ok)

# cor:two_adic_strata (b) -- prefix counts
ok = True
for (L, k) in [(10, 6), (12, 7), (13, 8)]:
    for m in (1, 3, 5, L):
        cnt = {}
        for pos in combinations(range(L), k):
            w = [1 if i in pos else 0 for i in range(L)]
            r = x_mod(w, m); cnt[r] = cnt.get(r, 0) + 1
        for r, c in cnt.items():
            s = sum(parities(r, m)); ok &= c == math.comb(L - m, k - s)
        ok &= sum(cnt.values()) == math.comb(L, k)
check("cor:two_adic_strata (b)  number of omega in the stratum with x_omega = a mod 2^m is binom(L-m, k-s)", ok)

# uniformity of x_omega mod 2^m over all of {0,1}^L; non-uniformity on a stratum (as stated in the text)
L, m = 12, 4; cnt = {}
for w in product((0, 1), repeat=L):
    r = x_mod(w, m); cnt[r] = cnt.get(r, 0) + 1
check("x_omega mod 2^m uniform over {0,1}^L (L = 12, m = 4)", set(cnt.values()) == {2**(L - m)})

print("\nALL CHECKS PASSED" if not FAIL else f"\n{len(FAIL)} CHECK(S) FAILED")
sys.exit(1 if FAIL else 0)
