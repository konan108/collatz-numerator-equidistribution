"""Number macros for Observation (Experiment 22b) from data/exp22b_summary.json and the raw data."""
import json, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = json.load(open(os.path.join(ROOT, "data", "exp22b_summary.json")))
L = json.load(open(os.path.join(ROOT, "data", "exp22b_moduli.json")))
h2 = s["H2"]; h1 = s["H1"]; de = s["descriptive"]
def f(x, n=3): return f"{x:.{n}f}"
pv = h2["sign_test_p"]; e = math.floor(math.log10(pv)); man = pv / 10**e
macros = {
    "dXxiibPairs": str(h2["pairs_used"]),
    "dXxiibPos": str(h2["positive"]),
    "dXxiibMedD": f(h2["median_diff"]),
    "dXxiibP": f"{man:.1f}\\cdot10^{{{e}}}",
    "dXxiibSmed": f(de["H2_residual_S_median_q90_max"][0]),
    "dXxiibSmax": f(de["H2_residual_S_median_q90_max"][2]),
    "dXxiibCmed": f(de["H2_residual_C_median_q90_max"][0]),
    "dXxiibCmax": f(de["H2_residual_C_median_q90_max"][2]),
    "dXxiibKref": f(h1["kref_gamma"]),
    "dXxiibRone": f(h1["median_residual"]["R1"], 4),
    "dXxiibRfour": f(h1["median_residual"]["R4"], 4),
}
# resolved / unresolved pairs (descriptive, not part of the pre-specified rule)
M = {}
for line in open(os.path.join(ROOT, "data", "exp22b_main.jsonl")):
    o = json.loads(line); M[o["key"]] = o
D = [M[f"H2S:{s_}"]["recs"][0]["kappa_new"] - M[f"H2C:{c_}"]["recs"][0]["kappa_new"] for s_, c_ in L["H2_pairs"]]
Cmax = max(M[f"H2C:{c_}"]["recs"][0]["kappa_new"] for _, c_ in L["H2_pairs"])
macros["dXxiibBig"] = str(sum(d > 0.01 for d in D))
macros["dXxiibNeg"] = str(sum(d < -0.01 for d in D))
macros["dXxiibSmall"] = str(sum(abs(d) <= 0.01 for d in D))
macros["dXxiibCtrlMax"] = f(Cmax)
with open(os.path.join(ROOT, "tables", "numbers_exp22b.tex"), "w") as out:
    for k, v in macros.items():
        out.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
print(macros)
