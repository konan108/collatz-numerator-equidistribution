"""
Experiment 22 runner (plan: EXP22_PLAN_2026-10-09.md).

Usage (from the package root):
  python3 scripts/exp22_run.py benchmark [--workers W]
  python3 scripts/exp22_run.py stageA    [--workers W]
  python3 scripts/exp22_run.py stageB    [--workers W]
  python3 scripts/exp22_run.py families  [--workers W]
  python3 scripts/exp22_run.py valid     [--workers W]    (V1, V3, angle control)
  python3 scripts/exp22_run.py norms     [--workers W]    (descriptive u_n)
  python3 scripts/exp22_run.py evaluate                   (decision rule, summary)
  python3 scripts/exp22_run.py all       [--workers W]    (everything in this order)

All results are appended to data/exp22_<part>.jsonl, one line per finished task.
An interrupted run is resumed by starting the same command again (finished tasks are skipped).
"""
import argparse, json, math, os, sys, time
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp22_kappa import (GAMMA, P_VALUES, P_DECISION, r_of, setup, kappa_power, kappa_dense,
                         norm_bound, is_prime, next_prime, mult_order, subgroup23_size)

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
N_STEPS, N_FALLBACK, TOL = 300, 1200, 0.005
REFINE = (-3, -2, -1, 1, 2, 3)          # local refinement: theta_best + k * spacing / 8


# ---------------- moduli ----------------

def stageA_moduli():
    return [d for d in range(5, 10001) if math.gcd(d, 6) == 1]


def stageB_moduli():
    rng = np.random.default_rng(2203)
    out = []
    for lo, hi, cnt in ((10**4, 10**5, 20), (10**5, 10**6, 20), (10**6, 10**7, 10)):
        got = set()
        while len(got) < cnt:
            p = next_prime(int(rng.integers(lo, hi)))
            if p <= (hi if hi < 10**7 else 10**7) and p >= lo:
                got.add(p)
        out += sorted(got)
    return out


def families():
    F1 = [2**m - 1 for m in range(5, 24, 2)]
    F2 = []
    for m in range(3, 16):
        v = 3**m - 1
        while v % 2 == 0:
            v //= 2
        if v >= 5 and v not in F2:
            F2.append(v)
    F3 = []
    for b in range(3, 16):
        a = round(b * math.log2(3))
        v = abs(2**a - 3**b)
        if 5 <= v <= 10**7 and v not in F3:
            F3.append(v)
    return {"F1": sorted(F1), "F2": sorted(F2), "F3": sorted(F3)}


def grid_for(d):
    """(p values, number of angles) by size of d, as in the plan."""
    if d < 10**5:
        return P_VALUES, 8
    if d < 10**6:
        return P_DECISION, 8
    return [GAMMA], 4


# ---------------- one modulus ----------------

def eval_d(args):
    d, label = args
    t0 = time.time()
    sc = setup(d)
    ps, nth = grid_for(d)
    recs = []
    for p in ps:
        r = r_of(p)
        sp = 2 * math.pi / nth
        th = [j * sp for j in range(nth)]
        full, late = kappa_power(d, [r * np.exp(1j * t) for t in th], N_STEPS, 0, sc)
        jb = int(np.argmax(full))
        th2 = [th[jb] + k * sp / 8 for k in REFINE]
        f2, l2 = kappa_power(d, [r * np.exp(1j * t) for t in th2], N_STEPS, 0, sc)
        th_all = th + th2
        full = np.concatenate([full, f2]); late = np.concatenate([late, l2])
        ib = int(np.argmax(full))
        conv = bool(abs(full[ib] - late[ib]) <= TOL)
        fb = None
        if not conv:
            f3, l3 = kappa_power(d, [r * np.exp(1j * th_all[ib])], N_FALLBACK, 0, sc)
            fb = {"full": float(f3[0]), "late": float(l3[0])}
            conv = bool(abs(f3[0] - l3[0]) <= TOL)
            full[ib] = f3[0]
        recs.append({"d": d, "label": label, "p": p, "theta": th_all,
                     "full": [float(x) for x in full], "late": [float(x) for x in late],
                     "kappa_new": float(full.max()), "theta_best": th_all[int(np.argmax(full))],
                     "converged": conv, "fallback": fb})
    return {"key": f"{label}:{d}", "d": d, "label": label, "recs": recs, "dim": len(sc[0]),
            "seconds": round(time.time() - t0, 2)}


# ---------------- infrastructure ----------------

def done_keys(path):
    keys = set()
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                try:
                    keys.add(json.loads(line)["key"])
                except Exception:
                    pass
    return keys


