"""
Experiment 22b runner (plan: EXP22B_PLAN_2026-10-10.md). Uses the kernel of exp22_kappa.py.

  python3 scripts/exp22b_run.py lists                  (builds data/exp22b_moduli.json; deterministic)
  python3 scripts/exp22b_run.py benchmark [--workers W]
  python3 scripts/exp22b_run.py run       [--workers W] (main computation, resumable)
  python3 scripts/exp22b_run.py valid     [--workers W] (V1, V3)
  python3 scripts/exp22b_run.py evaluate
  python3 scripts/exp22b_run.py all       [--workers W] (run, valid, evaluate)
"""
import argparse, json, math, os, sys, time, hashlib
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp22_kappa import (GAMMA, r_of, setup, kappa_power, kappa_dense, is_prime, next_prime, mult_order)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
N_MAIN, N_FALLBACK = 600, 2400
TOL_CONV, TOL_SEED, TOL_V1 = 0.003, 0.005, 0.005
REFINE = (-3, -2, -1, 1, 2, 3)

# moduli used in Experiment 22 (excluded here); reproduced from exp22_run without importing its data
EXP22_B = None


def kref(p):
    """heuristic comparison value sqrt(p^2 + (1-p)^2) = sqrt(1+r^2)/(1+r)."""
    return math.sqrt(p * p + (1 - p) ** 2)


# ---------------- relations ----------------

def lstar(p, L):
    """smallest l <= L with 2^l = 3^m (mod p) for some 1 <= m <= l; None if none."""
    pow3 = {}
    v = 1
    for m in range(1, L + 1):
        v = v * 3 % p
        pow3.setdefault(v, m)
    v = 1
    for l in range(1, L + 1):
        v = v * 2 % p
        m = pow3.get(v)
        if m is not None and m <= l:
            return l
    return None


def index_class(p, a):
    return min((p - 1) // mult_order(a, p), 8)


# ---------------- lists ----------------

def exp22_used():
    import exp22_run as R
    s = set(R.stageB_moduli())
    for l in R.families().values():
        s |= set(l)
    return s


def factor_small(n, bound):
    f = set()
    p = 2
    while p * p <= n and p <= bound:
        while n % p == 0:
            f.add(p); n //= p
        p += 1 if p == 2 else 2
    if 1 < n <= bound:
        f.add(n)
    return f


def build_lists():
    used = exp22_used()
    # H2: short shared relations, primes in [1e4, 1e6)
    cand = {}
    for l in range(1, 41):
        for m in range(1, l + 1):
            v = abs(2**l - 3**m)
            if v < 5:
                continue
            for p in factor_small(v, 10**6):
                if 10**4 <= p < 10**6 and p % 6 in (1, 5) and is_prime(p) and p not in used:
                    cand.setdefault(p, None)
    S = []
    for p in sorted(cand):
        ls = lstar(p, 40)
        if ls is not None and ls / math.log2(p) <= 1.6:
            S.append(p)
    excluded = used | set(S)
    pairs = []
    for p in S:
        c2, c3 = index_class(p, 2), index_class(p, 3)
        q = p
        while True:
            q = next_prime(q)
            if q in excluded:
                continue
            L = int(math.ceil(4 * math.log2(q)))
            if lstar(q, L) is None and index_class(q, 2) == c2 and index_class(q, 3) == c3:
                break
        pairs.append([p, q])
        excluded.add(q)
    # H1: fresh random primes
    rng = np.random.default_rng(2221)
    H1 = {}
    for name, lo, hi, cnt in (("R1", 10**4, 3 * 10**4, 40), ("R2", 10**5, 3 * 10**5, 40),
                              ("R3", 10**6, 2 * 10**6, 12), ("R4", 4 * 10**6, 6 * 10**6, 8)):
        got = []
        while len(got) < cnt:
            q = next_prime(int(rng.integers(lo, hi)))
            if q < hi and q not in excluded and q not in got:
                got.append(q)
        H1[name] = sorted(got)
        excluded |= set(got)
    F3 = []
    for b in (17,):
        a = round(b * math.log2(3))
        F3.append(abs(2**a - 3**b))
    rng = np.random.default_rng(2222)
    v1 = sorted(rng.choice([d for d in range(301, 2001) if math.gcd(d, 6) == 1], 20, replace=False).tolist())
    out = {"H1": H1, "H2_pairs": pairs, "F3_desc": F3, "V1": v1}
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, "exp22b_moduli.json")
    txt = json.dumps(out, indent=1)
    with open(path, "w") as f:
        f.write(txt)
    print(f"H1: {[len(v) for v in H1.values()]}, H2 pairs: {len(pairs)}, F3: {F3}, V1: {len(v1)}")
    print("sha256", hashlib.sha256(txt.encode()).hexdigest())
    return out


