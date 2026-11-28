# Supplementary material

Code, data and working notes from the parent manuscript *Cycles of the 3x+q Maps: Relation Lattices, Equidistribution, and a Cycle Census* (v20-rc5, not published). None of this is a claim of the paper in `paper/`; Section 8 of the paper summarises it.

The folder layout is that of the parent package: run all commands **from this folder** (`supplement/`). The full original instructions are in `README_v20rc5.md` (section and observation numbers there refer to v20-rc5).

| Paper reference | What | Main files |
|---|---|---|
| Paper v2, Corollary 4 and §7 (paper 8 statements), small parameters | exact enumeration | `scripts/check_transfer_v2.py` (run from the repository root or here; exit code 0 = all checks pass) |
| Example 5 of v2 / Example 4 of v1 (certified lower bounds) | exact traces, interval arithmetic, exact re-check | `scripts/certified_lower_bounds.py --L 200`, `scripts/verify_certificates.py`, `data/certified_lower_bounds.json`, `tables/certified.tex` |
| Sec. 8: exact divisor counts | meet-in-the-middle counts, Poisson check | `scripts/exp2_maxgcd.py`, `exp1_fluctuations.py`, `exp4_otherk.py`, `primitive.py`, `data/exp1..exp5*` |
| Sec. 8: census of 3x+q cycles (q < 60000, L ≤ 1000) | Belaga window, complete census, C cross-check, OEIS A226607 comparison | `scripts/exp8_3xq_complete.py`, `exp12_targeted_window.py`, `c/census.c`, `scripts/run_census.py`, `compare_census.py`, `compare_oeis_a226607.py`, `data/exp8_*`, `data/exp12_*`, `data/census_c_*` |
| Sec. 8: model prediction (7629.5 vs 7605) | random model without free parameters | `scripts/exp11_model_prediction.py` |
| Sec. 8: scaling with L/√q | Experiments 13–15 | `scripts/exp13_size_correction.py`, `exp14_scaling.py`, `exp15_separation.py`, `figures/scaling.*` |
| Sec. 8: randomised maps | Experiments 16–21 (21 with pre-specified design) | `scripts/exp16_rho.py`, `exp18_factorial.py`, `exp19_orbits.py`, `exp21_nullmodel.py`, `c/orbits.c`, `c/nullmodel.c`, `notes/NULLMODEL_PLAN_2026-10-08.md` |
| Sec. 8: spectral estimates | Experiments 9, 22, 22b (22 failed a validity check, archived only) | `scripts/exp9_spectral_gap.py`, `scripts/exp22*`, `data/exp9_*`, `data/exp22*`, `notes/EXP22*` |

Requirements: Python 3 with the packages in `requirements.txt`; gcc for `c/` (needs `unsigned __int128`, not MSVC).

`notes/` holds the dated plans, results and review reports of the experiments (German), pseudonymised. `tables/` and `figures/` are the generated outputs of v20-rc5.
