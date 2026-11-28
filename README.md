# collatz-numerator-equidistribution

Lean 4 / Mathlib formalization and supplementary material for the rStation paper

**Collatz cycle numerators modulo a fixed divisor: a Lean-verified zero-residue asymptotic, Syracuse compositions and the relation-lattice trace** (version 2; version 1 kept in `paper/`)

For a parity word ω of length L with k ones, the cycle numerator is β_ω = Σ 3^(k−1−i) 2^(σ_i), and ω is the parity vector of a cycle of T(x) = x/2, (3x+1)/2 iff Δ = 2^L − 3^k divides β_ω.

## Main results

| Statement | Lean |
|---|---|
| **Theorem 1.** Fixed d ≥ 5 prime to 6, 0 < a ≤ k/L ≤ b < 1, d ∣ Δ: #{ω : d ∣ β_ω} = C(L,k)/d + O((L+1) κ^L C(L,k)) with κ = κ(d,a,b) < 1 | `Collatz.equidistribution` |
| Same for primitive words | `Collatz.equidistribution_prim` |
| Return formula: fixed points of the affine compositions mod d | `Collatz.return_formula`, `Collatz.return_formula_words` |
| **Lemma 2** (counting form): for p prime, the coefficient of z^k is C(L,k) off the relation lattice {p ∣ 2^L − 3^k} and p·A_p(L,k) on it | `Collatz.trace_lattice_count` |
| **Corollary 4** (v2): Syracuse numerators C(a) of compositions of L into k parts have the same zero-residue proportion as parity words; Theorem 1 for compositions | `Collatz.transfer`, `Collatz.double_count`, `Collatz.beta_compWord`, `Collatz.equidistribution_comp` |
| Rotation invariance, periodic words, cycle equation, Lagarias correspondence | `Collatz.rotation_dvd_iff`, `Collatz.gcd_rotation`, `Collatz.gcd_power`, `Collatz.cycle_equation`, `Collatz.rational_forward`, `Collatz.rational_converse` |

All 34 entries of `CollatzLean/AxiomReport.lean` use only `propext`, `Classical.choice`, `Quot.sound`. No `sorry`, no `native_decide`, no own axioms. CI checks this on every push (`verification/README.md`).

Not formalized: the trace form of Lemma 2, Corollary 3 (spectral radius from the weighted errors), the primitive half of Corollary 4, and the certified numerical lower bounds (Example 5, computer-assisted). The correspondence paper ↔ Lean is in `docs/LEAN_STATEMENTS.md`.

## Layout

| Path | Content |
|---|---|
| `CollatzLean/` | Lean modules; `AxiomReport.lean` |
| `paper/` | manuscript and abstract (canonical source) |
| `verification/` | verification records |
| `supplement/` | scripts, C programs, data, tables, notes (census, experiments, certified bounds) |
| `docs/` | statement correspondence |
| `skripte/` | CI helper (`check_axioms.py`) |

## Build

Lean `leanprover/lean4:v4.37.0-rc1`, Mathlib `v4.37.0-rc1` (commit `31ce06ea`), pinned in `lake-manifest.json`.

```
lake exe cache get
lake build
lake env lean CollatzLean/AxiomReport.lean
```

## Licences

Code (Lean sources, `skripte/`, `supplement/scripts/`, `supplement/c/`): MIT (`LICENSE-MIT.txt`). Text, data, tables and figures: CC BY 4.0 (`LICENSE-CC-BY-4.0.txt`).

## AI assistance

Produced with substantial assistance from Claude (Anthropic) and ChatGPT (OpenAI). The Lean kernel checks the formal statements; the printed proofs and the statement correspondence have not been checked by an independent human expert.
