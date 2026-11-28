"""Generates tables/numbers_3xq.tex and tables/exp11.tex, tables/exp13.tex, tables/census.tex from the census
(Exp 8, both halves), the targeted search (Exp 12), and the model comparison (Exp 11, 13).
Usage (project root): python scripts/make_threexq_numbers.py      (needs data/exp13_results_60000_150.json)"""
import json, math, re, subprocess, sys
from math import comb, gcd, log
from collections import defaultdict
import numpy as np
from mpmath import mp, mpf
mp.dps = 60
G = log(2) / log(3); h = lambda x: -(x*log(x) + (1-x)*log(1-x)) / log(2); DELTA = (1 - h(G)) * log(2)
A = json.load(open('data/exp8_results_1_30000.json')); B = json.load(open('data/exp8_results_30001_60000.json'))
C = json.load(open('data/exp12_results_1_59999_L1000.json'))
new = [z for z in C['cycles'] if z['min'] > 300 * z['q']]
old = A['cycles'] + B['cycles']
key = lambda z: (z['q'], z['min'])
assert not ({key(z) for z in new} & {key(z) for z in old})
# every cycle found again by Exp 12 inside the old window is in Exp 8
ok = {(z['q'], z['min'], z['L'], z['k']) for z in old}
assert all((z['q'], z['min'], z['L'], z['k']) in ok for z in C['cycles'] if z['min'] <= 300 * z['q'])
cyc = old + new
QS = [q for q in range(1, 60000) if gcd(q, 6) == 1]
assert all(gcd(z['q'], 6) == 1 and gcd(z['min'], z['q']) == 1 for z in cyc)
def Bel(L, k): return 1 / (mpf(2)**(mpf(L)/k) - 3)
assert all(mpf(z['min']) / z['q'] <= Bel(z['L'], z['k']) for z in cyc)       # Belaga's bound holds for every cycle
main = [z for z in cyc if z['main']]; unif = [z for z in cyc if z['unif']]
num = {}
def fmt(n): return f'{n:,}'.replace(',', '\\,')
num['XQn'] = fmt(len(QS)); num['XQmax'] = '59999'; num['XCycles'] = fmt(len(cyc)); num['XCyclesOld'] = fmt(len(old)); num['XNew'] = str(len(new))
num['XMain'] = fmt(len(main)); num['XMainLmax'] = str(max(z['L'] for z in main)); num['XUnif'] = fmt(len(unif)); num['XUnifLmax'] = str(max(z['L'] for z in unif))
num['XLmax'] = str(max(z['L'] for z in cyc)); num['XCyclesShort'] = fmt(sum(1 for z in cyc if z['L'] <= 1000))
zl = max(cyc, key=lambda z: z['L']); num['XLmaxQ'] = str(zl['q']); num['XLmaxK'] = str(zl['k'])
ze = max(main, key=lambda z: z['excess']); num['XMainEx'] = f"{ze['excess']:+.2f}"; num['XMainExL'] = str(ze['L']); num['XMainExK'] = str(ze['k']); num['XMainExQ'] = str(ze['q'])
num['XMainPos'] = str(sum(1 for z in main if z['excess'] > 0)); num['XUnifPos'] = str(sum(1 for z in unif if z['excess'] > 0))
num['XUnifEx'] = f"{max(z['excess'] for z in unif):+.2f}"
zr = max((z for z in main if z['q'] > 1), key=lambda z: z['L'] / log(z['q'])); num['XRatio'] = f"{zr['L']/log(zr['q']):.1f}"; num['XRatioL'] = str(zr['L']); num['XRatioQ'] = str(zr['q'])
num['XRatioOver'] = str(sum(1 for z in main if z['q'] > 1 and z['L'] >= 60 and z['L'] > log(z['q']) / DELTA))
num['XMainSixty'] = str(sum(1 for z in main if z['L'] >= 60))
num['XPairs'] = str(len(C['pairs'])); num['XTq'] = str(len(C['windows'])); num['XWmax'] = fmt(max(C['windows'].values())); num['XLcomplete'] = str(C['lmax'])
assert C['open'] == 0 and A['stats']['open'] == 0 and B['stats']['open'] == 0 and C['done'] == len(C['windows'])
pc = defaultdict(int)
for z in new: pc[(z['L'], z['k'])] += 1
assert dict(pc) == {(65, 41): 64, (149, 94): 8}
num['XNewA'] = '64'; num['XNewB'] = '8'; num['XNewMaxRatio'] = f"{max(z['min']/z['q'] for z in new):.0f}"
# threshold of the 300q window
num['XThresh'] = f"{math.log2(3 + 1/300):.4f}"
# Belaga--Mignotte comparison (q <= 19999)
bm = [z for z in cyc if z['q'] <= 19999]; zm = [z for z in bm if z['L'] == math.ceil(z['k'] * math.log2(3))]
num['XBMours'] = fmt(len(bm)); num['XBMzero'] = fmt(len(zm)); num['XBMdiff'] = str(42765 - len(bm))
assert len(zm) == 3224
# ---- model (Exp 11): expected number Prim(L,k) phi(q) / Delta
LM = 400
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
S = {False: np.zeros((LM + 1, LM + 1)), True: np.zeros((LM + 1, LM + 1))}
for q in QS:
    a = np.ones(LM + 1, dtype=np.int64); b = np.ones(LM + 1, dtype=np.int64)
    for i in range(1, LM + 1): a[i] = a[i-1] * 2 % q; b[i] = b[i-1] * 3 % q
    S[q > 30000] += (a[:, None] == b[None, :]) * phi(q)
