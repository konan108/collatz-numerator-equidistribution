"""
Numbers and tables for the sections of layer_c.tex added in v18.4:
  Experiment 5 (k away from floor(L*gamma), incl. Delta < 0), Experiment 7 (cycles of 3x+q),
  and the class-0 mechanism.   Output: tables/numbers_extra.tex, tables/exp5.tex, tables/exp7.tex
Input: data/exp5_primitive.json (scripts/analyse_exp5.py), data/exp7_results.json (scripts/exp7_3xq.py),
       data/class0_mechanism.json (scripts/class0_mechanism.py)
"""
import json, math, os, statistics as st
from sympy import divisors
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMMA = math.log(2) / math.log(3)
h = lambda x: -x * math.log2(x) - (1 - x) * math.log2(1 - x)
sg = lambda x: f"{x:+.2f}".replace("-", "{-}")
M = {}

# ---- constants -------------------------------------------------------------------------
delta = (1 - h(GAMMA)) * math.log(2)
M["dDelta"] = f"{delta:.4f}"; M["dInvDelta"] = f"{1/delta:.1f}"

# ---- Experiment 5 --------------------------------------------------------------------------
E5 = json.load(open(os.path.join(ROOT, "data/exp5_primitive.json")))
M["dEvN"] = len(E5); M["dEvLmin"] = min(r["L"] for r in E5); M["dEvLmax"] = max(r["L"] for r in E5)
M["dEvExceed"] = sum(r["log_g_over_N"] > 0 for r in E5)
worst = sorted(E5, key=lambda r: -r["log_g_over_N"])[:2]
M["dEvMax"] = sg(worst[0]["log_g_over_N"]); M["dEvMaxL"] = worst[0]["L"]; M["dEvMaxK"] = worst[0]["k"]
M["dEvMaxQ"] = worst[0]["Delta"] // worst[0]["g_prim"]
M["dEvSecL"] = worst[1]["L"]; M["dEvSecK"] = worst[1]["k"]; M["dEvSecQ"] = worst[1]["Delta"] // worst[1]["g_prim"]
M["dEvSec"] = sg(worst[1]["log_g_over_N"])
# p-values (union bound over divisors d >= g* of Delta)
ps = []
for r in E5:
    cl = r["N_prim"] / r["L"]
    ps.append(min(1.0, sum(cl / d for d in divisors(r["Delta"]) if d >= r["g_prim"])))
M["dEvPfive"] = sum(p < 0.05 for p in ps); M["dEvPone"] = sum(p < 0.01 for p in ps)
M["dEvPexp"] = f"{0.05 * len(ps):.1f}"; M["dEvPoneExp"] = f"{0.01 * len(ps):.1f}"
rows = []
for dk in sorted({r["dk"] for r in E5}):
    v = [r for r in E5 if r["dk"] == dk]
    x = [r["log_g_over_N"] for r in v]
    rows.append(f"${dk:+d}$ & {len(v)} & {sum(t > 0 for t in x)} & {sg(max(x))} & "
                f"{sum(r['log_Delta_over_N'] for r in v) / len(v):.1f} \\\\")
