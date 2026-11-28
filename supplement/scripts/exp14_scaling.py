"""
EXPERIMENT 14 -- ratio found/model for the cycles of T_q as a function of u = L/sqrt(q).
Model (eq:model): expected number of cycles of T_q with parameters (L,k) = C(L,k)/(L Delta) * phi(q) for q | Delta
(non-primitive classes neglected, which matters only for L < 10).  Census: Experiments 8 and 12, q < 60000,
L <= 3000; for k/L < 0.62 the census is complete for all L (Lemma lem:window), for k/L >= 0.62 for L <= 1000.
Usage (project root):  python scripts/exp14_scaling.py [--recompute]
Output: data/exp14_pred_obs.npz, figures/scaling.pdf, tables/exp14.tex, printed table.
"""
import json, math, sys, numpy as np
from math import gcd, log
QB = [1, 30, 100, 300, 1000, 2000, 4000, 8000, 15000, 30000, 60000]; KB = [0, 0.45, 0.55, 0.62, 1.0]; LM = 3000
def compute():
    from scipy.special import gammaln
    cyc = []
    for f in ('data/exp8_results_1_30000.json', 'data/exp8_results_30001_60000.json'): cyc += json.load(open(f))['cycles']
    cyc += [z for z in json.load(open('data/exp12_results_1_59999_L1000.json'))['cycles'] if z['min'] > 300 * z['q']]
    def phi(n):
        r = n; p = 2; m = n
        while p * p <= m:
            if m % p == 0:
                while m % p == 0: m //= p
                r -= r // p
            p += 1
        if m > 1: r -= r // m
        return r
    Ls = np.arange(LM + 1)[:, None].astype(float); ks = np.arange(LM + 1)[None, :].astype(float)
    with np.errstate(all='ignore'):
        lc = gammaln(Ls + 1) - gammaln(ks + 1) - gammaln(np.maximum(Ls - ks, 0) + 1); r = ks * log(3) - Ls * log(2)
        M = np.where((ks >= 1) & (ks < Ls) & (r < 0), np.exp(lc - np.log(np.maximum(Ls, 1)) - Ls * log(2) - np.log1p(-np.exp(np.minimum(r, -1e-12)))), 0.0)
        frac = np.where(Ls > 0, ks / np.maximum(Ls, 1), 0)
    Mk = [np.where((frac >= KB[i]) & (frac < KB[i + 1]), M, 0) for i in range(4)]
    NQ = len(QB) - 1; pred = np.zeros((NQ, 4, LM + 1)); obs = np.zeros((NQ, 4, LM + 1))
    for q in range(1, 60000):
        if gcd(q, 6) != 1: continue
        qi = np.searchsorted(QB, q, side='right') - 1; ph = phi(q)
        if q == 1:
            for i in range(4): pred[qi, i] += Mk[i].sum(axis=1)
            continue
        first = np.full(q, -1, dtype=np.int64); x = 1; o = 0
        while first[x] < 0: first[x] = o; x = x * 3 % q; o += 1
        a = np.ones(LM + 1, dtype=np.int64)
        for i in range(1, LM + 1): a[i] = a[i - 1] * 2 % q
        k0 = first[a]; L = np.arange(LM + 1)
        for j in range(0, LM // o + 1):
            k = k0 + j * o; m = (k0 >= 0) & (k >= 1) & (k < L)
            if not m.any():
                if j > 0: break
                continue
            for i in range(4): pred[qi, i, L[m]] += ph * Mk[i][L[m], k[m]]
    for z in cyc:
        if z['L'] <= LM:
            obs[np.searchsorted(QB, z['q'], side='right') - 1, np.searchsorted(KB, z['k'] / z['L'], side='right') - 1, z['L']] += 1
    np.savez_compressed('data/exp14_pred_obs.npz', pred=pred, obs=obs, qb=np.array(QB), kb=np.array(KB))
if '--recompute' in sys.argv: compute()
D = np.load('data/exp14_pred_obs.npz'); pred, obs = D['pred'], D['obs']; NQ = len(QB) - 1
qmid = [math.sqrt(QB[i] * QB[i + 1]) for i in range(NQ)]
UB = [0, 0.25, 0.5, 1, 2, 3, 4, 6, 8, 12, 16, 24]
LMK = [LM, LM, LM, 1000]   # for k/L >= 0.62 the census is complete only for L <= 1000; longer L are not used
# u is computed with the geometric midpoint qmid of each range of q (binned u, not per q)
def binned(qis, ki, minp=15):
    us, rs, es = [], [], []
    for j in range(len(UB) - 1):
        P = O = 0.0; Uw = 0.0
        for qi in qis:
            s = math.sqrt(qmid[qi]); a = max(2, int(math.ceil(UB[j] * s))); b = min(LMK[ki] + 1, int(math.ceil(UB[j + 1] * s)))
            if b > a:
                p = pred[qi, ki, a:b]; P += p.sum(); O += obs[qi, ki, a:b].sum(); Uw += (p * np.arange(a, b) / s).sum()
        if P >= minp:
            us.append(Uw / P); rs.append(O / P); es.append(math.sqrt(max(O, 1)) / P)
    return np.array(us), np.array(rs), np.array(es)
QI = [i for i in range(NQ) if QB[i] >= 300]
# table: pooled ratios
names = ['$k/L<0.45$', '$0.45\\le k/L<0.55$', '$0.55\\le k/L<0.62$', '$k/L\\geq0.62$']
with open('tables/exp14.tex', 'w') as f:
    f.write('\\begin{tabular}{l' + 'r' * (len(UB) - 1) + '}\n\\toprule\n$u=L/\\sqrt q$ & ' +
            ' & '.join(f'{UB[j]:g}--{UB[j+1]:g}' for j in range(len(UB) - 1)) + '\\\\\n\\midrule\n')
    for ki in range(4):
        row = []
        for j in range(len(UB) - 1):
            P = O = 0.0
            for qi in QI:
                s = math.sqrt(qmid[qi]); a = max(2, int(math.ceil(UB[j] * s))); b = min(LMK[ki] + 1, int(math.ceil(UB[j + 1] * s)))
                if b > a: P += pred[qi, ki, a:b].sum(); O += obs[qi, ki, a:b].sum()
            row.append(f'{O/P:.2f}' if P >= 15 else '--')
        f.write(names[ki] + ' & ' + ' & '.join(row) + '\\\\\n')
    f.write('\\bottomrule\n\\end{tabular}\n')
print(open('tables/exp14.tex').read())
# figure
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'pdf.fonttype': 42, 'ps.fonttype': 42, 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#6b6a66',
                     'axes.labelcolor': '#2b2b29', 'xtick.color': '#55544f', 'ytick.color': '#55544f'})
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.7), sharey=True)
blues = ['#86b6ef', '#6da7ec', '#5598e7', '#3987e5', '#256abf', '#184f95', '#0d366b']
for c, qi in zip(blues, QI):
    u, r, e = binned([qi], 1)
    ax[0].errorbar(u, r, yerr=e, color=c, lw=1.5, marker='o', ms=3, capsize=0, elinewidth=0.8, label=f'$q\\approx{qmid[qi]:,.0f}$'.replace(',', '\\,'))
