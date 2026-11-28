"""
EXPERIMENT 13 -- does a size condition explain the deficit of the random model away from the edge?
Model of Exp 11: expected number of cycles of T_q with parameters (L,k) = Prim(L,k) * phi(q) / Delta  (q | Delta).
A cycle needs its minimum y_min = q * x_min(omega) >= 1, where x_min = min over rotations of beta/Delta.
Corrected model: multiply by f_{L,k}(q) = proportion of sequences with x_min(omega) >= 1/q (Monte Carlo, NS samples).
Usage (project root): python scripts/exp13_size_correction.py QMAX LMAX NS
"""
import json, math, sys, numpy as np
from math import comb, gcd
from collections import defaultdict
QMAX, LMAX, NS = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(1)
cyc = []
for f in ('data/exp8_results_1_30000.json', 'data/exp8_results_30001_60000.json'):
    cyc += [z for z in json.load(open(f))['cycles'] if z['q'] <= QMAX and z['L'] <= LMAX]
new = json.load(open('data/exp12_results_1_59999_L1000.json'))['cycles']
cyc += [z for z in new if z['min'] > 300 * z['q'] and z['q'] <= QMAX and z['L'] <= LMAX]
Q = [q for q in range(1, QMAX + 1) if gcd(q, 6) == 1]
def phi(n):
    r = n; p = 2; m = n
    while p * p <= m:
        if m % p == 0:
            while m % p == 0: m //= p
            r -= r // p
        p += 1
    if m > 1: r -= r // m
    return r
def mob(n):
    r = 1; p = 2
    while p * p <= n:
        if n % p == 0:
            n //= p
            if n % p == 0: return 0
            r = -r
        p += 1
    return -r if n > 1 else r
def prim(L, k):
    g = gcd(L, k); return sum(mob(m) * comb(L // m, k // m) for m in range(1, g + 1) if g % m == 0) // L
# divisors q of Delta_{L,k}
div = defaultdict(list)
for q in Q:
    a = np.ones(LMAX + 1, dtype=np.int64); b = np.ones(LMAX + 1, dtype=np.int64)
    for i in range(1, LMAX + 1): a[i] = a[i-1] * 2 % q; b[i] = b[i-1] * 3 % q
    for L, k in zip(*np.nonzero(a[:, None] == b[None, :])):
        if 1 <= k < L: div[(int(L), int(k))].append((q, phi(q)))
def xmin_samples(L, k):
    w = np.argsort(rng.random((NS, L)), axis=1) < k          # NS random sequences with k ones
    z = np.zeros(NS)
    for i in range(L): z = np.where(w[:, i], (3 * z + 1) / 2, z / 2)
    x = z / (1 - math.exp(k * math.log(3) - L * math.log(2)))   # x_0 = beta / Delta
    m = x.copy()
    for i in range(L):
        x = np.where(w[:, i], (3 * x + 1) / 2, x / 2); m = np.minimum(m, x)
    return np.sort(m)
pred0 = {}; pred1 = {}
EDG=np.array([0,1e-3,1e-2,3e-2,0.1,0.3,1,3,10,1e9]); PB=np.zeros(len(EDG)-1); OB=np.zeros(len(EDG)-1)
for (L, k), lst in div.items():
    D = 2**L - 3**k
    if D <= 0: continue
    c = prim(L, k) / D if L < 900 else 0
    xm = xmin_samples(L, k)
    qs = np.array([q for q, _ in lst], dtype=float); ph = np.array([p for _, p in lst], dtype=float)
    f = 1 - np.searchsorted(xm, 1 / qs, side='left') / NS
    for q_,p_ in lst:
        PB += c*p_*np.histogram(xm[xm>=1/q_],bins=EDG)[0]/NS
    pred0[(L, k)] = c * ph.sum(); pred1[(L, k)] = c * (ph * f).sum()
obs = defaultdict(int)
for z in cyc: obs[(z['L'], z['k'])] += 1
def rep(name, sel):
    P0 = sum(v for p, v in pred0.items() if sel(*p)); P1 = sum(v for p, v in pred1.items() if sel(*p))
    O = sum(v for p, v in obs.items() if sel(*p))
    print(f'{name:28s} obs {O:7d}  model {P0:10.1f} ({O/max(P0,1e-9):.3f})  corrected {P1:10.1f} ({O/max(P1,1e-9):.3f})')
G = math.log(2) / math.log(3)
for z in cyc: OB[np.searchsorted(EDG,z['min']/z['q'],side='right')-1]+=1
for i in range(len(PB)): print(f'min/q in [{EDG[i]:g},{EDG[i+1]:g}): obs {OB[i]:8.0f} pred {PB[i]:10.1f} ratio {OB[i]/PB[i] if PB[i] else float("nan"):.3f}')
if LMAX: rep('all', lambda L, k: True)
for lo, hi in ((0, .3), (.3, .4), (.4, .45), (.45, .5), (.5, .55), (.55, .6), (.6, .62), (.62, G)):
    rep(f'k/L in [{lo:.2f},{hi:.3f})', lambda L, k: lo <= k / L < hi)
for lo, hi in ((1, 20), (21, 40), (41, 70), (71, 110), (111, 160), (161, max(LMAX,161))):
    rep(f'L {lo}-{hi}', lambda L, k: lo <= L <= hi)
json.dump({'pred': {f'{L},{k}': [pred0[(L, k)], pred1[(L, k)], obs.get((L, k), 0)] for (L, k) in pred0}}, open(f'data/exp13_results_{QMAX}_{LMAX}.json', 'w'))
