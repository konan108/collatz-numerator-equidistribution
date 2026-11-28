"""
Checks for sections/layer_c.tex.  Run from the project root:  python3 scripts/check_layer_c.py
"""
import json, math, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
FAIL = []
def check(name, cond):
    print(f"[{'ok' if cond else 'FAIL'}] {name}")
    if not cond: FAIL.append(name)

# 1. constants quoted in the text
g = math.log(2) / math.log(3); h = lambda x: -x*math.log2(x) - (1-x)*math.log2(1-x)
check(f"h(gamma) = {h(g):.4f} ~ 0.9500", abs(h(g) - 0.9500) < 5e-5)
check(f"(1-h(gamma)) ln 2 = {(1-h(g))*math.log(2):.4f} ~ 0.0347", abs((1-h(g))*math.log(2) - 0.0347) < 5e-5)
check("entropy bound binom(L,k) <= 2^{L h(k/L)} for all cycle-relevant L <= 400",
      all(math.comb(L, k) <= 2 ** (L * h(k / L)) for L in range(4, 401) for k in [int(L * g)]))

# 2. tables and macros are reproducible from the data
before = open(os.path.join(ROOT, "tables/numbers.tex")).read()
subprocess.run([sys.executable, os.path.join(ROOT, "scripts/make_layer_c_tables.py")], capture_output=True, check=True)
check("tables/numbers.tex reproducible from data", before == open(os.path.join(ROOT, "tables/numbers.tex")).read())

# 3. independent recomputation of one externally computed case (L = 46, all divisors)
from stress_test import analyse
mine = {r["d"]: r["count"] for r in analyse(46)["divisors"]}
ext = {int(d): v["count"] for d, v in json.load(open(os.path.join(ROOT, "data/exp2_results.json")))["46"]["divisors"].items()}
check(f"external data L=46 reproduced independently ({len(ext)} divisors)", mine == ext)

