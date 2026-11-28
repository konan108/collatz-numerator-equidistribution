"""
Automated checks for every computable statement in sections/foundation.tex.
Run:  python3 check_foundation.py      (exit code 0 = all checks pass)
"""
import math, random, sys
from itertools import product

FAIL = []
def check(name, cond):
    print(f"[{'ok' if cond else 'FAIL'}] {name}")
    if not cond: FAIL.append(name)

def n_future(w, j): return sum(w[j+1:])
def beta(w):            # def:numerator, first form
    return sum(3**n_future(w, j) * 2**j for j in range(len(w)) if w[j])
def beta_sigma(w):      # def:numerator, second form
    s = [j for j in range(len(w)) if w[j]]; k = len(s)
    return sum(3**(k-1-i) * 2**s[i] for i in range(k))
def T(x): return (3*x+1)//2 if x % 2 else x//2
def parity(x, L):
    out = []
    for _ in range(L): out.append(x % 2); x = T(x)
    return out

# 1. two forms of the numerator agree
check("def:numerator  two forms agree (all w, L<=12)",
      all(beta(list(w)) == beta_sigma(list(w)) for L in range(1, 13) for w in product([0,1], repeat=L)))

# 2. lem:affine  2^L T^L(x) = 3^k x + beta  (integers, incl. negatives)
ok = True
for _ in range(5000):
    x = random.randint(-10**12, 10**12); L = random.randint(1, 40)
    w = parity(x, L); y = x
    for _ in range(L): y = T(y)
    ok &= (2**L * y == 3**sum(w) * x + beta(w))
check("lem:affine  on 5000 random integers", ok)

# 3. thm:cycle on all known cycles of T on Z
def cycle_of(n):
    c = [n]; x = T(n)
    while x != n: c.append(x); x = T(x)
    return c
for n in [1, -1, -5, -17]:
    c = cycle_of(n); L = len(c); w = parity(n, L); k = sum(w); D = 2**L - 3**k
    check(f"thm:cycle  n={n}: L={L}, k={k}, Delta={D}, beta/Delta = n",
          beta(w) % D == 0 and beta(w) // D == n)

# 4. lem:rotation
ok = True
for _ in range(20000):
    L = random.randint(1, 40); k = random.randint(0, L)
    w = [1]*k + [0]*(L-k); random.shuffle(w); D = 2**L - 3**k
    ok &= (2*beta(w[1:]+w[:1]) == 3**w[0]*beta(w) + w[0]*D)
check("lem:rotation  on 20000 random w", ok)

# 4b. lem:periodic and def:primitive
ok = True
for _ in range(3000):
    Lp = random.randint(2, 9); kp = random.randint(1, Lp); m = random.randint(2, 4)
    wp = [1]*kp + [0]*(Lp-kp); random.shuffle(wp); w = wp*m
    D = 2**(Lp*m) - 3**(kp*m); Dp = 2**Lp - 3**kp
    ok &= (D % Dp == 0 and beta(w) == (D//Dp)*beta(wp) and math.gcd(beta(w), D) == abs(D//Dp)*math.gcd(beta(wp), Dp))
check("lem:periodic  on 3000 random periodic w", ok)
def is_primitive(w):
    L = len(w); return not any(L % d == 0 and w == w[:d]*(L//d) for d in range(1, L))
from sympy import mobius, divisors
ok = all(sum(1 for w in product([0,1], repeat=L) if sum(w) == k and is_primitive(list(w)))
         == sum(int(mobius(m))*math.comb(L//m, k//m) for m in divisors(math.gcd(L, k)))
         for L in range(2, 13) for k in range(1, L))
check("def:primitive  Moebius formula for N_prim (L<=12)", ok)
w = [1,1,0,1,1,0,1,0]  # some w' in Omega_{8,5}
check("rem:periodic_large  (56,35): gcd >= Delta/13 for w=(w')^7",
      math.gcd(beta(w*7), 2**56-3**35) % ((2**56-3**35)//13) == 0 and math.comb(8,5) == 56)

# 5. lem:prime_divisors
check("lem:prime_divisors  gcd(Delta,6)=1 for L,k in 1..200",
      all(math.gcd(2**L-3**k, 6) == 1 for L in range(1, 201) for k in range(1, 201)))
sols = sorted({(L, k) for L in range(1, 300) for k in range(1, 200) if abs(2**L - 3**k) == 1})
check(f"lem:prime_divisors  Delta=+-1 exactly for {sols}", sols == [(1,1),(2,1),(3,2)])

# 6. table (def:cycle_relevant pairs, L=4..12)
table = {4:(2,7),5:(3,5),6:(3,37),7:(4,47),8:(5,13),9:(5,269),10:(6,295),11:(6,1319),12:(7,1909)}
ok = all((k := int(L*math.log(2)/math.log(3))) == table[L][0] and 2**L-3**k == table[L][1] and 2**L > 3**k
         for L in table)
check("table  k=floor(L log_3 2) and Delta for L=4..12", ok)

# 7. lem:product and cor:archimedean on the trivial cycle {1,2}
L, k, odd = 2, 1, [1]
check("lem:product  on {1,2}", abs(2**L/3**k - math.prod(1+1/(3*x) for x in odd)) < 1e-12)
Lam = L*math.log(2) - k*math.log(3)
check("cor:archimedean  0 < Lambda < k/(3m) on {1,2}", 0 < Lam < k/(3*1))

print("\nALL CHECKS PASSED" if not FAIL else f"\n{len(FAIL)} CHECK(S) FAILED")
sys.exit(1 if FAIL else 0)
