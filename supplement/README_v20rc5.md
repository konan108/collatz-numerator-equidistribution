# Cycles of the 3x+q maps — code, data and manuscripts (v20 release candidate 5, 18 October 2026; relation-lattice lemma and certified lower bounds; v19 freeze plus corrections, Experiment 21, Lean formalisation incl. stage 5, Experiments 22 and 22b)

Author: konan108. AI assistance and verification status: see Section 6 of `main.pdf` and the
"Status of the statements" table in its introduction.

## Contents

| Path | What |
|---|---|
| `main.tex`, `sections_v19/`, `bibliography_v19.tex` | the note (v20-rc5) → `main.pdf` |
| `preamble.tex`, `tables/`, `figures/` | shared preamble, generated tables and number macros, figure |
| `scripts/` | all Python scripts (experiments, table generators, checks) |
| `c/` | C programs: `census.c` (separately written census, Exp. 20), `nullmodel.c` (Exp. 21), `orbits.c` (orbit statistics, Exp. 19) |
| `data/` | raw results of all experiments; `data/external/b226607.txt` = OEIS A226607 b-file (G. Morley), downloaded Oct. 2026 |
| `*_2026-10*.md` | working notes: reference audit, novelty check, results log, review reports of Exp. 19 and 20, plan of the null-model project |
| `lean/` | Lean 4/Mathlib formalisation (Section 2 in integer form, return formula, rational cycles, Theorem 3.2 both statements, Lemma 3.3 counting form); `lean/LEAN_STATEMENTS.md` compares each formal statement with the text; plan and log in `LEAN_PLAN_2026-10-09.md`. Check: in `lean/`, `lake exe cache get && lake build && lake env lean Axioms.lean` |
| `EXP22*_2026-10-*.md`, `scripts/exp22*`, `data/exp22*` | Experiments 22 (failed a validity check; archived) and 22b (plans, results, reproduction report); runs on the author's computer: `python3 scripts/exp22b_run.py all` |
| `scripts/certified_lower_bounds.py`, `data/certified_lower_bounds.json`, `tables/certified.tex` | Example 3.5: exact traces and rigorous lower bounds (needs mpmath) |
| `requirements.txt` | Python packages and tested versions |
| `MANIFEST.sha256` | SHA-256 checksums of all other files (`sha256sum -c MANIFEST.sha256`) |
| `LICENSE-CC-BY-4.0.txt`, `LICENSE-MIT.txt` | full licence texts |

## Build the PDFs

    pdflatex main.tex; pdflatex main.tex

## Reproduce the computations

Requirements: Python 3 with numpy, scipy, sympy, mpmath, matplotlib (tested versions in `requirements.txt`; `pip install -r requirements.txt`); gcc (the C programs need `unsigned __int128`, so not MSVC;
on Windows the executables are `c/*.exe`). Commands are given for a Unix shell; in PowerShell use `Move-Item` instead of `mv`.
**Unless a step says `cd scripts`, run it from this folder (the project root).** Times are rough (6-core desktop PC).

There are two levels.

### Level A — regenerate every table, number and the figure of the note from the archived raw data (minutes)

    python scripts/primitive.py              # data/primitive_counts.json (from scripts/stress_*.json, data/exp2/exp4)
    python scripts/make_layer_c_tables.py    # tables/maxgcd.tex, numbers.tex, summary.json (+ unused rarehits, coupling)
    python scripts/make_layer_c_extra.py     # tables/numbers_extra.tex (+ unused exp5.tex, exp7.tex); needs tables/summary.json
    python scripts/make_threexq_numbers.py   # tables/numbers_3xq.tex, exp11.tex, exp13.tex, census.tex
    python scripts/exp14_scaling.py          # tables/exp14.tex, figures/scaling.pdf (from data/exp14_pred_obs.npz)
    python scripts/make_orbit_tables.py      # tables/exp16.tex, exp18.tex
    python scripts/make_exp19_table.py       # tables/exp19.tex, numbers_exp19.tex
    python scripts/exp21_nullmodel.py summary   # data/exp21_summary.json (needs the C source and the script unchanged)
    python scripts/make_exp21_table.py       # tables/exp21.tex, numbers_exp21.tex
    python scripts/make_exp22b_numbers.py    # tables/numbers_exp22b.tex (Observation 3.7)
    python scripts/make_certified_table.py   # tables/certified.tex, numbers_certified.tex (Example 3.5)
    python scripts/verify_certificates.py    # re-checks Table 1 in exact rational arithmetic (exit code 0 = all certified)
    pdflatex main.tex; pdflatex main.tex

This sequence was run on a clean copy of the v19.5 package (9 Oct 2026): all 19 files in `tables/`,
`data/primitive_counts.json` and `data/exp21_summary.json` were reproduced byte for byte.

### Level B — recompute the raw data (hours)

Certified lower bounds (Example 3.5): `python scripts/certified_lower_bounds.py --L 200` (exact integer counts and
interval arithmetic with mpmath; about half an hour) writes `data/certified_lower_bounds.json`.

3x+q census and model tests (Section 5):

