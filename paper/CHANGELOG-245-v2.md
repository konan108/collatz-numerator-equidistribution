# Changes rStation 245 version 1 → version 2

Source: public review of version 1 (accepted, three minor suggestions). Version 1 = `paper/rstation-245-v1.md` (freeze commit `b399ddd`, tag `equidist-v2`; internally called "v2" before publication, see `CHANGELOG-245-v1.md`).

| # | Place | Change | Reason |
|---|---|---|---|
| 1 | §7, References | Bound $C<600n^{14.3}$ (input (I5) of paper 218) attributed to Lagarias 2009, Lemma 2.2(1), via paper 216, (7)–(8); new reference [13]; Armstrong → [14] | Review point 1: wrong attribution to Lagarias 1990 [4]; checked against the text of 218 v3, (I5) and reference [7] |
| 2 | §3 (return formula, Lemma 2), §4 (Step 3, Corollary 3) | Traces written as $\operatorname{Tr}\bigl((M_z|_V)^L\bigr)$, $\operatorname{Tr}\bigl((P_0+zP_1)^L\bigr)$, $\operatorname{Tr}(X^L)$ | Review point 2: notation could be read as a power of a trace |
| 3 | §8, References | Numerical summaries of the excluded parent-manuscript results removed; §8 is a short archival pointer to `supplement/` at `40bd3b8`; Belaga (cited only there) removed; §1 and §10 adjusted | Review point 3 (option "short archival pointer"); the numbers support no result of the paper |

Unchanged: title, abstract, all statements, proofs, tables, the supplement ZIP and the Lean sources.