def run_tasks(part, tasks, fn, workers):
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, f"exp22_{part}.jsonl")
    keys = done_keys(path)
    todo = [t for t in tasks if f"{t[1]}:{t[0]}" not in keys]
    todo.sort(key=lambda t: -t[0])                       # large moduli first
    print(f"[{part}] {len(tasks)} tasks, {len(todo)} to do, {workers} workers", flush=True)
    t0 = time.time()
    with open(path, "a") as out, Pool(workers) as pool:
        for i, res in enumerate(pool.imap_unordered(fn, todo), 1):
            out.write(json.dumps(res) + "\n"); out.flush()
            if i % 50 == 0 or res["d"] > 10**5:
                print(f"  {i}/{len(todo)}  d={res['d']}  {res['seconds']}s  elapsed {time.time()-t0:.0f}s",
                      flush=True)
    print(f"[{part}] finished in {time.time()-t0:.0f}s", flush=True)


def load(part):
    path = os.path.join(DATA, f"exp22_{part}.jsonl")
    out = {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                o = json.loads(line)
                out[o["key"]] = o
    return list(out.values())


# ---------------- validation ----------------

def v1_task(args):
    d, label, zlist = args
    sc = setup(d)
    res = {}
    for p, zs in zlist.items():
        zs = [complex(a, b) for a, b in zs]
        res[p] = float(kappa_dense(d, zs, sc).max())
    return {"key": f"{label}:{d}", "d": d, "label": label, "dense": res, "seconds": 0}


def v3_task(args):
    d, label, best = args       # best: {p: theta}
    sc = setup(d)
    res = {}
    for p, th in best.items():
        f, l = kappa_power(d, [r_of(float(p)) * np.exp(1j * th)], N_STEPS, 1, sc)
        res[p] = float(f[0])
    return {"key": f"{label}:{d}", "d": d, "label": label, "seed1": res, "seconds": 0}


def angle_task(args):
    d, label = args
    sc = setup(d)
    res = {}
    for p in P_VALUES:
        r = r_of(p)
        f, _ = kappa_power(d, [r * np.exp(2j * math.pi * j / 64) for j in range(64)], N_STEPS, 0, sc)
        res[str(p)] = float(f.max())
    return {"key": f"{label}:{d}", "d": d, "label": label, "grid64": res, "seconds": 0}


def norm_task(args):
    d, label = args
    r = r_of(GAMMA)
    best = {}
    for j in range(8):
        u = norm_bound(d, r * np.exp(2j * math.pi * j / 8), [2, 4, 8, 16, 32])
        for n, v in u.items():
            best[n] = max(best.get(n, 0.0), v)
    return {"key": f"{label}:{d}", "d": d, "label": label, "u": best, "seconds": 0}


def cmd_valid(workers):
    A = {o["d"]: o for o in load("stageA")}
    if not A:
        sys.exit("stageA must be run first")
    rng = np.random.default_rng(2201)
    pool_d = [d for d in range(301, 2001) if math.gcd(d, 6) == 1]
    v1d = [d for d in range(5, 301) if math.gcd(d, 6) == 1] + sorted(rng.choice(pool_d, 30, replace=False).tolist())
    tasks = []
    for d in v1d:
        zl = {}
        for rec in A[d]["recs"]:
            if d > 300 and rec["p"] != GAMMA:
                continue
            r = r_of(rec["p"])
            zl[str(rec["p"])] = [[r * math.cos(t), r * math.sin(t)] for t in rec["theta"]]
        tasks.append((d, "V1", zl))
    run_tasks("V1", tasks, v1_task, workers)
    # V3
    rng = np.random.default_rng(2202)
    v3 = sorted(rng.choice(sorted(A), 50, replace=False).tolist())
    B = {o["d"]: o for o in load("stageB")}
    tasks = []
    for d in v3:
        tasks.append((d, "V3A", {str(r["p"]): r["theta_best"] for r in A[d]["recs"]}))
    for d, o in B.items():
        tasks.append((d, "V3B", {str(r["p"]): r["theta_best"] for r in o["recs"]}))
    run_tasks("V3", tasks, v3_task, workers)
    # angle control (descriptive)
    run_tasks("angles", [(d, "ANG") for d in range(5, 301) if math.gcd(d, 6) == 1], angle_task, workers)


# ---------------- evaluation ----------------

def evaluate():
    A, B, F = load("stageA"), load("stageB"), load("families")
    V1, V3, ANG, NRM = load("V1"), load("V3"), load("angles"), load("norms")
    fam = families()
    summ = {"validity": {}, "decision": {}, "descriptive": {}}

    # ---- validity
    Arec = {o["d"]: {r["p"]: r for r in o["recs"]} for o in A}
    allrec = {}
    for o in A + B + F:
        allrec.setdefault(o["d"], {}).update({r["p"]: r for r in o["recs"]})
    bad1 = {}
    for o in V1:
        for p, e in o["dense"].items():
            pv = float(p)
            dev = abs(Arec[o["d"]][pv]["kappa_new"] - e)
            bad1.setdefault(p, [0, 0])
            bad1[p][1] += 1
            if dev > TOL:
                bad1[p][0] += 1
    v1_ok = all(b <= 0.01 * n for b, n in bad1.values()) and len(bad1) > 0
    nconv = sum(1 for d, rr in allrec.items() if not all(r["converged"] for r in rr.values()))
    v2_ok = nconv <= 0.01 * len(allrec)
    v3_dev = []
    for o in V3:
        for p, v in o["seed1"].items():
            r = allrec[o["d"]][float(p)]
            i = r["theta"].index(r["theta_best"])
            v3_dev.append(abs(r["full"][i] - v))
    v3_ok = len(v3_dev) > 0 and max(v3_dev) <= TOL
    summ["validity"] = {"V1_failures_per_p": bad1, "V1_ok": v1_ok, "V2_not_converged_d": nconv,
                        "V2_total_d": len(allrec), "V2_ok": v2_ok,
                        "V3_max_dev": max(v3_dev) if v3_dev else None, "V3_ok": v3_ok}
    valid = v1_ok and v2_ok and v3_ok

    # ---- decision per p
    verdicts = {}
    for p in P_DECISION:
        kap = {d: rr[p]["kappa_new"] for d, rr in allrec.items() if p in rr}
        Ks = max(v for d, v in kap.items() if d <= 1000)
        large = {d: v for d, v in kap.items() if d > 1000}
        Kl = max(large.values())
        dl = max(large, key=large.get)
        m = {}
        for j in (10, 11, 12, 13):
            vals = [v for d, v in kap.items() if 2**j <= d < 2**(j + 1) and d <= 10000 and d in Arec]
            m[j] = max(vals)
        mono = m[10] < m[11] < m[12] < m[13] and m[13] - m[10] >= 0.01
        famres, fam_rise, fam_high = {}, False, False
        for name, ds in fam.items():
            seq = [(d, kap[d]) for d in ds if d in kap]
            famres[name] = seq
            if seq and max(v for _, v in seq) > Ks + 0.01:
                fam_high = True
            if len(seq) >= 4:
                last = [v for _, v in seq[-4:]]
                if all(last[i] < last[i + 1] for i in range(3)) and last[-1] >= Ks + 0.03:
                    fam_rise = True
        against = Kl >= 0.95 or Kl >= Ks + 0.05 or fam_rise
        supports = (Kl <= Ks + 0.01) and not mono and not fam_high
        v = "dagegen" if against else ("stuetzt" if supports else "unklar")   # priority: dagegen
        verdicts[p] = v
        summ["decision"][str(p)] = {"K_small": Ks, "K_large": Kl, "d_at_K_large": dl, "m_j": m,
                                    "dyadic_monotone_rise": mono, "family_above": fam_high,
                                    "family_rise": fam_rise, "families": famres, "verdict": v}
    if not valid:
        overall = "nicht interpretierbar"
    elif "dagegen" in verdicts.values():
        overall = "dagegen"
    elif all(v == "stuetzt" for v in verdicts.values()):
        overall = "stuetzt"
    else:
        overall = "unklar"
    summ["overall"] = overall

    # ---- descriptive
    desc = {}
    for p in P_VALUES:
        rows = {}
        for d, rr in allrec.items():
            if p not in rr:
                continue
            dec = int(math.floor(math.log10(d)))
            key = f"1e{dec}"
            rows.setdefault(key, {"all": [], "prime": []})
            rows[key]["all"].append(rr[p]["kappa_new"])
            if is_prime(d):
                rows[key]["prime"].append(rr[p]["kappa_new"])
        desc[str(p)] = {k: {kind: ({"n": len(v), "median": float(np.median(v)), "max": float(max(v))}
                                   if v else None) for kind, v in kv.items()} for k, kv in sorted(rows.items())}
    summ["descriptive"]["per_decade"] = desc
    # theta of maximum
    th = {}
    for p in P_VALUES:
        c = {}
        for d, rr in allrec.items():
            if p in rr:
                t = round((rr[p]["theta_best"] % (2 * math.pi)) / (2 * math.pi), 4)
                c[t] = c.get(t, 0) + 1
        th[str(p)] = sorted(c.items(), key=lambda x: -x[1])[:10]
    summ["descriptive"]["theta_best_fraction_of_turn_top10"] = th
    # Spearman with multiplicative orders (primes of stage A, p = gamma)
    from scipy.stats import spearmanr
    pr = [d for d in Arec if is_prime(d)]
    kv = [Arec[d][GAMMA]["kappa_new"] for d in pr]
    o2 = [mult_order(2, d) / (d - 1) for d in pr]
    o3 = [mult_order(3, d) / (d - 1) for d in pr]
    h = [subgroup23_size(d) / (d - 1) for d in pr]
    summ["descriptive"]["spearman_primes_stageA_gamma"] = {
        "ord2": float(spearmanr(kv, o2)[0]), "ord3": float(spearmanr(kv, o3)[0]),
        "H23": float(spearmanr(kv, h)[0]), "n": len(pr)}
    # composite: kappa(d) = max over divisors
    def kappa_full(d, p):
        return max(allrec[e][p]["kappa_new"] for e in range(5, d + 1)
                   if d % e == 0 and e in allrec and p in allrec[e])
    summ["descriptive"]["kappa_full_max_stageA_gamma"] = max(kappa_full(d, GAMMA) for d in Arec)
    # angle control
    if ANG:
        loss = {}
        for o in ANG:
            for p, v in o["grid64"].items():
                dv = v - Arec[o["d"]][float(p)]["kappa_new"]
                loss[p] = max(loss.get(p, -1), dv)
        summ["descriptive"]["angle_control_max(grid64 - grid8refined)"] = loss
    if NRM:
        un = {}
        for o in NRM:
            for n, v in o["u"].items():
                un.setdefault(n, []).append((o["d"], v))
        summ["descriptive"]["norm_bound_u_n_max_over_d"] = {
            n: {"max": max(v for _, v in l), "d_at_max": max(l, key=lambda x: x[1])[0],
                "median": float(np.median([v for _, v in l]))} for n, l in un.items()}
    path = os.path.join(DATA, "exp22_summary.json")
    with open(path, "w") as f:
        json.dump(summ, f, indent=1, default=str)
    print(json.dumps({"overall": overall, "verdicts": {str(k): v for k, v in verdicts.items()},
                      "validity": summ["validity"]}, indent=1, default=str))
    print("summary written to", path)


# ---------------- benchmark ----------------

def benchmark(workers):
    print("benchmark: timing representative moduli (single process)")
    samples = [997, 4999, 9973]
    tA = {}
    for d in samples:
        t = time.time(); eval_d((d, "bench")); tA[d] = time.time() - t
        print(f"  stage A grid, d={d}: {tA[d]:.2f}s")
    rate = max(tA[d] / d for d in samples)               # seconds per unit of d, 4 p, 8+6 angles
    estA = sum(rate * d for d in stageA_moduli())
    estB = 0.0
    for d0 in (10007, 100003, 1000003):
        t = time.time(); eval_d((d0, "bench")); dt = time.time() - t
        print(f"  grid of its range, d={d0}: {dt:.1f}s")
        if d0 == 10007:
            estB += sum(dt * d / d0 for d in stageB_moduli()[:20])
        elif d0 == 100003:
            estB += sum(dt * d / d0 for d in stageB_moduli()[20:40])
        else:
            estB += sum(dt * d / d0 for d in stageB_moduli()[40:])
            fam_big = [d for l in families().values() for d in l if d >= 10**6]
            estF = sum(dt * d / d0 for d in fam_big)
    estF += sum(rate * d for l in families().values() for d in l if d < 10**4)
    print(f"estimated CPU time: stage A {estA/3600:.2f} h, stage B {estB/3600:.2f} h, "
          f"families (large) {estF/3600:.2f} h  (+ validation and norms, roughly 10-20 %)")
    tot = (estA + estB + estF) * 1.2
    print(f"estimated wall time with {workers} workers: about {tot/workers/3600:.1f} h "
          f"(the largest single moduli take several minutes each and limit parallelism)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["benchmark", "stageA", "stageB", "families", "valid", "norms",
                                    "evaluate", "all"])
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args()
    w = a.workers
    if a.cmd == "benchmark":
        benchmark(w)
    if a.cmd in ("stageA", "all"):
        run_tasks("stageA", [(d, "A") for d in stageA_moduli()], eval_d, w)
    if a.cmd in ("stageB", "all"):
        run_tasks("stageB", [(d, "B") for d in stageB_moduli()], eval_d, w)
    if a.cmd in ("families", "all"):
        fam = families()
        run_tasks("families", [(d, name) for name, l in fam.items() for d in l], eval_d, w)
    if a.cmd in ("valid", "all"):
        cmd_valid(w)
    if a.cmd in ("norms", "all"):
        run_tasks("norms", [(d, "N") for d in range(5, 501) if math.gcd(d, 6) == 1], norm_task, w)
    if a.cmd in ("evaluate", "all"):
        evaluate()


if __name__ == "__main__":
    main()
