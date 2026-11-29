# Changes from v1 to v2 (`rstation-equidist-v1.md` → `rstation-equidist-v2.md`)

Basis:
- ChatGPT review `docs/reviews/2026-11-28-chatgpt-equidist-v1.md`, commit `cb126a0`;
- independent validation `docs/reviews/2026-11-28-claude-validation.md`.

v1 and the ChatGPT review are unchanged.

Status legend: **L** = checked by the Lean kernel (CI green); **C** = checked by exact computation; **P** = proof written, checked by AI review only.

| # | Section in v2 | Change | Review ID | Mathematical reason | Status |
|---|---|---|---|---|---|
| 1 | Title, §1, Thm 1 | Theorem 1 renamed „zero-residue frequency“; title and introduction say that only the zero residue class is treated | REV-08, REV-10 | Theorem 1 counts $d\mid\beta_\omega$ only. Rotation permutes the nonzero classes, so the word „equidistribution“ was too broad | P |
| 2 | §1 | „integer cycle“; positive iff $k\ge1$ and $\Delta>0$ | REV-10 | The divisibility criterion characterises all integer cycles (e.g. $\{0\}$ for $k=0$) | L (`cycle_equation`, `positive_cycle_iff`) |
| 3 | §3, §4 | **New Corollary 4**: bijection compositions ↔ words starting with 1, $C(a)=\beta_{\omega(a)}$, double counting $L\cdot\#\{a:d\mid C(a)\}=k\,A_d(L,k)$, primitive version, Theorem 1 for compositions | REV-02 | Rotation invariance of $d\mid\beta$ for $d\mid\Delta$; rotation by $j$ maps $\{\omega_j=1\}$ to $\{\omega_0=1\}$; primitivity is preserved by $\omega$ and by rotation | All words: **L** (`transfer`, `equidistribution_comp`, …). Primitive half: P + C (586 cases, $L\le18$) |
| 4 | §3, §4 | Note that only the zero class transfers | REV-02 (note in review) | Rotation multiplies $\beta$ modulo $d$ by $2^{-1}3^{\omega_0}$ | P |
| 5 | §3 Cor 3(3), §4 | $r>0$ in the statement; proof written out as three steps (Fourier bounds, uniform upper bound, lower bound at a fixed maximising angle) | REV-04 | v1 argument correct but compressed; no change of the statement | P |
| 6 | §4 Thm 1 | Step 1 spelled out (equality in the triangle inequality gives a joint eigenfunction); Step 3 identity $(1+r)^Lr^{-k}=((k/L)^k(1-k/L)^{L-k})^{-1}$ | — (editorial) | Readability; no change of content | L (statement), P (printed proof) |
| 7 | §4 primitive | Absorption made explicit: condition (ii) for $L\ge L_1$, choice of $\kappa_1$, small $L$, case $N^{\rm prim}=0$ | REV-05 | $(\kappa/\kappa_1)^L\to0$ and $L(2^{-h_0/2}/\kappa_1)^L\to0$ | L (`equidistribution_prim`), P (printed proof) |
| 8 | §3 Example 5 (v1: Example 4) | Renumbered; notes that the full computation was rerun and reproduced the data file byte for byte | — (own check CLD-01) | Reproducibility | C |
| 9 | §5 | Lean table extended by Corollary 4; 34 axiom entries; v1 bullet on the lattice-index statement removed; non-formalized parts listed | REV-06, REV-07 | v1 named a statement it did not make | L |
| 10 | §6 | Lower bound for $\log\Delta$ explicitly from a linear-form bound (Baker–Wüstholz); quantifiers of the $3x+q$ equivalence as in the parent manuscript | REV-10 | $\log\Delta\ge L\ln2-O(\log L)$ needs $\lvert L\ln2-k\ln3\rvert\ge L^{-C}$; it does not follow from rounding | P |
| 11 | §7 Paper 8 | Rewritten: scope (restricted and unrestricted), link by Corollary 4, mod‑5 family unrestricted with $k/L\to1$, mod‑7 family restricted with interior $k/L\to1/2$ and limit $1/4$ vs. $1/7$; source version cited | REV-01 | v1 mixed up the two families and ignored the unrestricted results | C (both counts for small parameters) |
| 12 | §7 Papers 216/218 | Rewritten: same exponential type in $q$, but thin class and constant $1/1565$ vs. $0.050$; not the conjecture at its strength | REV-03 (with corrected reasoning) | 218 proves $\log_2q\ge c_kn-O(\log n)$, not $q\ge cL$; the difference is class and constant | P (from the source text) |
| 13 | §9 | Limitation: only the zero class; extension seems to need norm bounds, not claimed | REV-08 | Avoids an unverified claim; feasibility assessed in the validation | P |
| 14 | §10, references | Check script `check_transfer_v2.py`; Baker–Wüstholz added; paper 8 version given; Lean commit `40bd3b8` | REV-01, REV-10 | Reproducibility and sources | C |
| 15 | Abstract | Rewritten for zero-residue wording and Corollary 4 (`rstation-equidist-v2-abstract.md`) | REV-02, REV-08 | Consistency with the text | — |