mainpairs = [(L, k) for L in range(2, LM + 1) for k in [int(mp.floor(L * mp.log(2) / mp.log(3)))] if k >= 1]
assert all(3**k < 2**L < 3**(k + 1) for L, k in mainpairs)
def pred(L, k, half): return float(mpf(prim(L, k)) * mpf(S[half][L, k]) / mpf(2**L - 3**k))
bins = [(2, 20), (21, 40), (41, 60), (61, 100), (101, 200), (201, 400)]
rows = []; tot = [0, 0, 0, 0]
for lo, hi in bins:
    r = []
    for half in (False, True):
        P = sum(pred(L, k, half) for L, k in mainpairs if lo <= L <= hi)
        O = sum(1 for z in main if lo <= z['L'] <= hi and (z['q'] > 30000) == half)
        r += [P, O]
    rows.append((lo, hi, r)); tot = [t + x for t, x in zip(tot, r)]
assert sum(1 for z in main if z['L'] > LM) == 0
with open('tables/exp11.tex', 'w') as f:
    f.write('\\begin{tabular}{lrrrrrr}\n\\toprule\n & \\multicolumn{2}{c}{$q<30000$} & \\multicolumn{2}{c}{$30000<q<60000$} & \\multicolumn{2}{c}{all}\\\\\n$L$ & model & found & model & found & model & found\\\\\n\\midrule\n')
    for lo, hi, r in rows:
        f.write(f'${lo}$--${hi}$ & {r[0]:.1f} & {r[1]} & {r[2]:.1f} & {r[3]} & {r[0]+r[2]:.1f} & {r[1]+r[3]} \\\\\n')
    f.write(f'\\midrule\nall & {tot[0]:.1f} & {tot[1]} & {tot[2]:.1f} & {tot[3]} & {tot[0]+tot[2]:.1f} & {tot[1]+tot[3]} \\\\\n\\bottomrule\n\\end{{tabular}}\n')
assert tot[1] + tot[3] == len(main)
num['XModMain'] = f'{tot[0]+tot[2]:.1f}'; num['XModRatio'] = f'{len(main)/(tot[0]+tot[2]):.3f}'
num['XModHold'] = f'{tot[2]:.1f}'; num['XObsHold'] = str(tot[3]); num['XModLong'] = f'{rows[-1][2][0]+rows[-1][2][2]:.1f}'
chi = sum((r[0] + r[2] - r[1] - r[3])**2 / (r[0] + r[2]) for lo, hi, r in rows[:-1]); num['XChi'] = f'{chi:.1f}'; num['XChiDf'] = str(len(rows) - 1)
# ---- Exp 13 table (from the output of exp13_size_correction.py 60000 150 2000)
out = subprocess.run([sys.executable, 'scripts/exp13_size_correction.py', '60000', '150', '2000'], capture_output=True, text=True).stdout
lines = [re.findall(r'[-+]?\d*\.?\d+(?:e[-+]?\d+)?', l) for l in out.splitlines() if l.startswith('min/q')]
vals = [(float(l[0]), float(l[1]), float(l[2]), float(l[3])) for l in lines]
grp = [(0, 1e-3, '$<0.001$'), (1e-3, 1e-2, '$0.001$--$0.01$'), (1e-2, 0.1, '$0.01$--$0.1$'), (0.1, 1, '$0.1$--$1$'), (1, 10, '$1$--$10$'), (10, 1e9, '$>10$')]
with open('tables/exp13.tex', 'w') as f:
    f.write('\\begin{tabular}{lrrr}\n\\toprule\n$\\min/q$ & found & model & ratio\\\\\n\\midrule\n')
    for lo, hi, name in grp:
        O = sum(v[2] for v in vals if lo <= v[0] and v[1] <= hi); P = sum(v[3] for v in vals if lo <= v[0] and v[1] <= hi)
        f.write(f'{name} & {O:.0f} & {P:.0f} & {O/P:.2f} \\\\\n')
    O = sum(v[2] for v in vals); P = sum(v[3] for v in vals)
    f.write(f'\\midrule\nall & {O:.0f} & {P:.0f} & {O/P:.2f} \\\\\n\\bottomrule\n\\end{{tabular}}\n')
num['XAllObs'] = fmt(int(O)); num['XAllMod'] = fmt(int(round(P))); num['XAllRatio'] = f'{O/P:.2f}'
# ---- census table
def row(name, s): 
    return f"{name} & {len(s)} & {max(z['L'] for z in s)} & {sum(1 for z in s if z['excess']>0)} & {max(z['excess'] for z in s):+.2f} \\\\\n"
with open('tables/census.tex', 'w') as f:
    f.write('\\begin{tabular}{lrrrc}\n\\toprule\nrange & cycles & longest $L$ & excess $>0$ & maximal excess\\\\\n\\midrule\n')
    f.write(row('all cycles found', cyc)); f.write(row('$k=\\lfloor L\\gamma\\rfloor$ (Conjecture~\\ref{conj:entropy})', main))
    f.write(row('\\quad of these, $L\\ge60$', [z for z in main if z['L'] >= 60])); f.write(row('$0.62\\le k/L<\\gamma$ (Conjecture~\\ref{conj:entropy_uniform})', unif))
    f.write('\\bottomrule\n\\end{tabular}\n')
with open('tables/numbers_3xq.tex', 'w') as f:
    f.write('% generated by scripts/make_threexq_numbers.py -- do not edit\n')
    for k_, v in num.items(): f.write(f'\\newcommand{{\\d{k_}}}{{{v}}}\n')
for k_, v in num.items(): print(k_, v)
print(open('tables/exp11.tex').read()); print(open('tables/exp13.tex').read()); print(open('tables/census.tex').read())
