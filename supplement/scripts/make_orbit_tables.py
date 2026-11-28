"""Tables for Experiments 16 and 18 (orbit statistics of T_q and of randomised maps).
Usage (project root): python scripts/make_orbit_tables.py  -> tables/exp16.tex, tables/exp18.tex"""
import json, math
d = json.load(open('data/exp16_results.json'))['cases']
rows = []
for qlo in (2500, 10000, 40000, 160000):
    r = d[f'real      q~{qlo}']; s = d[f'surrogate q~{qlo} W=0.5']
    qm = sum(q for q, _ in r['cycle_lengths']) / len(r['cycle_lengths']); sq = math.sqrt(qm)
    rows.append((qm, r['maps'], r['mean'], s['mean'], sq))
with open('tables/exp16.tex', 'w') as f:
    f.write('\\begin{tabular}{rr rrr rrr}\n\\toprule\n & & \\multicolumn{3}{c}{$T_q$} & \\multicolumn{3}{c}{randomised}\\\\\n'
            'mean $q$ & maps & $\\rho/\\sqrt q$ & $\\mu/\\sqrt q$ & $\\lambda/\\sqrt q$ & $\\rho/\\sqrt q$ & $\\mu/\\sqrt q$ & $\\lambda/\\sqrt q$\\\\\n\\midrule\n')
    for qm, m, a, b, sq in rows:
        f.write(f'{qm:,.0f}'.replace(',', '\\,') + f' & {m} & ' + ' & '.join(f'{v:.2f}' for v in a + b) + '\\\\\n')
    f.write('\\bottomrule\n\\end{tabular}\n')
e = json.load(open('data/exp18_results.json'))
lab = [('real', '$T_q$'), ('F11 A kept, injective', 'congruence kept, injective'), ('F10 A kept, merged', 'congruence kept, merged'),
       ('F01 A broken, injective', 'congruence broken, injective'), ('F00 A broken, merged', 'congruence broken, merged')]
with open('tables/exp18.tex', 'w') as f:
    f.write('\\begin{tabular}{l rr rr}\n\\toprule\n & \\multicolumn{2}{c}{$q\\approx10^4$} & \\multicolumn{2}{c}{$q\\approx4\\cdot10^4$}\\\\\n'
            'family & $\\mu/\\sqrt q$ & $\\lambda/\\sqrt q$ & $\\mu/\\sqrt q$ & $\\lambda/\\sqrt q$\\\\\n\\midrule\n')
    for key, name in lab:
        cells = []
        for qlo in (10000, 40000):
            x = e[f'q~{qlo} {key}']; cells += [f"{x['mean'][1]:.2f}$\\pm${x['se'][1]:.2f}", f"{x['mean'][2]:.2f}$\\pm${x['se'][2]:.2f}"]
        f.write(name + ' & ' + ' & '.join(cells) + '\\\\\n')
    f.write('\\bottomrule\n\\end{tabular}\n')
    viol = sum(x['congruence_violations'] for x in e.values())
print(open('tables/exp16.tex').read()); print(open('tables/exp18.tex').read()); print('violations', viol)