## Lean changes (all words of Corollary 4)

- **New module** `CollatzLean/Transfer.lean` with `Csyr`, `Csyr_eq_sum`, `compWord`, `beta_compWord`, `compWord_injective`, `exists_compWord`, `dvd_beta_rotate`, `double_count`, `transfer`, `Ncomp_mul`, `Acomp`, `Ncomp`, `equidistribution_comp`.
- **Other files:** `CollatzLean.lean` imports it, and `AxiomReport.lean` has 9 new entries (34 in total). No existing file of the formalization was changed otherwise; no theorem was weakened.
- **CI:** green on `40bd3b8`, 34/34 entries `[propext, Classical.choice, Quot.sound]`, no warnings in `CollatzLean/`.

## Not changed

- The statements of Theorem 1, Lemma 2 and Corollary 3.
- The supplementary material (except the new check script).
- v1 and the ChatGPT review.

## Final corrections after the cross-review (28.11.2026, release freeze)

Source: `docs/reviews/2026-11-28-chatgpt-cross-review-v2.md` (commit `161d0e2`), validated in `docs/reviews/2026-11-28-claude-cross-review-closure.md`. Text only; the Lean sources are unchanged since `40bd3b8`.

| # | Place | Change | Review ID | Status |
|---|---|---|---|---|
| 16 | §7 | Literature search extended to the rStation record up to paper 243 (239–243 read in full; no newer versions of 8, 216, 218). No new overlap | — (validation, open point 2) | P |
| 17 | §7 Papers 216/218 | Setting (primitive nonconstant words, $2^n-3^u>0$), condition $M\ge s(h)+1$ of 218 Theorem 1, and the exponential rate restricted to unit-rotation codings by at most $k$ intervals, $n\ge2k+1$, with input (I5) and the digit bound | XR-01 | P (from the source text) |
| 18 | §3 Cor 4(2), (3); §4 Cor 4 Part 3 | Ratio forms only where the denominator is positive; product identities stated for all $1\le k\le L$; empty primitive case $k=L\ge2$ named; primitive error bound written out | XR-02 | P |
| 19 | §1, §5, §9; `docs/LEAN_STATEMENTS.md` | Formalized part of Corollary 4 limited to the product identities and the error bound for all words; ratio and closed binomial form marked as elementary consequences; hypotheses of the Lean declarations listed | XR-03 | L (no Lean change) |
| 20 | §4 primitive | Sum over $m\mid\gcd(L,k)$, $m\ge2$, with base words $\binom{L/m}{k/m}$; small lengths $1\le L<L_1$ | XR-04 | P |
| 21 | Abstract | $p\ge5$; primitive bound with $N^{\rm prim}_{L,k}$ and $\kappa'$; certified values named as normalized spectral radii at $r=\gamma/(1-\gamma)$ | XR-05 | — |
| 22 | §6 | Uniform $\kappa$: relative asymptotic only for $d(L)(L+1)\kappa^L\to0$; size of $-\ln\kappa$ not implied by Theorem 1 | XR-06 | P |
| 23 | §4 after Cor 4 | "Only the zero class transfers" replaced by the scope of the argument: any residue set invariant under multiplication by 2 and 3 | XR-07 | P |
| 24 | Manuscript, new file `rstation-equidist-v2-title.md` | Title line removed from the manuscript and kept as a separate file, matching the rStation fields title – abstract – manuscript | — (editorial) | — |
| 25 | §7 Papers 216/218; §4 primitive | Editorial notes E1 and E2 of the final acceptance check: continued fraction of $a'/M$ with $a'$ the inverse of $h/\gcd(h,n)$ modulo $M$; index range $1\le L<L_1$ in the definition of $\kappa'$ | E1, E2 (`2026-11-29-chatgpt-final-check-v2.md`) | — |
| 26 | Abstract; all sections; References; §5, §8, §10 | Adapted to the rStation publishing guide: abstract shortened to 259 words (limit 300) and made self-contained; numbered citations [1]–[14] in order of first citation; every reference with DOI or stable URL, rStation papers with version URLs; supplement ZIP (`submission/supplement.zip`, scripts and data for Example 5 and Corollary 4, Lean sources, manifest) and fixed repository commit `40bd3b8` for the archived computations; licenses named. No change of mathematical content | — (rStation rules) | C (supplement scripts rerun from the ZIP) |
| 27 | §7, §10; supplement README | Non-blocking notes C-01 and C-03 of the rStation compliance check (`2026-11-29-chatgpt-rstation-compliance-v2.md`): numpy named as dependency; `check_axioms.py` called with its two arguments; "later commits do not change the Lean sources"; citation [11], [12] written separately | C-01, C-03 | C |
