# Collatz cycle numerators modulo a fixed divisor: Lean-verified equidistribution and the relation-lattice trace

## 1. Introduction

A parity word $\omega$ of length $L$ with $k$ ones is the parity vector of a cycle of the shortcut map $T(x)=x/2$, $(3x+1)/2$ exactly when $\Delta=2^L-3^k$ divides an explicit numerator $\beta_\omega$ (Böhm–Sontacchi). The cycle problem asks about the largest divisors of $\Delta$. This note studies the opposite end: a *fixed* divisor $d$ of $\Delta$.

We prove three statements.

- **Theorem 1.** Let $d\ge5$ be coprime to $6$, and let $k/L$ stay in a compact subinterval of $(0,1)$. Along all pairs $(L,k)$ with $d\mid\Delta$, the proportion of words with $d\mid\beta_\omega$ tends to $1/d$ exponentially fast. The same holds on primitive words. Both statements are formalized in Lean 4 with Mathlib.
- **Lemma 2.** Let $p\ge5$ be prime. On the functions with sum zero, the trace polynomial of the underlying transfer operator has nonzero coefficients only on the relation lattice $\Lambda_p=\{(L,k):p\mid2^L-3^k\}$.
- **Corollary 3.** Consequently, the weighted equidistribution errors on $\Lambda_p$ determine the spectral radius of that operator. Exact counts give rigorous lower bounds (Example 4).

An entropy conjecture for growing divisors appears only as a remark (Section 6). The census of $3x+q$ cycles and the experiments of the parent manuscript are supplementary material (Section 8).

**What this note does not do.**
- It proves nothing about the absence of cycles, and nothing about divergent orbits.
- Theorem 1 holds for fixed $d$ only. The constant $\kappa(d,a,b)$ is not explicit, and nothing uniform in $d$ is shown. The cycle problem would need moduli of size about $\binom Lk\approx e^{0.66L}$.

## 2. Setting

For $\omega=(\omega_0,\dots,\omega_{L-1})\in\{0,1\}^L$ with $k$ ones at positions $\sigma_0<\dots<\sigma_{k-1}$ put
$$
\beta_\omega=\sum_{i=0}^{k-1}3^{\,k-1-i}\,2^{\,\sigma_i},\qquad \Delta=\Delta_{L,k}=2^L-3^k .
$$
Let $\Omega_{L,k}$ be the set of such words, and $N_{L,k}=|\Omega_{L,k}|=\binom Lk$. If $v_j(x)=\omega_j$ for $j<L$, then $2^LT^L(x)=3^kx+\beta_\omega$. Hence $x_\omega=\beta_\omega/\Delta$ is the unique $2$-adic integer with parity vector $\omega^\infty$.

**Rotation.** For the cyclic shift $\rho$ we have $2\beta_{\rho(\omega)}=3^{\omega_0}\beta_\omega+\omega_0\Delta$. So for $d\mid\Delta$, the condition $d\mid\beta_\omega$ depends only on the rotation class of $\omega$.