def load_lists():
    with open(os.path.join(DATA, "exp22b_moduli.json")) as f:
        return json.load(f)


# ---------------- computation ----------------

def grid_for(d, role):
    if role == "H1" and d < 10**6:
        return [0.50, GAMMA, 0.70] if d < 3 * 10**5 else [GAMMA], 8
    if d < 10**6:
        return [GAMMA], 8
    return [GAMMA], 4


def eval_d(args):
    d, role = args
    t0 = time.time()
    sc = setup(d)
    ps, nth = grid_for(d, role)
    recs = []
    for p in ps:
        r = r_of(p)
        sp = 2 * math.pi / nth
        th = [j * sp for j in range(nth)]
        f1, l1 = kappa_power(d, [r * np.exp(1j * t) for t in th], N_MAIN, 0, sc)
        jb = int(np.argmax(f1))
        th2 = [th[jb] + k * sp / 8 for k in REFINE]
        f2, l2 = kappa_power(d, [r * np.exp(1j * t) for t in th2], N_MAIN, 0, sc)
        th_all = th + th2
        full = np.concatenate([f1, f2]); late = np.concatenate([l1, l2])
        nsteps = [N_MAIN] * len(th_all)
        while True:
            ib = int(np.argmax(full))
            conv = bool(abs(full[ib] - late[ib]) <= TOL_CONV)
            if conv or nsteps[ib] == N_FALLBACK:
                break
            f3, l3 = kappa_power(d, [r * np.exp(1j * th_all[ib])], N_FALLBACK, 0, sc)
            full[ib], late[ib] = f3[0], l3[0]
            nsteps[ib] = N_FALLBACK
        # V3 with the same number of steps as the value it checks
        nchk = nsteps[ib]
        fs, _ = kappa_power(d, [r * np.exp(1j * th_all[ib])], nchk, 1, sc)
        recs.append({"p": p, "theta": th_all, "full": [float(x) for x in full],
                     "late": [float(x) for x in late], "kappa_new": float(full[ib]),
                     "theta_best": th_all[ib], "n_used": nchk, "converged": conv,
                     "seed1": float(fs[0]), "seed_dev": float(abs(fs[0] - full[ib]))})
    return {"key": f"{role}:{d}", "d": d, "role": role, "recs": recs,
            "seconds": round(time.time() - t0, 2)}


def v1_task(args):
    d, role = args
    sc = setup(d)
    r = r_of(GAMMA)
    th = [2 * math.pi * j / 8 for j in range(8)]
    zs = [r * np.exp(1j * t) for t in th]
    f, _ = kappa_power(d, zs, N_MAIN, 0, sc)
    e = kappa_dense(d, zs, sc)
    return {"key": f"{role}:{d}", "d": d, "role": role, "power": float(f.max()), "dense": float(e.max()),
            "seconds": 0}


def done_keys(path):
    keys = set()
    if os.path.exists(path):
        for line in open(path):
            try:
                keys.add(json.loads(line)["key"])
            except Exception:
                pass
    return keys


