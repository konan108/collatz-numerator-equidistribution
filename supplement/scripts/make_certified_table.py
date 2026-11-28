"""Table of certified lower bounds (data/certified_lower_bounds.json -> tables/certified.tex) and macros."""
import json, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "data", "certified_lower_bounds.json")))
g = math.log(2) / math.log(3)
kref = math.sqrt(g * g + (1 - g) ** 2)
rows = []
for p, v in d["results"].items():
    l, m = v["shortest_relation_1<=m<=l"]
    b = v["best"]
    rows.append((int(p), l, m, b["L"], b["lower_bound"]))
rows.sort(key=lambda x: -x[4])
with open(os.path.join(ROOT, "tables", "certified.tex"), "w") as f:
    f.write("\\begin{tabular}{rrrrr}\n\\toprule\n$p$ & $l$ & $m$ & $m/l$ & certified lower bound for $\\rho(M_r|_V)/(1+r)$ (at $L$)\\\\\n\\midrule\n")
    for p, l, m, L, lb in rows:
        f.write(f"{p} & {l} & {m} & {m/l:.3f} & ${math.floor(lb*1000)/1000:.3f}$ \\quad ($L={L}$)\\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n")
mx = {p: lb for p, l, m, L, lb in rows}
with open(os.path.join(ROOT, "tables", "numbers_certified.tex"), "w") as f:
    f.write(f"\\newcommand{{\\dCertLmax}}{{{d['Lmax']}}}\n")
    f.write(f"\\newcommand{{\\dCertTwoSixNineNine}}{{{math.floor(mx[2699]*1000)/1000:.3f}}}\n")
    f.write(f"\\newcommand{{\\dCertEightSixZeroNine}}{{{math.floor(mx[8609]*1000)/1000:.3f}}}\n")
    f.write(f"\\newcommand{{\\dKref}}{{{kref:.4f}}}\n")
print(rows)