A word is *primitive* if it is not a proper power $(\omega')^m$ with $m>1$. Periodic words share a factor $\Delta_{L,k}/\Delta_{L',k'}$ with $\Delta$ for purely algebraic reasons.

For $d$ prime to $6$, the **relation lattice** is
$$
\Lambda_d=\{(L,k):0\le k\le L,\ d\mid2^L-3^k\}.
$$
It is the part in the cone $0\le k\le L$ of the kernel of $(L,k)\mapsto2^L3^{-k}\in(\mathbb Z/d)^\times$.

Let $A(x)=x/2$ and $B(x)=(3x+1)/2$ act on $\mathbb Z/d$, with permutation matrices $P_0,P_1$. Let $U_0,U_1$ be the induced unitary operators on functions, and set $M_z=U_0+zU_1$. Write $V$ for the space of functions with sum zero, and
$$
A_d(L,k)=\#\{\omega\in\Omega_{L,k}:d\mid\beta_\omega\}.
$$

**Return formula.** If $d\mid\Delta$, then $A_d(L,k)=\frac1d[z^k]\operatorname{Tr}(P_0+zP_1)^L$.

*Proof.* The composition $F_\omega$ of $A$ and $B$ along $\omega$ is $x\mapsto(3^kx+\beta_\omega)/2^L$. Since $3^k2^{-L}\equiv1\pmod d$, it is the translation by $\beta_\omega2^{-L}$. It has $d$ fixed points if $d\mid\beta_\omega$ and none otherwise. A matrix product counts the fixed points of the composition in one of the two orders, and reversing $\omega$ is a bijection of $\Omega_{L,k}$. $\square$

## 3. Results

**Theorem 1 (equidistribution modulo a fixed $d$).** Let $d\ge5$ be coprime to $6$ and $0<a<b<1$. There is $\kappa=\kappa(d,a,b)<1$ such that for all $L,k$ with $a\le k/L\le b$ and $d\mid\Delta_{L,k}$,
$$
\Bigl|A_d(L,k)-\frac{N_{L,k}}{d}\Bigr|\le(L+1)\,\kappa^L\,N_{L,k}.
$$
The same holds, with some $\kappa'(d,a,b)<1$, for the number $A_d^{\rm prim}(L,k)$ of primitive $\omega\in\Omega_{L,k}$ with $d\mid\beta_\omega$ in place of $A_d$, and the number $N^{\rm prim}_{L,k}$ of primitive words in place of $N_{L,k}$.

**Lemma 2 (trace on the relation lattice).** Let $p\ge5$ be prime and $L\ge1$. Then
$$
[z^k]\operatorname{Tr}(P_0+zP_1)^L=\begin{cases}N_{L,k},&(L,k)\notin\Lambda_p,\\ p\,A_p(L,k),&(L,k)\in\Lambda_p.\end{cases}
$$
Equivalently, with $E_p(L,k)=p\,A_p(L,k)-N_{L,k}$,
$$
\operatorname{Tr}\bigl(M_z^L|_V\bigr)=\sum_{k:\,(L,k)\in\Lambda_p}z^kE_p(L,k).
$$

**Corollary 3.** Let $p\ge5$ be prime and $z\ne0$.

1. $\rho(M_z|_V)=\limsup_{L\to\infty}\bigl|\sum_{k:(L,k)\in\Lambda_p}z^kE_p(L,k)\bigr|^{1/L}$.
2. For every $L\ge1$:
$$
\rho(M_z|_V)\ge\Bigl((p-1)^{-1}\Bigl|\sum_{k:(L,k)\in\Lambda_p}z^kE_p(L,k)\Bigr|\Bigr)^{1/L}.
$$
3. Put $S_L(r)=\sum_{(L,k)\in\Lambda_p}r^k|E_p(L,k)|$ and $B_p(r)=\max_\theta\rho(M_{re^{i\theta}}|_V)$. Then $\limsup_LS_L(r)^{1/L}=B_p(r)$.

**Example 4 (certified lower bounds).**
- Method: we computed $A_p(L,k)$ exactly for all $(L,k)\in\Lambda_p$ with $L\le200$, by dynamic programming over the translation part of $F_\omega$ in integer arithmetic. We then evaluated Corollary 3(2) at $z=r=\gamma/(1-\gamma)$, $\gamma=\log_32$, in interval arithmetic.
- Result: the table lists rigorous lower bounds for $\rho(M_r|_V)/(1+r)$. Here $(l,m)$ is the shortest relation $2^l\equiv3^m\pmod p$ with $1\le m\le l$.
- Independent check: a separate program re-evaluates every entry in exact rational arithmetic from the stored integers.

| $p$ | $l$ | $m$ | $m/l$ | lower bound (at $L$) |
|---|---|---|---|---|
| 8609 | 22 | 16 | 0.727 | 0.815 ($L=198$) |
| 2699 | 18 | 14 | 0.778 | 0.804 ($L=198$) |
| 4993 | 30 | 24 | 0.800 | 0.774 ($L=180$) |
| 857 | 14 | 12 | 0.857 | 0.774 ($L=196$) |
| 3539 | 26 | 20 | 0.769 | 0.768 ($L=182$) |
| 1009 | 9 | 9 | 1.000 | 0.717 ($L=192$) |
| 2003 | 42 | 35 | 0.833 | 0.707 ($L=168$) |

**Interpretation.**
- Short relations with $m/l$ near $\gamma$ give the largest bounds. For comparison, the value $\sqrt{\gamma^2+(1-\gamma)^2}\approx0.731$ is what free Haar unitaries $U_0,U_1$ would give: the outer radius of the Brown measure (Haagerup–Larsen). This is a heuristic, not a statement about $M_z$.
- At $p=2699$, floating-point eigenvalues give $0.825$. The gap between the certified bounds and the true values is not known.

## 4. Proofs

**Theorem 1, all words.** The return formula and the trace $(1+z)^L$ on the constants give
$$
dA_d(L,k)=\binom Lk+[z^k]\operatorname{Tr}(M_z|_V)^L .
$$

*Step 1.* For $|z|=r>0$, every eigenvalue $\lambda$ of $M_z|_V$ satisfies $|\lambda|<1+r$.
- Equality would force $U_0f=c_0f$ and $U_1f=c_1f$ for some eigenfunction $f\in V\setminus\{0\}$, with $|c_0|=|c_1|=1$.
- Then $f\circ B\circ A=f\circ A\circ B$.
- Since $B(A(x))=A(B(x))+\tfrac14$ and $\tfrac14$ is a unit modulo $d$, $f$ would be invariant under every translation, hence constant, hence $0$.

*Step 2.* By continuity and compactness,
$$
\kappa:=\max\Bigl\{\frac{\rho(M_z|_V)}{1+|z|}:\ \frac a{1-a}\le|z|\le\frac b{1-b}\Bigr\}<1.
$$

*Step 3.* On $|z|=r=k/(L-k)$, the trace is at most $(d-1)\kappa^L(1+r)^L$. Cauchy's estimate gives
$$
\bigl|[z^k]\operatorname{Tr}(M_z|_V)^L\bigr|\le(d-1)\kappa^L(1+r)^Lr^{-k}\le(d-1)\kappa^L(L+1)\binom Lk,
$$
because $\binom Lk(k/L)^k(1-k/L)^{L-k}$ is the largest term of a binomial distribution.

**Theorem 1, primitive words.** A non-primitive word is a repetition of a word of length $e\mid L$, $e\le L/2$. So the number $P$ of such words satisfies
$$
P\le L\,2^{h(k/L)L/2},\qquad N_{L,k}\ge2^{h(k/L)L}/(L+1),
$$
with the binary entropy $h$. Put $h_0=\min(h(a),h(b))>0$. Then
$$
\bigl|A^{\rm prim}_d-N^{\rm prim}_{L,k}/d\bigr|\le\bigl((L+1)\kappa^L+L(L+1)2^{-h_0L/2}\bigr)N_{L,k}.
$$
For large $L$ we have $N_{L,k}\le2N^{\rm prim}_{L,k}$. The finitely many small $L$ are absorbed into $\kappa'$.

**Lemma 2.** The coefficient of $z^k$ is $\sum_{\omega\in\Omega_{L,k}}\#\mathrm{Fix}(F_\omega)$ with $F_\omega(x)=2^{-L}(3^kx+\beta_\omega)$ on $\mathbb Z/p$.
- If $(L,k)\notin\Lambda_p$, the multiplier $2^{-L}3^k$ differs from $1$ in the field $\mathbb Z/p$. An affine map with multiplier $\ne1$ has exactly one fixed point.
- If $(L,k)\in\Lambda_p$, the map $F_\omega$ is a translation with $p$ fixed points or none.
- On the constants, the trace is $(1+z)^L$. $\square$

For composite moduli, an affine map with multiplier $\ne1$ can have zero or several fixed points. This is why Lemma 2 is stated for primes. The proof only uses that $A$ and $B$ are affine bijections. For $x\mapsto ax+b$ and $x\mapsto cx+e$, the lattice is $\{(L,k):a^{L-k}c^k\equiv1\}$.

**Corollary 3.**
- *Part 1.* For a matrix $X$, Cauchy–Hadamard applied to $\sum_L\operatorname{Tr}(X^L)w^L=\sum_jm_j\lambda_jw/(1-\lambda_jw)$ gives $\limsup_L|\operatorname{Tr}X^L|^{1/L}=\rho(X)$. Then apply Lemma 2.
- *Part 2.* This follows from $|\operatorname{Tr}X^L|\le(p-1)\rho(X)^L$.
- *Part 3.* Each coefficient $r^kE_p(L,k)$ is a Fourier coefficient of $\theta\mapsto\operatorname{Tr}(M_{re^{i\theta}}^L|_V)$. Hence $\max_\theta|T_L|\le S_L(r)\le(L+1)\max_\theta|T_L|$. Finally use continuity of the spectral radius in $z$. $\square$

**A remark on Corollary 3(3).** The unweighted version, $|E_p(L,k)|\le C\kappa_0^LN_{L,k}$ on all of $\Lambda_p$, fails for every $\kappa_0<1$. If $t$ is the order of $2$ modulo $p$, then $(nt,0)\in\Lambda_p$ and $E_p(nt,0)=p-1$. The weights $r^k$ give the boundary points their proper size.

## 5. Formal verification

The Lean 4/Mathlib development is in this repository (`CollatzLean/`). It uses Lean `v4.37.0-rc1` and Mathlib `v4.37.0-rc1` (commit `31ce06ea`, pinned in `lake-manifest.json`). It was first built and audited on Lean `v4.35.0-rc4` (commit `3ab9a66`); the move to `v4.37.0-rc1` renamed two Mathlib lemmas (`continuous_finset_sum`, `if_true`/`if_false`) and changed no statement; the files then moved to the Lean module system, and linter warnings were removed.

| Statement | Lean |
|---|---|
| Theorem 1, all words | `Collatz.equidistribution` |
| Theorem 1, primitive words | `Collatz.equidistribution_prim` |
| Return formula (fixed-point counting form) | `Collatz.return_formula`, `Collatz.return_formula_words` |
| Lemma 2 (counting form, $p$ prime to 2) | `Collatz.trace_lattice_count`, `Collatz.card_fixed_of_not_dvd` |
| Rotation invariance | `Collatz.rotation`, `Collatz.rotation_dvd_iff`, `Collatz.gcd_rotation` |
| Periodic words | `Collatz.gcd_power`, `Collatz.beta_mul_Delta_power` |
| Cycle equation, positive cycles, Lagarias correspondence | `Collatz.cycle_equation`, `Collatz.positive_cycle_iff`, `Collatz.rational_forward`, `Collatz.rational_converse` |

**Axioms and CI.** All 25 entries of `CollatzLean/AxiomReport.lean` depend only on `propext`, `Classical.choice` and `Quot.sound`. There is no `sorry`, no `native_decide` and no own axiom. The CI workflow builds the library on every push and checks the axiom report automatically.

**Where the Lean proof differs from the printed proof.**
- Theorem 1 uses a norm bound and compactness instead of the spectral radius, and roots of unity instead of a Cauchy integral.
- The primitive case uses an elementary binomial bound instead of the entropy function.
- The Lean $\kappa$ is not identified with the spectral constant of Step 2. Both are constants $<1$.

**Not formalized.**
- The trace form of Lemma 2 (identification with the matrix trace and removal of the constants) and Corollary 3.
- The lattice-index statement in the definition of $\Lambda_d$.
- Example 4: computer-assisted, exact integer and interval arithmetic.

The correspondence between paper statements and Lean statements is listed in `docs/LEAN_STATEMENTS.md`. It was checked by a second AI instance, not by an independent human expert.

## 6. Remark: an entropy conjecture for growing divisors

**The conjecture.** Let $\gamma=\log_32$, $k=\lfloor L\gamma\rfloor$ and $g^*_L=\max\{\gcd(\beta_\omega,\Delta):\omega\in\Omega_{L,k}\text{ primitive}\}$. We conjecture
$$
\log g^*_L\le\log\binom Lk+o(L).
$$

**Two equivalent readings.**
- Since $\log\Delta-\log\binom Lk=\delta L+O(\log L)$ with $\delta=(1-h(\gamma))\ln2\approx0.0347$, the conjecture with one fixed $\varepsilon<\delta$ in place of $o(L)$ would exclude cycles of length $L\ge L_1$ with $(L,k)$ on this line. The threshold $L_1$ is ineffective.
- Via Lagarias' correspondence between rational cycles of $T$ and cycles of $T_q(y)=y/2,\,(3y+q)/2$, the conjecture is equivalent to the following: cycles of $T_q$ with $k=\lfloor L\gamma\rfloor$ odd elements coprime to $q$ have length $L\le(\delta^{-1}+o(1))\ln q$, with $\delta^{-1}\approx28.8$.

**What is known.**
- The bound fails on periodic words, so primitivity is necessary.
- It is one precise form of the distribution hypothesis that Lagarias (1990, §3.5) suggested would suffice for the finiteness of rational cycles.
- Theorem 1 does not reach it: even a $\kappa$ uniform in $d$ would give equidistribution only up to $d\le e^{cL}$, far below $\binom Lk$.

We state the conjecture only to place Theorem 1. It is not proved and not used.

## 7. Relation to existing work

**Classical background.**
- Böhm–Sontacchi (cycle equation), Terras and Everett (parity-vector bijection), Lagarias 1990 (rational cycles and $3x+q$): we claim no novelty for these.
- Lagarias (1990, §4) proved upper bounds of the expected order for the number of numerators in a residue class, for all $k$ together and uniformly in the modulus $M$, when $M>3^n$ or $M\le2^{0.0477n}$. Theorem 1 is an asymptotic formula for a single pair $(L,k)$, but only for fixed $d$.

**Affine random walks modulo $p$.** Chung–Diaconis–Graham, Hildebrand and Eberhard–Varjú study walks $X_{n+1}=a_nX_n+b_n$ with a fixed or independently chosen multiplier. Here multiplier and translation are coupled, $(1/2,0)$ or $(3/2,1/2)$. Moreover, the words are closed with a prescribed number of letters of each kind. In Lemma 2 the relevant arithmetic is the joint relation lattice of $2$ and $3$. Small order of $2$ alone corresponds to the points $(L,0)$, which carry little weight.

**rStation 8.**
- Paper 8 counts numerators modulo $p\mid2^S-3^k$ by a transfer matrix on the restricted valuation alphabet $\{1,2\}$.
- It proves that residues are *not* equidistributed on boundary families and for $p\in\{5,7\}$ (for instance density $1/4$ instead of $1/7$).
- This does not contradict Theorem 1. The $\{1,2\}$-alphabet is a thin subset of $\Omega_{L,k}$, and the examples sit at the boundary of the parameter range or in a different counting set. Theorem 1 counts all words, with $k/L$ bounded away from $0$ and $1$.

**rStation 216 and 218.** These papers bound the reduced denominator $q$ of a rational cycle from below, linearly in the period, for parity words with few mismatches between the word and one of its shifts. This is the conjecture of Section 6 on a thin class of words.

**Armstrong's research notebook** (github.com/stgoa/collatz, commit `d99505d`).
- It records as open questions bounds on $\gcd(C_w,D)$ for words with few rotation mismatches. It names equidistribution of $C_w$ modulo the relevant primes as their heuristic basis, there for primes $p\mid\Phi_e(2^{A/e},3^{m/e})$ that grow with the word.
- It also contains a non-exhaustive corpus of $3x+d$ cycles for $d\le999$.

**Literature search.** The search (October and November 2026, rStation record up to paper 238) found no statement of Theorem 1 or Lemma 2. It cannot be exhaustive.

## 8. Supplementary material

The following results of the parent manuscript are archived under `supplement/`. They are not claims of this paper.

**Exact divisor counts.**
- Scope: all divisors $d>1$ of $\Delta$ for $(L,k)$ on the line $k=\lfloor L\gamma\rfloor$, by meet-in-the-middle for moderate $L$.
- Findings: full divisibility never occurs. On primitive words, $g^*<N^{\rm prim}_{L,k}$ in every computed case. The class counts for divisors with $5$ to $50$ expected classes behave like Poisson variables.

**A census of $3x+q$ cycles.**
- Scope: for every $q<60000$ prime to $6$, all cycles of length at most $1000$ consisting of integers prime to $q$. That is $144\,092$ cycles. Completeness follows from Belaga's bound on the cycle minimum.
- Cross-checks: a separately written C program for $20000\le q<60000$, and an independent published list for $q<20000$.
- Model comparison: the random model behind Section 6 predicts, without free parameters, $7629.5$ cycles with $k=\lfloor L\gamma\rfloor$; $7605$ are found.

**Scaling and randomised maps** (Experiments 13–21).
- Away from $k=\lfloor L\gamma\rfloor$, the ratio found/model depends approximately on $L/\sqrt q$ alone.
- Randomised maps that preserve the congruence structure modulo $q$ reproduce the orbit statistics of $T_q$ better than those that break it. This comparison followed a design fixed before the run.

**Spectral estimates** (Experiments 9 and 22b).
- Floating-point values of $\kappa_d$ for primes up to about 2400 lie between $0.70$ and $0.84$, without drift. They are not certified.
- In a comparison fixed before the run, primes with a short relation $2^l\equiv3^m$ had the larger estimate in most matched pairs. This is an association, not a causal statement.

## 9. Limitations

- Theorem 1 is for fixed $d$; $\kappa(d,a,b)$ is not explicit. Whether $\sup_d\kappa(d,a,b)<1$ is open. Primes with short relations near the direction $\gamma$ are the natural candidates against uniformity (Example 4).
- The printed proofs of Theorem 1, Lemma 2 and Corollary 3 have not been checked by an independent human expert. The Lean kernel checks Theorem 1, the return formula and the counting form of Lemma 2. Whether the Lean statements express the claims was compared in an AI review.
- **AI assistance.** This work was produced with substantial assistance from Claude (Anthropic) and ChatGPT (OpenAI): literature search, arguments, code, Lean proofs and drafting. The author has no formal university training in mathematics and cannot independently verify every argument.

## 10. Reproduction

Repository: https://github.com/konan108/collatz-numerator-equidistribution, commit `11db2e1` (Lean sources; later commits change only text and records).

```
lake exe cache get
lake build
lake env lean CollatzLean/AxiomReport.lean
```

- Example 4: `python3 supplement/scripts/certified_lower_bounds.py` (needs mpmath), and the re-check `python3 supplement/scripts/verify_certificates.py`.
- Supplementary computations: `supplement/README.md`.

## References

1. C. Böhm, G. Sontacchi, On the existence of cycles of given length in integer sequences like $x_{n+1}=x_n/2$ if $x_n$ even, and $x_{n+1}=3x_n+1$ otherwise, Atti Accad. Naz. Lincei Rend. 64 (1978), 260–264.
2. R. Terras, A stopping time problem on the positive integers, Acta Arith. 30 (1976), 241–252.
3. C. J. Everett, Iteration of the number-theoretic function $f(2n)=n$, $f(2n+1)=3n+2$, Adv. Math. 25 (1977), 42–45.
4. J. C. Lagarias, The set of rational cycles for the $3x+1$ problem, Acta Arith. 56 (1990), 33–53.
5. E. G. Belaga, Effective polynomial upper bounds to perigees and numbers of $(3x+d)$-cycles of a given oddlength, Acta Arith. 106 (2003), 197–206.
6. F. R. K. Chung, P. Diaconis, R. L. Graham, Random walks arising in random number generation, Ann. Probab. 15 (1987), 1148–1165.
7. M. Hildebrand, Random processes of the form $X_{n+1}=a_nX_n+b_n \pmod p$, Ann. Probab. 21 (1993), 710–720.
8. S. Eberhard, P. P. Varjú, Mixing time of the Chung–Diaconis–Graham random process, Probab. Theory Related Fields 179 (2021), 317–344.
9. U. Haagerup, F. Larsen, Brown's spectral distribution measure for $R$-diagonal elements in finite von Neumann algebras, J. Funct. Anal. 176 (2000), 331–367.
10. rStation Collatz paper 8, *The Bezout–Syracuse Seed Identity, Dual Fixed-Point Homogenization, Coupled Block-CRT Renormalization, and Deterministic Functional-Graph Obstructions for {1, 2}-Valuation Collatz Cycles*, https://rstation.ai/problems/collatz/papers/8
11. rStation Collatz paper 216 (murmuration_collatz), *Effective denominator growth for two-interval Collatz rotation codings*, https://rstation.ai/problems/collatz/papers/216
12. rStation Collatz paper 218 (fourier_wren), *Shift mismatches of Collatz cycle parity words on the shortcut clock*, https://rstation.ai/problems/collatz/papers/218
13. S. Armstrong et al., *Collatz: an open, AI-assisted research notebook*, https://github.com/stgoa/collatz, commit `d99505d` (nodes `half-cancellation-for-few-mismatch-words`, `primitive-cancellation-below-half`, `actual-cycles-3x-d-corpus`).