# 4. primitive counts: brute-force confirmation for (L,k) = (20,12), gcd 4, all divisors
from itertools import combinations
def beta_pos(pos, k): return sum(3**(k-1-i) * 2**s for i, s in enumerate(pos))
def is_prim(pos, L):
    w = [0]*L
    for s in pos: w[s] = 1
    return not any(L % d == 0 and w == w[:d]*(L//d) for d in range(1, L))
P = json.load(open(os.path.join(ROOT, "data/primitive_counts.json")))
rec = next(r for r in P if (r["L"], r["k"], r["series"]) == (20, 12, "main"))
betas = [beta_pos(pos, 12) for pos in combinations(range(20), 12) if is_prim(pos, 20)]
check("N_prim(20,12) by enumeration", len(betas) == rec["N_prim"])
check("primitive counts (20,12), all divisors, by enumeration",
      all(sum(b % int(d) == 0 for b in betas) == v["prim"] for d, v in rec["div"].items()))
check("all primitive counts are multiples of L (rotation classes)",
      all(v["prim"] % r["L"] == 0 for r in P for v in r["div"].values()))

# 5. conjecture consistent with all data; unrestricted version violated by periodic sequences
S = json.load(open(os.path.join(ROOT, "tables/summary.json")))
check(f"primitive: max(log g* - log N_prim) = {S['max_excess_prim']:.2f} < 0 in all {S['n_total']} cases",
      S["max_excess_prim"] < 0 and S["n_exceed_prim"] == 0)
check("full divisibility never observed", S["full_hits"] == 0)
fam = [(m, math.log((2**(8*m) - 3**(5*m)) // 13) - math.log(math.comb(8*m, 5*m))) for m in range(1, 22)]
check("family (8m,5m): in L for m <= 21 and not for m = 22",
      all(5*m == int(8*m*g) for m in range(1, 22)) and 5*22 != int(8*22*g))
check("family (8m,5m): Delta/13 > N for all 7 <= m <= 21", all(ex > 0 for m, ex in fam if m >= 7) and fam[5][1] < 0)


# 6. v18.4 additions ---------------------------------------------------------------------------------------
import itertools, random
from sympy import divisors as sdiv
delta = (1 - h(g)) * math.log(2)
check(f"delta = {delta:.4f}, 1/delta = {1/delta:.2f} (text: 0.0347, 28.8)", abs(delta - 0.0347) < 5e-5 and abs(1/delta - 28.8) < 0.05)

def beta_of(w):
    ones = [i for i, b in enumerate(w) if b]; kk = len(ones)
    return sum(3**(kk-1-i) * 2**sgm for i, sgm in enumerate(ones))
bad = 0; tested = 0
for (L, k) in [(8, 5), (10, 6), (11, 6), (12, 7), (13, 8)]:
    D = 2**L - 3**k
    for d in sdiv(abs(D)):
        if d == 1: continue
        direct = sum(1 for c in itertools.combinations(range(L), k)
                     if beta_of([1 if i in c else 0 for i in range(L)]) % d == 0)
        inv2 = pow(2, -1, d); cnt = 0
        for x0 in range(d):
            st = {(x0, 0): 1}
            for _ in range(L):
                ns = {}
                for (x, wt), c in st.items():
                    a = (x * inv2) % d; ns[(a, wt)] = ns.get((a, wt), 0) + c
                    if wt < k: b = ((3*x + 1) * inv2) % d; ns[(b, wt+1)] = ns.get((b, wt+1), 0) + c
                st = ns
            cnt += st.get((x0, k), 0)
        tested += 1; bad += cnt != d * direct
check(f"prop:trace  d * #{{omega: d | beta}} = Tr-coefficient for all divisors of Delta in 5 pairs ({tested} moduli)", bad == 0 and tested > 8)

# prop:rational on the recorded cycles of Experiment 7: reconstruct each cycle and compare with beta/Delta
E7 = json.load(open(os.path.join(ROOT, "data/exp7_results.json")))
random.seed(3); ok = True; cnt = 0
cyc = [c for c in E7["cycles"] if c["L"] <= 400 and c["q"] > 1]
for c in random.sample(cyc, 400):
    q, y0, L, k = c["q"], c["min"], c["L"], c["k"]; y = y0; w = []
    for _ in range(L):
        w.append(y & 1); y = (3*y + q)//2 if y & 1 else y//2
    D = 2**L - 3**k
    ok &= y == y0 and sum(w) == k and D > 0 and math.gcd(y0, q) == 1 and D % q == 0
    ok &= math.gcd(beta_of_w := sum(3**sum(w[j+1:]) * 2**j for j in range(L) if w[j]), D) == D // q
    ok &= y0 * D == q * beta_of_w
    cnt += 1
check(f"prop:rational  400 recorded cycles of T_q: gcd(beta,Delta) = Delta/q and y0*Delta = q*beta", ok and cnt == 400)

# Experiment 7: the search code reproduces the known cycles (self-test of the script) and all L,k are consistent
from exp7_3xq import self_test
self_test(); check("exp7 self-test (3x+5 cycles 1, 19, 23, 187, 347; 3x+1 trivial cycle)", True)
check("exp7: every recorded cycle satisfies q | Delta_{L,k}, Delta > 0",
      all((2**c["L"] - 3**c["k"]) > 0 and (2**c["L"] - 3**c["k"]) % c["q"] == 0 for c in E7["cycles"]))

# Experiment 5: independent recomputation of the counts for one pair from the new data
from primitive import count_all
E5 = json.load(open(os.path.join(ROOT, "data/exp5_results.json")))["30,15"]
ok5 = all(count_all(30, 15, int(d)) == v["count"] for d, v in list(E5["divisors"].items())[:3])
check("exp5 data (L=30,k=15, 3 divisors) reproduced independently", ok5)

# tables reproducible
import subprocess
before = [open(os.path.join(ROOT, f)).read() for f in ("tables/numbers_extra.tex", "tables/exp5.tex", "tables/exp7.tex")]
subprocess.run([sys.executable, os.path.join(ROOT, "scripts/make_layer_c_extra.py")], capture_output=True, check=True)
after = [open(os.path.join(ROOT, f)).read() for f in ("tables/numbers_extra.tex", "tables/exp5.tex", "tables/exp7.tex")]
check("tables/numbers_extra.tex, exp5.tex, exp7.tex reproducible from data", before == after)


# 7. v18.5: Theorem thm:fixed_d and the uniform form of the conjecture -------------------------------------
from spectral_gap import kappa
check("uniform form: (1-h(0.62)) ln 2 = 0.0291 and floor(L gamma)/L >= 0.62 for all L >= 85 (not for L = 84)",
      abs((1 - h(0.62)) * math.log(2) - 0.0291) < 5e-5 and all(int(L * g) / L >= 0.62 for L in range(85, 5000))
      and int(84 * g) / 84 < 0.62)
check("cycle density: 1/(3 * 2^71 * ln 3) < 2^-72", 1 / (3 * 2**71 * math.log(3)) < 2**-72)
ok = all(((3 * (x * pow(2, -1, d)) + 1) * pow(2, -1, d)) % d == (((3 * x + 1) * pow(2, -1, d)) * pow(2, -1, d) + pow(4, -1, d)) % d
         for d in (5, 7, 35, 143) for x in range(d))
check("thm:fixed_d step 1: B(A(x)) = A(B(x)) + 1/4 modulo d", ok)
def A_exact(L, k, d):
    inv2 = pow(2, -1, d); st = [[0] * d for _ in range(k + 1)]; st[0][0] = 1
    for _ in range(L):
        ns = [[0] * d for _ in range(k + 1)]
        for wt in range(k + 1):
            for x, c in enumerate(st[wt]):
                if c:
                    ns[wt][(x * inv2) % d] += c
                    if wt < k: ns[wt + 1][((3 * x + 1) * inv2) % d] += c
        st = ns
    return st[k][0]
worst = 0.0; ncase = 0
for d in (5, 7, 13, 35):
    for L in range(8, 130):
        k = int(L * g)
        if (2**L - 3**k) % d: continue
        N = math.comb(L, k); a_ = A_exact(L, k, d)
        kap, _ = kappa(d, 48, k / (L - k))
        err = abs(d * a_ - N)                         # exact integer: d * |A_d - N/d|
        bound = d * (L + 1) * (kap + 1e-3) ** L * N   # 1e-3: allowance for the theta grid
        worst = max(worst, err / bound); ncase += 1
check(f"thm:fixed_d  |A_d - N/d| <= (L+1) kappa^L N in {ncase} cases (d = 5, 7, 13, 35; worst ratio {worst:.3f})", worst <= 1 and ncase > 50)
G_ = json.load(open(os.path.join(ROOT, "data/spectral_gap.json")))
smp = [x for x in G_ if x["p"] in (5, 7, 23, 71, 101)]
check("data/spectral_gap.json reproduced for p = 5, 7, 23, 71, 101",
      all(abs(kappa(x["p"], 48)[0] - x["kappa"]) < 1e-4 for x in smp) and len(smp) == 5)


# 8. v18.6 (after external review) ---------------------------------------------------------------------
def Tm(x): return x // 2 if x % 2 == 0 else (3 * x + 1) // 2
def reaches_one(n):
    for _ in range(1000):
        if n == 1: return True
        n = Tm(n)
    return False
check("cor:conditional_all: every n <= 18 reaches 1, and ln2/ln(3+1/19) = 0.62110 > 0.62",
      all(reaches_one(n) for n in range(1, 19)) and math.log(2) / math.log(3 + 1/19) > 0.621)
from sympy import primerange
okh = True
for pr in primerange(5, 3000):
    Mm = 0
    while 6 ** (Mm + 1) <= pr - 1: Mm += 1
    H = set(); todo = [1]
    while todo:
        y = todo.pop()
        if y not in H: H.add(y); todo += [2 * y % pr, 3 * y % pr]
    okh &= len(H) >= (Mm + 1) ** 2
check("lem:group_order  h_p >= (M+1)^2 for all primes 5 <= p < 3000", okh)
cyc = E7["cycles"]
mainA = [c for c in cyc if 3**c["k"] < 2**c["L"] < 3**(c["k"] + 1)]
unif = [c for c in cyc if 100 * c["k"] >= 62 * c["L"] and 3**c["k"] < 2**c["L"]]
check("exp7 by range: 4485 cycles (L <= 200, 2 positive) for k = floor(L gamma); 2605 (L <= 240, 3 positive) for 0.62 <= k/L < gamma",
      (len(mainA), max(c["L"] for c in mainA), sum(c["excess"] > 0 for c in mainA)) == (4485, 200, 2)
      and (len(unif), max(c["L"] for c in unif), sum(c["excess"] > 0 for c in unif)) == (2605, 240, 3))
check("Delta_{53,33} / 2^53 = 0.383 (L = 53 is not a small-Delta case)", abs((2**53 - 3**33) / 2**53 - 0.38282) < 1e-4)

print("\nALL CHECKS PASSED" if not FAIL else f"\n{len(FAIL)} CHECK(S) FAILED")
sys.exit(1 if FAIL else 0)