def run_tasks(part, tasks, fn, workers):
    path = os.path.join(DATA, f"exp22b_{part}.jsonl")
    keys = done_keys(path)
    todo = sorted([t for t in tasks if f"{t[1]}:{t[0]}" not in keys], key=lambda t: -t[0])
    print(f"[{part}] {len(tasks)} tasks, {len(todo)} to do, {workers} workers", flush=True)
    t0 = time.time()
    with open(path, "a") as out, Pool(workers) as pool:
        for i, res in enumerate(pool.imap_unordered(fn, todo), 1):
            out.write(json.dumps(res) + "\n"); out.flush()
            if i % 20 == 0 or res["d"] > 10**6:
                print(f"  {i}/{len(todo)} d={res['d']} {res['seconds']}s elapsed {time.time()-t0:.0f}s", flush=True)
    print(f"[{part}] finished in {time.time()-t0:.0f}s", flush=True)


def load(part):
    path = os.path.join(DATA, f"exp22b_{part}.jsonl")
    out = {}
    if os.path.exists(path):
        for line in open(path):
            o = json.loads(line)
            out[o["key"]] = o
    return out


def main_tasks(L):
    t = []
    for name, ds in L["H1"].items():
        t += [(d, "H1") for d in ds]
    for s, c in L["H2_pairs"]:
        t += [(s, "H2S"), (c, "H2C")]
    t += [(d, "F3") for d in L["F3_desc"]]
    return t


# ---------------- evaluation ----------------

