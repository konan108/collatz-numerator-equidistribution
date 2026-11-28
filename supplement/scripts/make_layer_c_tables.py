"""
Generates every number and table used in sections/layer_c.tex directly from the data.
Run from the project root:  python3 scripts/make_layer_c_tables.py
Input:  data/primitive_counts.json (built by scripts/primitive.py from all exact counts),
        data/class0_primitive.json (scripts/class0_primitive.py), data/exp3_results.json
Output: tables/*.tex, tables/numbers.tex (LaTeX macros), tables/summary.json
"""
import json, math, os, statistics as st
from sympy import isprime, divisors as sym_divisors

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "tables"), exist_ok=True)
GAMMA = math.log(2) / math.log(3)
h = lambda x: -x * math.log2(x) - (1 - x) * math.log2(1 - x)

def fmt_int(n):
    return "$" + f"{n:,}".replace(",", "\\,") + "$"

def quotients(L, k):
    D = 2**L - 3**k
    return [D // (2**(L // m) - 3**(k // m)) for m in sym_divisors(math.gcd(L, k)) if m > 1]

def main():
    P = json.load(open(os.path.join(ROOT, "data/primitive_counts.json")))
    main_s = [r for r in P if r["series"] == "main"]
    other = [r for r in P if r["series"] == "other_k"]
    S = {}

    # ---- Table 1: maximal gcd, L = 40..58, main series ---------------------------------
    rows = []
    for r in main_s:
        if r["L"] < 40: continue
        lD = math.log(r["Delta"]); gp = r["g_prim"]
        rows.append(f"{r['L']} & {r['k']} & {r['gcdLk']} & {fmt_int(r['Delta'] // r['g_all'])} & "
                    f"{fmt_int(r['Delta'] // gp)} & {(math.log(gp) / lD if gp > 1 else 0):.3f} & "
                    f"{math.log(r['N_prim']) / lD:.3f} \\\\")
    open(os.path.join(ROOT, "tables/maxgcd.tex"), "w").write(
        "\\begin{tabular}{rrrrrcc}\n\\toprule\n"
        "$L$ & $k$ & gcd & $\\Delt/g^{\\mathrm{all}}$ & $\\Delt/g^{*}$ & "
        "$\\log g^{*}/\\log\\Delt$ & $\\log N^{\\mathrm{prim}}/\\log\\Delt$\\\\\n\\midrule\n"
        + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # ---- headline numbers ---------------------------------------------------------------
    def excess(r, key):
        return math.log(r[key]) - math.log(r["N_prim"]) if r[key] > 1 else float("-inf")
    S["n_main"] = len(main_s); S["n_other"] = len(other); S["n_total"] = len(P)
    S["Lmin"] = min(r["L"] for r in main_s); S["Lmax"] = max(r["L"] for r in main_s)
    S["other_Lmin"] = min(r["L"] for r in other); S["other_Lmax"] = max(r["L"] for r in other)
    big = [r for r in P if r["L"] >= 20]
    S["max_excess_all"] = max(excess(r, "g_all") for r in big)
    a = max(big, key=lambda r: excess(r, "g_all")); S["argmax_all"] = (a["L"], a["k"])
    S["max_excess_prim"] = max(excess(r, "g_prim") for r in P)
    b = max(P, key=lambda r: excess(r, "g_prim")); S["argmax_prim"] = (b["L"], b["k"])
    S["n_exceed_all"] = sum(excess(r, "g_all") > 0 for r in P)
    S["n_exceed_prim"] = sum(excess(r, "g_prim") > 0 for r in P)
    S["full_hits"] = sum(r["div"][str(r["Delta"])]["all"] for r in P)
    S["full_expected_rot"] = sum(r["N_prim"] / (r["L"] * r["Delta"]) for r in P)
    S["full_expected_naive"] = sum(r["N"] / r["Delta"] for r in P)
    S["all_class_multiple"] = all(v["prim"] % r["L"] == 0 for r in P for v in r["div"].values())
    lin = [math.log(r["g_prim"]) / r["L"] for r in main_s if r["L"] >= 40 and r["g_prim"] > 1]
    S["logg_over_L_median"] = st.median(lin); S["logg_over_L_max"] = max(lin)

    # ---- periodic sequences: ratios before / after ------------------------------------------
    rat = [(v["prim"] / v["expected_prim"], v["all"] / (r["N"] / int(d)))
           for r in P for d, v in r["div"].items() if v["expected_prim"] / r["L"] >= 10]
    S["ratio_n"] = len(rat)
    S["ratio_gt3_all"] = sum(a_ > 3 for _, a_ in rat); S["ratio_gt3_prim"] = sum(p_ > 3 for p_, _ in rat)
    S["ratio_prim_min"] = min(p_ for p_, _ in rat); S["ratio_prim_max"] = max(p_ for p_, _ in rat)
    z = [(v["prim"] / r["L"] - v["expected_prim"] / r["L"]) / math.sqrt(v["expected_prim"] / r["L"])
         for r in P for v in r["div"].values() if 5 <= v["expected_prim"] / r["L"] < 50]
    S["z_n"] = len(z); S["z_mean"] = st.mean(z); S["z_std"] = st.pstdev(z)

    # ---- Table 2: rare-hit regime -------------------------------------------------------
    rows = []; S["rare"] = []
    for lo, hi in [(0, 0.5), (0.5, 3), (3, 20), (20, 200)]:
        sel = [(v["all"] > 0, v["prim"] > 0, v["expected_prim"], r["L"])
               for r in P for v in r["div"].values() if lo <= v["expected_prim"] < hi]
        n = len(sel); ha = sum(x[0] for x in sel); hp = sum(x[1] for x in sel)
        rot = sum(1 - math.exp(-e / L) for _, _, e, L in sel)
        S["rare"].append((lo, hi, n, ha, hp, rot))
        rows.append(f"$[{lo},{hi})$ & {n} & {ha} & {hp} & {rot:.1f} \\\\")
    open(os.path.join(ROOT, "tables/rarehits.tex"), "w").write(
        "\\begin{tabular}{lrrrr}\n\\toprule\n"
        "$N^{\\mathrm{prim}}/d$ & divisors & attained (all $\\omega$) & attained (primitive) & "
        "rotation-class model\\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # ---- Table 3: coupled prime pairs (exact counts), before / after -------------------------
    pairs = []
    for r in P:
        N, Np = r["N"], r["N_prim"]; qs = quotients(r["L"], r["k"])
        primes = [int(d) for d in r["div"] if isprime(int(d))]
        for i, p in enumerate(primes):
            for q in primes[i + 1:]:
                if str(p * q) not in r["div"]: continue
                vp, vq, vpq = r["div"][str(p)], r["div"][str(q)], r["div"][str(p * q)]
                if vpq["expected_prim"] / r["L"] < 30 or min(vp["prim"], vq["prim"], vpq["prim"]) == 0: continue
                Ca = (vpq["all"] / N) / ((vp["all"] / N) * (vq["all"] / N))
                Cp = (vpq["prim"] / Np) / ((vp["prim"] / Np) * (vq["prim"] / Np))
                pairs.append((Ca, Cp, r["L"], r["k"], p, q, any(x % (p * q) == 0 for x in qs)))
    pairs.sort(reverse=True)
    S["pairs_n"] = len(pairs)
    S["pairs_gt15_all"] = sum(x[0] > 1.5 for x in pairs)
    S["pairs_gt15_all_explained"] = sum(x[0] > 1.5 and x[6] for x in pairs)
    S["pairs_prim_min"] = min(x[1] for x in pairs); S["pairs_prim_max"] = max(x[1] for x in pairs)
    rows = [f"{L} & {k} & {p} & {q} & {Ca:.2f} & {Cp:.2f} \\\\" for Ca, Cp, L, k, p, q, _ in pairs[:8]]
    open(os.path.join(ROOT, "tables/coupling.tex"), "w").write(
        "\\begin{tabular}{rrrrcc}\n\\toprule\n"
        "$L$ & $k$ & $p$ & $q$ & $C_{p,q}$ (all $\\omega$) & $C_{p,q}$ (primitive)\\\\\n\\midrule\n"
        + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # ---- Experiment 3 (residue distributions mod pq) --------------------------------------------
    e3 = [r for r in json.load(open(os.path.join(ROOT, "data/exp3_results.json"))) if r["rel_std_pq"] > 1e-9]
    expl = lambda r: any(x % (r["p"] * r["q"]) == 0 for x in quotients(r["L"], r["k"]))
    S["e3_n"] = len(e3)
    S["e3_gt15"] = sum(r["coupling"] > 1.5 for r in e3)
    S["e3_gt15_explained"] = sum(r["coupling"] > 1.5 and expl(r) for r in e3)
    ne = [r["coupling"] for r in e3 if not expl(r)]
    S["e3_other_n"] = len(ne); S["e3_other_min"] = min(ne); S["e3_other_max"] = max(ne)

    # ---- class 0 (primitive) ------------------------------------------------------------------
    c0 = json.load(open(os.path.join(ROOT, "data/class0_primitive.json")))
    S["c0_n"] = len(c0); S["c0_Lmax"] = max(r["L"] for r in c0)
    S["c0_top"] = sum(r["rank0_prim"] == 1 for r in c0)
    S["c0_bot"] = sum(r["rank0_from_bottom_prim"] == 1 for r in c0)
    cop = [r for r in c0 if r["gcdLk"] == 1]
    S["c0_cop_n"] = len(cop)
    S["c0_cop_top"] = sum(r["rank0_prim"] == 1 for r in cop)
    S["c0_cop_bot"] = sum(r["rank0_from_bottom_prim"] == 1 for r in cop)
    S["c0_zmax"] = max(abs(r["z0_prim"]) for r in c0)
    S["c0_ordinary"] = st.mean(1 / r["p"] for r in c0)

    # ---- the unrestricted bound fails: family (8m, 5m) ----------------------------------------
    fam = []
    for m in range(1, 60):
        L, k = 8 * m, 5 * m
        if k != int(L * GAMMA): break
        ex = math.log((2**L - 3**k) // 13) - math.log(math.comb(L, k))
        fam.append((m, L, ex))
    S["fam_mmax"] = fam[-1][0]; S["fam_Lmax"] = fam[-1][1]; S["fam_excess_max"] = fam[-1][2]
    S["fam_first_L"] = next(L for _, L, ex in fam if ex > 0)
    S["fam_margin_at_Lmax"] = math.log(2**fam[-1][1] - 3**(5 * fam[-1][0])) - math.log(math.comb(fam[-1][1], 5 * fam[-1][0]))

    # ---- macros -----------------------------------------------------------------------------
    rare = {(lo, hi): (n, ha, hp, rot) for lo, hi, n, ha, hp, rot in S["rare"]}
    sg = lambda x: f"{x:+.2f}".replace("-", "{-}")
    M = {
        "dNMain": S["n_main"], "dNOther": S["n_other"], "dNTotal": S["n_total"],
        "dLmin": S["Lmin"], "dLmax": S["Lmax"], "dOLmin": S["other_Lmin"], "dOLmax": S["other_Lmax"],
        "dExAll": sg(S["max_excess_all"]), "dExAllL": S["argmax_all"][0], "dExAllK": S["argmax_all"][1],
        "dExPrim": sg(S["max_excess_prim"]), "dExPrimL": S["argmax_prim"][0], "dExPrimK": S["argmax_prim"][1],
        "dNExceedAll": S["n_exceed_all"], "dNExceedPrim": S["n_exceed_prim"],
        "dFullRot": f"{S['full_expected_rot']:.2f}", "dFullNaive": f"{S['full_expected_naive']:.1f}",
        "dLoggLMed": f"{S['logg_over_L_median']:.2f}", "dLoggLMax": f"{S['logg_over_L_max']:.2f}",
        "dRatN": S["ratio_n"], "dRatAll": S["ratio_gt3_all"], "dRatPrim": S["ratio_gt3_prim"],
        "dRatMin": f"{S['ratio_prim_min']:.2f}", "dRatMax": f"{S['ratio_prim_max']:.2f}",
        "dZN": S["z_n"], "dZMean": sg(S["z_mean"]), "dZStd": f"{S['z_std']:.2f}",
        "dRareN": rare[(0.5, 3)][0], "dRareAll": rare[(0.5, 3)][1], "dRarePrim": rare[(0.5, 3)][2],
        "dRareRot": f"{rare[(0.5, 3)][3]:.1f}",
        "dTinyN": rare[(0, 0.5)][0], "dTinyAll": rare[(0, 0.5)][1], "dTinyPrim": rare[(0, 0.5)][2],
        "dPairsN": S["pairs_n"], "dPairsBig": S["pairs_gt15_all"], "dPairsBigExpl": S["pairs_gt15_all_explained"],
        "dPairsPMin": f"{S['pairs_prim_min']:.2f}", "dPairsPMax": f"{S['pairs_prim_max']:.2f}",
        "dEthreeN": S["e3_n"], "dEthreeBig": S["e3_gt15"], "dEthreeBigExpl": S["e3_gt15_explained"],
        "dEthreeOtherN": S["e3_other_n"], "dEthreeOtherMin": f"{S['e3_other_min']:.2f}",
        "dEthreeOtherMax": f"{S['e3_other_max']:.2f}",
        "dCzN": S["c0_n"], "dCzLmax": S["c0_Lmax"], "dCzTop": S["c0_top"], "dCzBot": S["c0_bot"],
        "dCzCopN": S["c0_cop_n"], "dCzCopTop": S["c0_cop_top"], "dCzCopBot": S["c0_cop_bot"],
        "dCzMax": f"{S['c0_zmax']:.0f}", "dCzOrd": f"{100 * S['c0_ordinary']:.1f}\\%",
        "dFamM": S["fam_mmax"], "dFamL": S["fam_Lmax"], "dFamFirst": S["fam_first_L"],
        "dFamEx": f"{S['fam_excess_max']:.1f}", "dFamMargin": f"{S['fam_margin_at_Lmax']:.1f}",
    }
    open(os.path.join(ROOT, "tables/numbers.tex"), "w").write(
        "% generated by scripts/make_layer_c_tables.py -- do not edit\n"
        + "".join(f"\\newcommand{{\\{k_}}}{{{v}}}\n" for k_, v in M.items()))
    json.dump(S, open(os.path.join(ROOT, "tables/summary.json"), "w"), indent=1, default=str)
    for k_, v in S.items(): print(f"{k_:28} {v}")

if __name__ == "__main__":
    main()