| Experiment | Commands | Result file |
|---|---|---|
| 8: census, window 300q | `python scripts/exp8_3xq_complete.py 1 30000 300 6` and `python scripts/exp8_3xq_complete.py 30001 60000 300 6` (several hours each), then `mv exp8_results_*.json data/` | `data/exp8_results_1_30000.json`, `data/exp8_results_30001_60000.json` |
| 12: targeted windows (Belaga) | `cd scripts`; `python exp12_targeted_window.py 1 59999 1000 6` (~15 min); `mv exp12_results_1_59999_L1000.json ../data/`; `cd ..` | `data/exp12_results_1_59999_L1000.json` |
| comparison with OEIS A226607 | `python scripts/compare_oeis_a226607.py` | prints `identical`, exit code 0 (1 if different) |
| 20: separately written C census | `gcc -O2 -o c/census c/census.c -lm`; `python scripts/run_census.py selftest`; `python scripts/run_census.py run 20000 59999 6` (~4 min); check alone: `python scripts/compare_census.py data/census_c_20000_59999.txt 1000 20000 59999` (exit code 0 only if every check passes) | `data/census_c_20000_59999.txt` and the comparison on screen |
| 11: model prediction | `python scripts/exp11_model_prediction.py 1 60000` (uses Exp. 8 and the 72 cycles beyond 300q from Exp. 12; prints `main ... pred 7629.5 obs 7605`) | `data/exp11_pred_obs_1_60000.json`, table on screen |
| 13: deficit by minimum | `python scripts/exp13_size_correction.py 60000 150 2000` | `data/exp13_results_60000_150.json` |
| 14: scaling law | `python scripts/exp14_scaling.py --recompute` | `data/exp14_pred_obs.npz`, then as in Level A |
| 15: separation condition | `python scripts/exp15_separation.py` | table on screen |
| 16: orbits vs randomised maps | `cd scripts`; `python exp16_rho.py 6 200`; `mv exp16_results.json ../data/`; `cd ..` | `data/exp16_results.json` |
| 18: 2×2 congruence × injectivity | `cd scripts`; `python exp18_factorial.py 6 200`; `mv exp18_results.json ../data/`; `cd ..` | `data/exp18_results.json` |
| 19: extension to q ≈ 10^7 | `gcc -O2 -o c/orbits c/orbits.c`; `python scripts/exp19_orbits.py run 100 20000 6` (~50 min) | `data/exp19_results_S20000_v2.json` |

Exact divisor counts (Section 4). These are the commands with the parameters of the archived data; they were run
in 2026 on the author's PC and **have not been re-executed for v19** (several hours each; memory up to about 9 GB for `exp3_coupling.py` and roughly 17 GB for `exp2_maxgcd.py` at L = 57/58).
Each script writes its result into the current folder; run it in `scripts/` and move the result to `data/`
(except the `stress_*.json` files, which stay in `scripts/`).

| Data | Commands (in `scripts/`) |
|---|---|
| `scripts/stress_8_20.json`, `scripts/stress_21_44.json` | `python stress_test.py 8 20`; `python stress_test.py 21 44` |
| `data/exp2_results.json` (L = 45..58) | `python exp2_maxgcd.py` |
| `data/exp4_results.json` (L = 30..58, other k) | `python exp4_otherk.py` |
| `data/exp5_results.json` (L = 30..54) | `python exp5_morek.py`, then from the root `python scripts/analyse_exp5.py` → `data/exp5_primitive.json` |
| `data/exp1_results.json`, `data/exp3_results.json` | `python exp1_fluctuations.py`; `python exp3_coupling.py` (defaults) |
| `data/class0_primitive.json`, `data/class0_mechanism.json` | from the root: `python scripts/class0_primitive.py`; `python scripts/class0_mechanism.py` |
| `data/extremal/extremal_L*.json` (L = 20..44) | from the root: `python scripts/extremal_sequences.py 20 44` (writes to `data/extremal/`) |
| `data/spectral_gap.json` | from the root: `python scripts/spectral_gap.py` |
| `data/exp9_results.json` | `python exp9_spectral_gap.py` (461 records). The note uses `data/exp9_results_partial.json`, whose 441 records are an earlier state of the same run (identical to the first 441 records of `exp9_results.json`). |
| `data/exp7_results.json`, `data/exp10_results.json` | `python exp7_3xq.py`; `python exp10_swap_cube.py` (earlier experiments; exp7 stopped at q = 10000) |

### Experiment 21 (block-randomised null models, design pre-specified before the main run; Observation 5.13)

Plan with all dated changes and the execution record: `NULLMODEL_PLAN_2026-10-08.md`. Step-by-step instructions with
expected outputs: `HANDOFF_v19_3_EXP21_2026-10-08.md`. Commands: `gcc -O2 -o c/nullmodel c/nullmodel.c`, then
`python scripts/exp21_nullmodel.py test`, `config`, `pilot 8`, `run 8`, `summary`. The archived run (8/9 Oct 2026,
8 workers, S = 2000) is in `data/exp21_config.json`, `data/exp21_pilot.json`, `data/exp21_results.json`,
`data/exp21_summary.json`; console output in `data/exp21_logs/`. A new `config` refuses to overwrite the archived
configuration; to recompute from scratch, work in a copy without `data/exp21_*`. The orbit computation is exact
integer arithmetic, so recomputed rows agree exactly (only run times differ).

Notes. Experiment 17 (`exp17_cause.py`) is superseded by Experiment 18 and not used in the note; its data are kept.
Experiments 6, 7 and 10 are earlier experiments not used in the note. The bootstrap intervals printed by
`exp19_orbits.py` are confidence intervals of the fitted curves, not prediction intervals for new primes.

## Licences

Text and figures: CC BY 4.0 (`LICENSE-CC-BY-4.0.txt`). Code (`scripts/`, `c/`): MIT (`LICENSE-MIT.txt`). The OEIS b-file in `data/external/` is OEIS material under its own licence
(CC BY-SA 4.0) and is included only for the comparison.