ax[0].set_title('(a) $0.45\\leq k/L<0.55$, by size of $q$', fontsize=9, loc='left', color='#2b2b29')
cats = ['#2a78d6', '#eb6834', '#1baf7a', '#c98500']; short = ['$k/L<0.45$', '$0.45$–$0.55$', '$0.55$–$0.62$', '$k/L\\geq0.62$']
for ki in range(4):
    u, r, e = binned(QI, ki)
    ax[1].errorbar(u, r, yerr=e, color=cats[ki], lw=1.5, marker='o', ms=3, capsize=0, elinewidth=0.8, label=short[ki])
ax[1].set_title('(b) all $q\\geq300$, by $k/L$', fontsize=9, loc='left', color='#2b2b29')
for a in ax:
    a.set_yscale('log'); a.set_ylim(0.008, 1.6); a.set_xlim(0, 24); a.axhline(1, color='#9a9994', lw=0.8, zorder=0)
    a.grid(axis='y', color='#e4e3df', lw=0.6); a.set_xlabel('$u=L/\\sqrt{q}$')
    a.legend(frameon=False, fontsize=7, loc='lower left')
ax[0].set_ylabel('found / model')
fig.tight_layout(); fig.savefig('figures/scaling.pdf'); fig.savefig('figures/scaling.png', dpi=150)
print('figure written')
