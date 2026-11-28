# Verification records

## Automatic check (every push)

The CI workflow (`.github/workflows/lean_action_ci.yml`) builds the library and runs

```
lake env lean CollatzLean/AxiomReport.lean
```

`skripte/check_axioms.py` fails the run if any reported theorem depends on an axiom other than `propext`, `Classical.choice` and `Quot.sound` (in particular `sorryAx`, `Lean.ofReduceBool`, `Lean.trustCompiler`), or if the number of entries differs from the number of `#print axioms` lines (currently 34). The raw output is attached to each run as the artifact `axiom-report-<commit>`.

A green run on a commit certifies: the build succeeds and every theorem in the report uses only the three standard axioms.

## Records in this folder

| File | Content |
|---|---|
| `YYYY-MM-DD_HHMM.json` | Record for one change package: new or changed theorems, build status. Delta to the previous record. |

History before this repository: the formalization was built and audited as part of the manuscript v20-rc4/rc5 (Lean 4.35.0-rc4, 2497 jobs, 25 axiom entries, all standard; audit of 18 Oct 2026).

Link to a record with a raw URL at a fixed commit:

```
https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/<commit>/verification/<file>
```