def sign_test_p(k, n):
    """one-sided P(X >= k), X ~ Bin(n, 1/2)."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2**n


def evaluate():
    L = load_lists()
    M = load("main")
    V1 = load("V1")
    res = {"validity": {}, "H1": {}, "H2": {}, "descriptive": {}}
    rec = {}
    for o in M.values():
        rec[(o["d"], o["role"])] = {r["p"]: r for r in o["recs"]}
    # ---- validity
    v1_bad = [o["d"] for o in V1.values() if abs(o["power"] - o["dense"]) > TOL_V1]
    v1_ok = len(V1) == len(L["V1"]) and len(v1_bad) <= 1
    decision = [(d, "H1") for ds in L["H1"].values() for d in ds] + \
               [(s, "H2S") for s, _ in L["H2_pairs"]] + [(c, "H2C") for _, c in L["H2_pairs"]]
    missing = [k for k in decision if k not in rec]
    excl = set()
    for k in decision:
        if k in rec:
            r = rec[k][GAMMA]
            if (not r["converged"]) or r["seed_dev"] > TOL_SEED:
                excl.add(k)
    frac = len(excl) / len(decision)
    valid = v1_ok and not missing and frac <= 0.02
    res["validity"] = {"V1_bad": v1_bad, "V1_ok": v1_ok, "missing": missing,
                       "excluded_(d,role)": sorted(excl), "excluded_fraction": frac, "valid": valid}
    # ---- H1
    med = {}
    for name, ds in L["H1"].items():
        vals = [rec[(d, "H1")][GAMMA]["kappa_new"] - kref(GAMMA) for d in ds if (d, "H1") not in excl]
        med[name] = float(np.median(vals))
    a1, a4 = abs(med["R1"]), abs(med["R4"])
    if a4 >= a1 or a4 > 0.010:
        h1 = "dagegen"
    elif a4 <= 0.005 and a4 <= a1 - 0.002:
        h1 = "stuetzt"
    else:
        h1 = "unklar"
    res["H1"] = {"median_residual": med, "kref_gamma": kref(GAMMA), "verdict": h1}
    # ---- H2
    D = []
    for s, c in L["H2_pairs"]:
        if (s, "H2S") in excl or (c, "H2C") in excl:
            continue
        D.append(rec[(s, "H2S")][GAMMA]["kappa_new"] - rec[(c, "H2C")][GAMMA]["kappa_new"])
    n = len(D); kpos = sum(1 for x in D if x > 0)
    pval = sign_test_p(kpos, n)
    mD = float(np.median(D))
    if mD <= 0:
        h2 = "dagegen"
    elif pval < 0.01 and mD >= 0.005:
        h2 = "stuetzt"
    else:
        h2 = "unklar"
    res["H2"] = {"pairs_used": n, "positive": kpos, "sign_test_p": pval, "median_diff": mD, "verdict": h2}
    if not valid:
        res["H1"]["verdict_final"] = res["H2"]["verdict_final"] = "nicht interpretierbar"
    else:
        res["H1"]["verdict_final"] = h1; res["H2"]["verdict_final"] = h2
    # ---- descriptive
    desc = {}
    for name, ds in L["H1"].items():
        for p in (0.50, 0.70):
            vals = [rec[(d, "H1")][p]["kappa_new"] - kref(p) for d in ds if p in rec[(d, "H1")]]
            if vals:
                desc[f"{name}_p{p}_median_residual"] = float(np.median(vals))
    desc["F3"] = {str(d): rec[(d, "F3")][GAMMA]["kappa_new"] for d in L["F3_desc"] if (d, "F3") in rec}
    S = [rec[(s, "H2S")][GAMMA]["kappa_new"] - kref(GAMMA) for s, _ in L["H2_pairs"]]
    C = [rec[(c, "H2C")][GAMMA]["kappa_new"] - kref(GAMMA) for _, c in L["H2_pairs"]]
    desc["H2_residual_S_median_q90_max"] = [float(np.median(S)), float(np.quantile(S, 0.9)), float(max(S))]
    desc["H2_residual_C_median_q90_max"] = [float(np.median(C)), float(np.quantile(C, 0.9)), float(max(C))]
    # predictive power: AUC of -l*/log2 p for "residual >= 0.02" over S and C
    pts = []
    for s, c in L["H2_pairs"]:
        for d, role in ((s, "H2S"), (c, "H2C")):
            ls = lstar(d, int(math.ceil(4 * math.log2(d))))
            rho = ls / math.log2(d) if ls else 4.0
            pts.append((rho, rec[(d, role)][GAMMA]["kappa_new"] - kref(GAMMA)))
    pos = [r for r, y in pts if y >= 0.02]; neg = [r for r, y in pts if y < 0.02]
    if pos and neg:
        auc = sum((a < b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg))
        desc["AUC_rho_for_residual_ge_0.02"] = auc
        desc["n_pos_neg"] = [len(pos), len(neg)]
    res["descriptive"] = desc
    path = os.path.join(DATA, "exp22b_summary.json")
    json.dump(res, open(path, "w"), indent=1, default=str)
    print(json.dumps({k: res[k] for k in ("validity", "H1", "H2")}, indent=1, default=str))
    print("summary written to", path)


def benchmark(workers):
    L = load_lists()
    t = time.time(); eval_d((30011, "H2S")); t_small = time.time() - t
    print(f"  d=30011 (one p, 14 angles): {t_small:.1f}s")
    t = time.time(); eval_d((100003, "H1")); t_mid = time.time() - t
    print(f"  d=100003 (three p): {t_mid:.1f}s")
    t = time.time(); eval_d((1000003, "H1")); t_big = time.time() - t
    print(f"  d=1000003 (one p, 10 angles): {t_big:.1f}s")
    tot = 0.0
    for d, role in main_tasks(L):
        if d >= 10**6:
            tot += t_big * d / 1000003
        elif role == "H1" and d < 3 * 10**5:
            tot += t_mid * d / 100003
        else:
            tot += t_small * d / 30011
    tot *= 1.1
    print(f"estimated CPU time {tot/3600:.2f} h; wall time with {workers} workers about {tot/workers/3600:.1f} h; "
          f"largest single moduli about {t_big*6e6/1000003/60:.0f} min each; the wall time is at least that long")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["lists", "benchmark", "run", "valid", "evaluate", "all"])
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args()
    if a.cmd == "lists":
        build_lists(); return
    if a.cmd == "benchmark":
        benchmark(a.workers); return
    L = load_lists()
    if a.cmd in ("run", "all"):
        run_tasks("main", main_tasks(L), eval_d, a.workers)
    if a.cmd in ("valid", "all"):
        run_tasks("V1", [(d, "V1") for d in L["V1"]], v1_task, a.workers)
    if a.cmd in ("evaluate", "all"):
        evaluate()


if __name__ == "__main__":
    main()
