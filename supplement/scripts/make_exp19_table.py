"""Table and numbers for Experiment 19 from data/exp19_results_S20000_v2.json -> tables/exp19.tex, tables/numbers_exp19.tex"""
import json, math
R = json.load(open('data/exp19_results_S20000_v2.json'))
RANGES = [10000, 40000, 160000, 640000, 2560000, 10240000]
MAPS = ['real', 'randomised', 'F11 kept/injective', 'F10 kept/merged', 'F01 broken/injective', 'F00 broken/merged']
def ms(v):
    m = sum(v) / len(v); return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
rows = []
with open('tables/exp19.tex', 'w') as f:
    f.write('\\begin{tabular}{r rrrrrr}\n\\toprule\n$q\\approx$ & $T_q$ & randomised & kept, inj. & kept, merged & broken, inj. & broken, merged\\\\\n\\midrule\n')
    for lo in RANGES:
        cells = []
        for m in MAPS:
            v = [r['rho'] / math.sqrt(r['q']) for r in R if r['map'] == m and r['range'] == lo]
            a, s = ms(v); cells.append(f'{a:.1f}$\\pm${s:.1f}')
        e = int(math.floor(math.log10(lo * 1.07))); mant = lo * 1.07 / 10 ** e
        f.write(f'${mant:.1f}\\cdot10^{e}$ & ' + ' & '.join(cells) + '\\\\\n')
    f.write('\\bottomrule\n\\end{tabular}\n')
# paired cycle-length differences kept - broken within injectivity class
num = {}
for lo, tag in ((10000, 'Lo'), (10240000, 'Hi')):
    for a, b, t in (('F11 kept/injective', 'F01 broken/injective', 'I'), ('F10 kept/merged', 'F00 broken/merged', 'M')):
        A = {r['q']: r['lam'] / math.sqrt(r['q']) for r in R if r['map'] == a and r['range'] == lo}
        B = {r['q']: r['lam'] / math.sqrt(r['q']) for r in R if r['map'] == b and r['range'] == lo}
        d = [A[q] - B[q] for q in A]; m, s = ms(d); num[f'XnD{t}{tag}'] = f'{m:.1f}\\pm{s:.1f}'
nq = len({r['q'] for r in R}); num['XnPrimes'] = str(nq); num['XnRuns'] = f'{len(R):,}'.replace(',', '\\,')
num['XnOverflow'] = str(sum(r['overflow'] for r in R))
with open('tables/numbers_exp19.tex', 'w') as f:
    for k, v in num.items(): f.write(f'\\newcommand{{\\d{k}}}{{{v}}}\n')
print(open('tables/exp19.tex').read()); print(num)
