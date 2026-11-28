"""Table and number macros for Experiment 21 (pre-registered block-randomised null models).
Input: data/exp21_config.json, data/exp21_results.json, data/exp21_summary.json (written by exp21_nullmodel.py summary).
Output: tables/exp21.tex, tables/numbers_exp21.tex.   Usage (project root): python scripts/make_exp21_table.py"""
import json, math
cfg = json.load(open('data/exp21_config.json')); res = json.load(open('data/exp21_results.json'))
S = json.load(open('data/exp21_summary.json'))
RANGES = cfg['ranges']; primes = {int(k): v for k, v in cfg['primes'].items()}
X = {(r['model'], r['J'], r['q']): r['rho'] / math.sqrt(r['q']) for r in res}
assert len(X) == 5200 and len(res) == 5200
def mean(m, J, lo): return sum(X[(m, J, q)] for q in primes[lo]) / len(primes[lo])
CLS = {'reproduces': 'yes', 'does not reproduce': 'no', 'unclear': 'unclear'}
NAME = {'A': 'A (kept, indep.)', 'B': 'B (broken, perm.)', 'C': 'C (kept, perm.)', 'D': 'D (broken, indep.)'}
rows = [('$T_q$', '', [mean('T', 0, lo) for lo in RANGES], S['point']['GT'], '')]
G = {}
for m in 'ACBD':
    for J in (1, 4, 16):
        v = [mean(m, J, lo) for lo in RANGES]; G[(m, J)] = v[-1] - v[0]
        rows.append((NAME[m] if J == 1 else '', str(J), v, G[(m, J)], CLS[S['classification'][f'{m}{J}']]))
with open('tables/exp21.tex', 'w') as f:
    f.write('\\begin{tabular}{llrrrrrl}\n\\toprule\n')
    def span(lo):
        a, b = min(primes[lo]), max(primes[lo]); e = int(math.floor(math.log10(a)))
        if b / a > 1.1: return f'$q={a / 10**e:.1f}$--${b / 10**e:.1f}\\cdot10^{{{e}}}$'
        return f'$q\\approx{a / 10**e:.2f}\\cdot10^{{{e}}}$'
    f.write('model & $J$ & ' + ' & '.join(span(lo) for lo in RANGES) + ' & $G$ & reproduces $T_q$\\\\\n\\midrule\n')
    for i, (name, J, v, g, c) in enumerate(rows):
        if i in (1, 7): f.write('\\midrule\n')
        fm = lambda x: f'{x:.2f}' if x >= 0 else f'$-${-x:.2f}'
        f.write(f'{name} & {J} & ' + ' & '.join(fm(x) for x in v) + f' & {fm(g)} & {c}\\\\\n')
    f.write('\\bottomrule\n\\end{tabular}\n')
kept = [G[(m, J)] for m in 'AC' for J in (1, 4, 16)]; broken = [G[(m, J)] for m in 'BD' for J in (1, 4, 16)]
lo_gt, hi_gt = S['ci95']['GT']
num = {'dXxiGT': f"{S['point']['GT']:.1f}", 'dXxiGTlo': f'{lo_gt:.1f}', 'dXxiGThi': f'{hi_gt:.1f}',
       'dXxiGkeptMin': f'{min(kept):.1f}', 'dXxiGkeptMax': f'{max(kept):.1f}',
       'dXxiGbrokenMin': f'{min(broken):.1f}', 'dXxiGbrokenMax': f'{max(broken):.1f}', 'dXxiS': str(cfg['S']),
       'dXxiNmin': str(min(r['nsel'] for r in res)), 'dXxiNmax': str(max(r['nsel'] for r in res)), 'dXxiRuns': str(len(res))}
with open('tables/numbers_exp21.tex', 'w') as f:
    for k, v in num.items(): f.write(f'\\newcommand{{\\{k}}}{{{v}}}\n')
print(open('tables/exp21.tex').read()); print(num)
print('classification', S['classification']); print('contrast', S['contrast'])