open(os.path.join(ROOT, "tables/exp5.tex"), "w").write(
    "\\begin{tabular}{rrrcc}\n\\toprule\n"
    "$k-\\lfloor L\\gamma\\rfloor$ & pairs & $g^{*}>N^{\\mathrm{prim}}$ & max excess & mean deficit \\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

# ---- Experiment 7 -----------------------------------------------------------------------------
R7 = json.load(open(os.path.join(ROOT, "data/exp7_results.json")))
R = json.load(open(os.path.join(ROOT, "data/exp8_results_1_30000.json")))        # complete census (Experiment 8)
C = R["cycles"]
assert {(c["q"], c["min"], c["L"], c["k"]) for c in C} == {(c["q"], c["min"], c["L"], c["k"]) for c in R7["cycles"]}
assert R["stats"]["open"] == 0 and R["stats"]["joined"] == 0 and R["stats"]["late_cycles"] == 0
fmt = lambda n: f"{n:,}".replace(",", "\\,")
M["dQforeignIn"] = fmt(R["stats"]["foreign_in"]); M["dQforeignOut"] = R["stats"]["foreign_out"]
M["dQleft"] = fmt(R["stats"]["foreign_in"] + R["stats"]["foreign_out"])
M["dQn"] = len(R["done_q"]); M["dQmax"] = max(R["done_q"]); M["dQxf"] = R["xfactor"]
M["dQcycles"] = len(C); M["dQunres"] = fmt(R7["unresolved"])
M["dQLmax"] = max(c["L"] for c in C)
main = [c for c in C if c["main"] and c["L"] >= 60]
M["dQmainN"] = len(main); M["dQmainLmax"] = max(c["L"] for c in main)
m1 = max(main, key=lambda c: c["excess"])
M["dQmainEx"] = sg(m1["excess"]); M["dQmainExL"] = m1["L"]; M["dQmainExQ"] = m1["q"]
rr = max(main, key=lambda c: c["L"] / math.log(c["q"]))
M["dQmainRatio"] = f"{rr['L'] / math.log(rr['q']):.1f}"; M["dQmainRatioQ"] = rr["q"]; M["dQmainRatioL"] = rr["L"]
pos = [c for c in C if c["excess"] > 0]
M["dQpos"] = len(pos)
top = max(C, key=lambda c: c["excess"])
M["dQallEx"] = sg(top["excess"]); M["dQallExL"] = top["L"]; M["dQallExK"] = top["k"]; M["dQallExQ"] = top["q"]
M["dQnonmainN"] = sum(1 for c in C if not c["main"])
def in_main(c): return 3**c["k"] < 2**c["L"] < 3**(c["k"] + 1)                 # k = floor(L*gamma), exact
def in_unif(c): return 100 * c["k"] >= 62 * c["L"] and 3**c["k"] < 2**c["L"]      # 0.62 <= k/L < gamma, exact
mainA = [c for c in C if in_main(c)]; unif = [c for c in C if in_unif(c)]
assert all(c["main"] == in_main(c) for c in C)
M["dQmainAll"] = len(mainA); M["dQmainPos"] = sum(c["excess"] > 0 for c in mainA); M["dQmainExK"] = m1["k"]
M["dQunifN"] = len(unif); M["dQunifLmax"] = max(c["L"] for c in unif); M["dQunifPos"] = sum(c["excess"] > 0 for c in unif)
M["dQunifEx"] = sg(max(c["excess"] for c in unif))
rows = []
for name, sel in [("all cycles found", C), ("$k=\\lfloor L\\gamma\\rfloor$ (Conjecture~\\ref{conj:entropy})", mainA),
                  ("\\quad of these, $L\\ge60$", main),
                  ("$0.62\\le k/L<\\gamma$ (Conjecture~\\ref{conj:entropy_uniform})", unif)]:
    rows.append(name + f" & {len(sel)} & {max(c['L'] for c in sel)} & {sum(c['excess'] > 0 for c in sel)} & "
                + sg(max(c['excess'] for c in sel)) + " \\\\")
open(os.path.join(ROOT, "tables/exp7.tex"), "w").write(
    "\\begin{tabular}{lrrrc}\n\\toprule\nrange & cycles & longest $L$ & excess $>0$ & maximal excess\\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

# ---- class-0 mechanism ----------------------------------------------------------------------------
C0 = json.load(open(os.path.join(ROOT, "data/class0_mechanism.json")))
dv = [r for r in C0 if r["type"] == "divides"]; ct = [r for r in C0 if r["type"] == "control"]
pdv = [r for r in dv if r["sd_over_sqrt_mean"] < 1.5]; pct = [r for r in ct if r["sd_over_sqrt_mean"] < 1.5]   # Poisson regime
rms = lambda xs: math.sqrt(sum(x * x for x in xs) / len(xs))
M["dMechN"] = len(dv); M["dMechCtlN"] = len(ct)
M["dMechTop"] = sum(r["top"] for r in dv); M["dMechBot"] = sum(r["bottom"] for r in dv)
M["dMechCtlTop"] = sum(r["top"] for r in ct); M["dMechCtlBot"] = sum(r["bottom"] for r in ct)
M["dMechPoisN"] = len(pdv); M["dMechPoisCtlN"] = len(pct)
M["dMechRms"] = f"{rms([r['z0'] for r in pdv]):.1f}"
M["dMechRmsSqrtL"] = f"{rms([r['z0'] / math.sqrt(r['L']) for r in pdv]):.2f}"
M["dMechCtlRms"] = f"{rms([r['z0'] for r in pct]):.1f}"
M["dMechCtlRmsSqrtL"] = f"{rms([r['z0'] / math.sqrt(r['L']) for r in pct]):.2f}"

# ---- run counts of the extremal primitive sequences (data/extremal) ------------------------------------
import glob, random
def n_runs(mask, L):
    w = [(mask >> i) & 1 for i in range(L)]
    return sum(1 for i in range(L) if w[i] == 1 and w[i - 1] == 0)        # cyclic runs of ones
zs = []; hits = 0
for f in sorted(glob.glob(os.path.join(ROOT, "data/extremal/extremal_L*.json"))):
    d = json.load(open(f)); L, k, N = d["L"], d["k"], d["N"]
    rnd = random.Random(L); samp = []
    for _ in range(4000):
        S_ = set(rnd.sample(range(L), k)); samp.append(sum(1 for i in S_ if (i - 1) % L not in S_))
    mu = sum(samp) / len(samp); sd = (sum((x - mu) ** 2 for x in samp) / len(samp)) ** 0.5
    seen = set()
    for ds, v in d["divisors"].items():
        if int(ds) < math.sqrt(N): continue
        for c in v["classes"]:
            if c["primitive"] and c["mask"] not in seen:
                seen.add(c["mask"]); zs.append((n_runs(c["mask"], L) - mu) / sd)
mz = sum(zs) / len(zs); sz = (sum((x - mz) ** 2 for x in zs) / len(zs)) ** 0.5
M["dRunN"] = len(zs); M["dRunMean"] = sg(mz); M["dRunStd"] = f"{sz:.2f}"

# ---- uniform form of the conjecture ---------------------------------------------------------------------
M["dUnifEps"] = f"{(1 - h(0.62)) * math.log(2):.4f}"
M["dUnifLmin"] = min(L for L in range(4, 400) if all(int(Mm * GAMMA) / Mm >= 0.62 for Mm in range(L, 2000)))

# ---- spectral gap (Theorem thm:fixed_d) -----------------------------------------------------------------
G = json.load(open(os.path.join(ROOT, "data/spectral_gap.json")))
r_ = GAMMA / (1 - GAMMA)
M["dGapN"] = len(G); M["dGapPmax"] = max(x["p"] for x in G); M["dGapGrid"] = 49
M["dGapMin"] = f"{min(x['kappa'] for x in G):.3f}"; gm = max(G, key=lambda x: x["kappa"])
M["dGapMax"] = f"{gm['kappa']:.3f}"; M["dGapArg"] = gm["p"]
GB = [x["kappa"] for x in G if x["p"] >= 100]
M["dGapMinB"] = f"{min(GB):.3f}"; M["dGapMaxB"] = f"{max(GB):.3f}"
M["dGapRandom"] = f"{math.sqrt(1 + r_ * r_) / (1 + r_):.3f}"
M["dFullProb"] = f"{math.exp(-json.load(open(os.path.join(ROOT, 'tables/summary.json')))['full_expected_rot']):.2f}"

# ---- Experiment 9 (spectral gap, larger range, three radii, composite moduli) -------------------------------
E9 = json.load(open(os.path.join(ROOT, "data/exp9_results_partial.json")))
P1 = [x for x in E9 if x["kind"] == "prime" and x["r_over_rgamma"] == 1.0]
M["dNineN"] = len(P1); M["dNinePmax"] = max(x["d"] for x in P1); M["dNineAllTo"] = 599
M["dNineMin"] = f"{min(x['kappa'] for x in P1):.3f}"; M["dNineMax"] = f"{max(x['kappa'] for x in P1):.3f}"
M["dNineMaxB"] = f"{max(x['kappa'] for x in P1 if x['d'] >= 100):.3f}"
M["dNineMeanHi"] = f"{st.mean(x['kappa'] for x in P1 if x['d'] >= 600):.3f}"
M["dNineMeanLo"] = f"{st.mean(x['kappa'] for x in P1 if x['d'] < 100):.3f}"
for tag, rr in (("Lo", 0.9), ("Hi", 1.1)):
    s_ = [x for x in E9 if x["kind"] == "prime" and x["r_over_rgamma"] == rr]
    M["dNineR" + tag + "Max"] = f"{max(x['kappa'] for x in s_):.3f}"; M["dNineR" + tag + "MaxB"] = f"{max(x['kappa'] for x in s_ if x['d'] >= 100):.3f}"
CO = [x for x in E9 if x["kind"] == "composite"]; pk = {x["d"]: x["kappa"] for x in P1}
from sympy import primefactors, n_order
exc = [(x["kappa"] - max(pk[q] for q in primefactors(x["d"])), x["d"]) for x in CO]
M["dNineCompN"] = len(CO); M["dNineCompAbove"] = sum(e > 1e-3 for e, _ in exc)
M["dNineCompExc"] = f"{max(exc)[0]:.3f}"; M["dNineCompExcD"] = max(exc)[1]
M["dNineCompMax"] = f"{max(x['kappa'] for x in CO):.3f}"
M["dGapC"] = f"{-math.log(max(x['kappa'] for x in E9)):.2f}"

# ---- Experiment 10 (swap cubes) -----------------------------------------------------------------------------
E10 = json.load(open(os.path.join(ROOT, "data/exp10_results.json"))); T = E10["rows"]
M["dTenN"] = fmt(len(T)); M["dTenRmax"] = E10["rmax"]; M["dTenLmin"] = min(E10["done_L"]); M["dTenLmax"] = max(E10["done_L"])
TI = [x for x in T if x["cap"] >= 8 and x["cap"] == int(x["log2p"])]
M["dTenInfN"] = fmt(len(TI)); M["dTenInfPairs"] = len({(x["L"], x["p"]) for x in TI})
M["dTenReal"] = f"{st.mean(x['g_real'] / x['cap'] for x in TI):.2f}"; M["dTenCtrl"] = f"{st.mean(x['g_ctrl'] / x['cap'] for x in TI):.2f}"
TH = [x for x in T if x["cube_expected"] >= 5]
zs10 = [((x["cube_hits"] - x["cube_expected"]) / math.sqrt(x["cube_expected"]), x["p"]) for x in TH]
_h = {}
def hidx(p_):
    if p_ not in _h: _h[p_] = (p_ - 1) // math.lcm(n_order(2, p_), n_order(3, p_))
    return _h[p_]
full = [z for z, p_ in zs10 if hidx(p_) == 1]; prop = [z for z, p_ in zs10 if hidx(p_) >= 3]
M["dTenHitN"] = fmt(len(TH)); M["dTenZmean"] = sg(st.mean(z for z, _ in zs10)); M["dTenZsd"] = f"{st.pstdev([z for z, _ in zs10]):.2f}"
M["dTenZsdFull"] = f"{st.pstdev(full):.2f}"; M["dTenZsdProp"] = f"{st.pstdev(prop):.2f}"
M["dTenOut"] = sum(abs(z) > 4 for z, _ in zs10); M["dTenOutProp"] = sum(abs(z) > 4 and hidx(p_) >= 2 for z, p_ in zs10)
M["dTenZmax"] = f"{max(abs(z) for z, _ in zs10):.1f}"
TS = [x for x in T if x["cube_expected"] < 0.5]
M["dTenRareN"] = fmt(len(TS)); M["dTenRareHits"] = sum(x["cube_hits"] for x in TS); M["dTenRareExp"] = f"{sum(x['cube_expected'] for x in TS):.0f}"
open(os.path.join(ROOT, "tables/numbers_extra.tex"), "w").write(
    "% generated by scripts/make_layer_c_extra.py -- do not edit\n"
    + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
for k, v in M.items(): print(f"{k:18} {v}")
