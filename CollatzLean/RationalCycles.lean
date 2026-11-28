module

/-
  Collatz v19.5 -- Lean formalisation, stage 3.
  Paper: the maps `T_q(y) = y/2, (3y+q)/2`, the cycle equation `Δ y = q β` for them,
  minimal period versus primitivity (Definition 2.5, Lemma 2.6, Corollary 2.7 with minimality),
  and Proposition 5.1 (Lagarias: rational cycles of `T` ↔ cycles of `T_q` prime to `q`).
-/
public import CollatzLean.CycleEquation
public import Mathlib.Dynamics.PeriodicPts.Defs
public import Mathlib.Tactic.Push
public import Mathlib.RingTheory.Int.Basic
public import Mathlib.RingTheory.Coprime.Lemmas
public import Mathlib.Tactic.IntervalCases

@[expose] public section

namespace Collatz

/-- `T_q(y) = y/2` (y even), `(3y+q)/2` (y odd). `T_1 = T`. -/
def Tq (q : ℤ) (y : ℤ) : ℤ := if y % 2 = 0 then y / 2 else (3 * y + q) / 2

lemma Tq_one : Tq 1 = T := by funext y; rfl

/-- First `L` parities of the `T_q`-orbit of `y`. -/
def paritiesQ (q : ℤ) : ℤ → ℕ → List Bool
  | _, 0 => []
  | y, n + 1 => odd? y :: paritiesQ q (Tq q y) n

lemma paritiesQ_one : paritiesQ 1 = parities := by
  funext y n; induction n generalizing y with
  | zero => rfl
  | succ n ih => simp [paritiesQ, parities, ih, Tq_one]

lemma two_mul_Tq (q : ℤ) (hq : q % 2 = 1) (y : ℤ) :
    2 * Tq q y = 3 ^ (if odd? y then 1 else 0) * y + bit (odd? y) * q := by
  unfold Tq odd? bit
  rcases Int.emod_two_eq_zero_or_one y with h | h
  · simp [h]; omega
  · simp [h]; omega

/-- Lemma 2.2 for `T_q`: `2^L T_q^L(y) = 3^k y + q β_ω`. -/
theorem affine_iterate_q (q : ℤ) (hq : q % 2 = 1) (L : ℕ) (y : ℤ) :
    2 ^ L * ((Tq q)^[L] y) = 3 ^ ones (paritiesQ q y L) * y + q * beta (paritiesQ q y L) := by
  induction L generalizing y with
  | zero => simp [paritiesQ, ones, beta]
  | succ n ih =>
    have h1 := ih (Tq q y)
    have h2 := two_mul_Tq q hq y
    simp only [Function.iterate_succ_apply, paritiesQ, beta, ones_cons]
    rw [pow_succ]
    calc 2 ^ n * 2 * (Tq q)^[n] (Tq q y) = 2 * (2 ^ n * (Tq q)^[n] (Tq q y)) := by ring
      _ = 2 * (3 ^ ones (paritiesQ q (Tq q y) n) * Tq q y + q * beta (paritiesQ q (Tq q y) n)) := by rw [h1]
      _ = 3 ^ ones (paritiesQ q (Tq q y) n) * (2 * Tq q y) + q * (2 * beta (paritiesQ q (Tq q y) n)) := by ring
      _ = _ := by rw [h2]; cases odd? y <;> simp [bit, pow_add] <;> ring

lemma step_of_eq_q (q : ℤ) (hq : q % 2 = 1) (b : Bool) (ω : List Bool) (y : ℤ)
    (h : Delta (b :: ω) * y = q * beta (b :: ω)) :
    odd? y = b ∧ Delta (ω ++ [b]) * Tq q y = q * beta (ω ++ [b]) := by
  have hD : Delta (b :: ω) % 2 = 1 := Delta_odd _ (by simp)
  have hpar : odd? y = b := by
    have hb : beta (b :: ω) % 2 = bit b % 2 := by
      simp only [beta]
      have : (3 : ℤ) ^ ones ω % 2 = 1 := Int.odd_iff.mp (Odd.pow (by decide))
      rw [Int.add_mul_emod_self_left, Int.mul_emod, this, mul_one, Int.emod_emod_of_dvd _ (dvd_refl _)]
    have hy : y % 2 = bit b % 2 := by
      have e1 : (Delta (b :: ω) * y) % 2 = y % 2 := by rw [Int.mul_emod, hD, one_mul, Int.emod_emod_of_dvd _ (dvd_refl _)]
      have e2 : (q * beta (b :: ω)) % 2 = bit b % 2 := by
        rw [Int.mul_emod, hq, one_mul, Int.emod_emod_of_dvd _ (dvd_refl _), hb]
      rw [← e1, h, e2]
    unfold odd?; cases b <;> simp [bit] at hy ⊢ <;> omega
  refine ⟨hpar, ?_⟩
  have hT := two_mul_Tq q hq y
  rw [hpar] at hT
  have hrot := rotation b ω
  rw [Delta_rotate]
  have : 2 * (Delta (b :: ω) * Tq q y) = 2 * (q * beta (ω ++ [b])) := by
    calc 2 * (Delta (b :: ω) * Tq q y) = Delta (b :: ω) * (2 * Tq q y) := by ring
      _ = 3 ^ (if b then 1 else 0) * (Delta (b :: ω) * y) + bit b * q * Delta (b :: ω) := by rw [hT]; ring
      _ = q * (3 ^ (if b then 1 else 0) * beta (b :: ω) + bit b * Delta (b :: ω)) := by rw [h]; ring
      _ = 2 * (q * beta (ω ++ [b])) := by rw [← hrot]; ring
  linarith

lemma walk_q (q : ℤ) (hq : q % 2 = 1) (u : List Bool) : ∀ (v : List Bool) (y : ℤ), (u ++ v) ≠ [] →
    Delta (u ++ v) * y = q * beta (u ++ v) →
    paritiesQ q y u.length = u ∧ Delta (v ++ u) * (Tq q)^[u.length] y = q * beta (v ++ u) := by
  induction u with
  | nil => intro v y _ h; simp_all [paritiesQ]
  | cons b u ih =>
    intro v y _ h
    have h1 := step_of_eq_q q hq b (u ++ v) y (by simpa using h)
    have h2 := ih (v ++ [b]) (Tq q y) (by simp) (by simpa [List.append_assoc] using h1.2)
    refine ⟨?_, ?_⟩
    · simp [paritiesQ, h1.1, h2.1]
    · simpa [Function.iterate_succ_apply, List.append_assoc] using h2.2

/-- Cycle equation for `T_q` (`q` odd): `T_q^L(y) = y` with parity word `ω` ⟺ `Δ_ω y = q β_ω`. -/
theorem cycle_equation_q (q : ℤ) (hq : q % 2 = 1) (ω : List Bool) (hω : ω ≠ []) (y : ℤ) :
    ((Tq q)^[ω.length] y = y ∧ paritiesQ q y ω.length = ω) ↔ Delta ω * y = q * beta ω := by
  constructor
  · rintro ⟨hc, hp⟩
    have h := affine_iterate_q q hq ω.length y
    rw [hp, hc] at h
    unfold Delta; linarith
  · intro h
    have hw := walk_q q hq ω [] y (by simpa using hω) (by simpa using h)
    simp only [List.append_nil, List.nil_append] at hw
    refine ⟨?_, hw.1⟩
    have hD := Delta_ne_zero ω hω
    have : Delta ω * (Tq q)^[ω.length] y = Delta ω * y := by rw [hw.2, h]
    exact mul_left_cancel₀ hD this

/-! ### Primitive words and minimal periods -/

/-- **Definition 2.5.** `ω` is periodic if it is `u^m` with `m > 1`; primitive otherwise. -/
def Primitive (ω : List Bool) : Prop :=
  ¬ ∃ (u : List Bool) (m : ℕ), 1 < m ∧ ω = (List.replicate m u).flatten

lemma paritiesQ_add (q : ℤ) (y : ℤ) (a b : ℕ) :
    paritiesQ q y (a + b) = paritiesQ q y a ++ paritiesQ q ((Tq q)^[a] y) b := by
  induction a generalizing y with
  | zero => simp [paritiesQ]
  | succ a ih =>
    rw [show a + 1 + b = (a + b) + 1 by omega]
    simp [paritiesQ, ih, Function.iterate_succ_apply]

lemma paritiesQ_periodic (q : ℤ) (y : ℤ) (p : ℕ) (hp : (Tq q)^[p] y = y) :
    ∀ m : ℕ, paritiesQ q y (m * p) = (List.replicate m (paritiesQ q y p)).flatten := by
  intro m
  induction m with
  | zero => simp [paritiesQ]
  | succ m ih =>
    rw [show (m + 1) * p = p + m * p by ring, paritiesQ_add, hp, ih, List.replicate_succ, List.flatten_cons]

lemma length_paritiesQ (q y : ℤ) (n : ℕ) : (paritiesQ q y n).length = n := by
  induction n generalizing y with
  | zero => rfl
  | succ n ih => simp [paritiesQ, ih]

/-- β of a concatenation: `β_{u v} = 3^{k_v} β_u + 2^{|u|} β_v`. -/
lemma beta_append (u v : List Bool) : beta (u ++ v) = 3 ^ ones v * beta u + 2 ^ u.length * beta v := by
  induction u with
  | nil => simp [beta]
  | cons c u ih =>
    simp only [List.cons_append, beta, ih, List.length_cons]
    have : ones (u ++ v) = ones u + ones v := by simp [ones, List.count_append]
    rw [this, pow_add, pow_succ]; ring

lemma ones_flatten_replicate (m : ℕ) (u : List Bool) :
    ones (List.replicate m u).flatten = m * ones u := by
  induction m with
  | zero => simp [ones]
  | succ m ih => simp [ones, List.replicate_succ, List.flatten_cons, List.count_append] at ih ⊢; rw [ih]; ring

lemma length_flatten_replicate (m : ℕ) (u : List Bool) :
    ((List.replicate m u).flatten).length = m * u.length := by
  induction m with
  | zero => simp
  | succ m ih => simp [List.replicate_succ, List.flatten_cons, ih]; ring

/-- **Lemma 2.6 (core identity).** For `ω = u^m`: `β_ω Δ_u = β_u Δ_ω`. -/
lemma beta_mul_Delta_power (u : List Bool) : ∀ m : ℕ,
    beta (List.replicate m u).flatten * Delta u = beta u * Delta (List.replicate m u).flatten := by
  intro m
  induction m with
  | zero => simp [beta, Delta, ones]
  | succ m ih =>
    have ho : ones (List.replicate m u).flatten = m * ones u := ones_flatten_replicate m u
    have hl : ((List.replicate m u).flatten).length = m * u.length := length_flatten_replicate m u
    have ho' : ones (List.replicate (m + 1) u).flatten = (m + 1) * ones u := ones_flatten_replicate _ u
    have hl' : ((List.replicate (m + 1) u).flatten).length = (m + 1) * u.length :=
      length_flatten_replicate _ u
    have hsplit : (List.replicate (m + 1) u).flatten = u ++ (List.replicate m u).flatten := by
      simp [List.replicate_succ, List.flatten_cons]
    have hb : beta (List.replicate (m + 1) u).flatten
        = 3 ^ (m * ones u) * beta u + 2 ^ u.length * beta (List.replicate m u).flatten := by
      rw [hsplit, beta_append, ho]
    unfold Delta at ih ⊢
    rw [hl, ho] at ih
    rw [hl', ho', hb]
    have e1 : (2:ℤ) ^ ((m + 1) * u.length) = 2 ^ u.length * 2 ^ (m * u.length) := by
      rw [add_mul, one_mul, pow_add]; ring
    have e2 : (3:ℤ) ^ ((m + 1) * ones u) = 3 ^ ones u * 3 ^ (m * ones u) := by
      rw [add_mul, one_mul, pow_add]; ring
    rw [e1, e2]
    linear_combination (2 ^ u.length) * ih

/-- **Minimal period = length ⟺ primitive.** For `q` odd and a nonempty word `ω`, if `y` is a
  `T_q`-periodic point with `T_q^L y = y` and parity word `ω`, then the minimal period of `y` is `L`
  iff `ω` is primitive. -/
theorem minimalPeriod_eq_iff_primitive (q : ℤ) (hq : q % 2 = 1) (ω : List Bool) (hω : ω ≠ [])
    (y : ℤ) (hc : (Tq q)^[ω.length] y = y) (hp : paritiesQ q y ω.length = ω) :
    Function.minimalPeriod (Tq q) y = ω.length ↔ Primitive ω := by
  have hL : 0 < ω.length := List.length_pos_of_ne_nil hω
  have hper : Function.IsPeriodicPt (Tq q) ω.length y := hc
  constructor
  · intro hmin ⟨u, m, hm, hu⟩
    -- y is fixed by T_q^{|u|}
    have hu0 : u ≠ [] := by rintro rfl; simp at hu; exact hω hu
    have heq : Delta ω * y = q * beta ω := (cycle_equation_q q hq ω hω y).1 ⟨hc, hp⟩
    have hDu := Delta_ne_zero u hu0
    have hDw := Delta_ne_zero ω hω
    have key := beta_mul_Delta_power u m
    rw [← hu] at key
    have : Delta u * y = q * beta u := by
      apply mul_left_cancel₀ hDw
      calc Delta ω * (Delta u * y) = Delta u * (Delta ω * y) := by ring
        _ = Delta u * (q * beta ω) := by rw [heq]
        _ = q * (beta ω * Delta u) := by ring
        _ = q * (beta u * Delta ω) := by rw [key]
        _ = Delta ω * (q * beta u) := by ring
    have hcu := ((cycle_equation_q q hq u hu0 y).2 this).1
    have hpu : Function.IsPeriodicPt (Tq q) u.length y := hcu
    have hle := hpu.minimalPeriod_le (List.length_pos_of_ne_nil hu0)
    have hlen : ω.length = m * u.length := by rw [hu, length_flatten_replicate]
    have : u.length < ω.length := by
      rw [hlen]; have := List.length_pos_of_ne_nil hu0
      nlinarith
    omega
  · intro hprim
    by_contra hne
    set p := Function.minimalPeriod (Tq q) y
    have hdvd : p ∣ ω.length := hper.minimalPeriod_dvd
    have hp0 : 0 < p := hper.minimalPeriod_pos hL
    obtain ⟨m, hm⟩ := hdvd
    have hpp : (Tq q)^[p] y = y := Function.iterate_minimalPeriod
    apply hprim
    refine ⟨paritiesQ q y p, m, ?_, ?_⟩
    · rcases Nat.lt_or_ge 1 m with h | h
      · exact h
      · interval_cases m <;> simp_all
    · rw [← hp, hm, mul_comm, paritiesQ_periodic q y p hpp m]

/-! ### Proposition 5.1 (Lagarias) -/

/-- **Proposition 5.1, forward direction.** Let `ω` be primitive and nonempty, with `k ≥ 1` and
  `Δ > 0`; let `g = gcd(β_ω, Δ)`, `q = Δ/g`, `y₀ = β_ω/g`. Then `q` is prime to 6, `gcd(y₀, q) = 1`,
  `y₀ > 0`, and `y₀` is a periodic point of `T_q` of minimal period `L` with parity word `ω`;
  moreover every point of its orbit is prime to `q` and positive. -/
theorem rational_forward (ω : List Bool) (hω : ω ≠ []) (hprim : Primitive ω) (hk : 1 ≤ ones ω)
    (hD : 0 < Delta ω) :
    let g : ℤ := Int.gcd (beta ω) (Delta ω)
    let q := Delta ω / g
    let y₀ := beta ω / g
    q % 2 = 1 ∧ ¬ (3 : ℤ) ∣ q ∧ 0 < q ∧ Int.gcd y₀ q = 1 ∧ 0 < y₀ ∧
    (Tq q)^[ω.length] y₀ = y₀ ∧ paritiesQ q y₀ ω.length = ω ∧
    Function.minimalPeriod (Tq q) y₀ = ω.length ∧
    ∀ j, 0 < (Tq q)^[j] y₀ ∧ Int.gcd ((Tq q)^[j] y₀) q = 1 := by
  intro g q y₀
  have hβ : 0 < beta ω := beta_pos ω hk
  have hg0 : 0 < g := by
    have h := Int.gcd_pos_of_ne_zero_left (Delta ω) hβ.ne'
    show (0:ℤ) < ((Int.gcd (beta ω) (Delta ω) : ℕ) : ℤ)
    exact_mod_cast h
  have hgD : g ∣ Delta ω := Int.gcd_dvd_right _ _
  have hgβ : g ∣ beta ω := Int.gcd_dvd_left _ _
  have hqg : q * g = Delta ω := Int.ediv_mul_cancel hgD
  have hyg : y₀ * g = beta ω := Int.ediv_mul_cancel hgβ
  have hDodd := Delta_odd ω hω
  -- q odd
  have hq2 : q % 2 = 1 := by
    rcases Int.emod_two_eq_zero_or_one q with h | h
    · exfalso
      have : (2:ℤ) ∣ Delta ω := by rw [← hqg]; exact Dvd.dvd.mul_right (Int.dvd_of_emod_eq_zero h) _
      omega
    · exact h
  -- 3 ∤ q
  have hq3 : ¬ (3 : ℤ) ∣ q := by
    intro h3
    have : (3:ℤ) ∣ Delta ω := by rw [← hqg]; exact Dvd.dvd.mul_right h3 _
    unfold Delta at this
    have h3k : (3:ℤ) ∣ 3 ^ ones ω := dvd_pow_self 3 (by omega)
    have : (3:ℤ) ∣ 2 ^ ω.length := by have h := dvd_add this h3k; rwa [sub_add_cancel] at h
    have := Int.Prime.dvd_pow' Nat.prime_three this
    norm_num at this
  have hq0 : 0 < q := by
    by_contra hneg; replace hneg := not_lt.mp hneg
    have : q * g ≤ 0 := mul_nonpos_of_nonpos_of_nonneg hneg hg0.le
    linarith
  have hy0 : 0 < y₀ := by
    by_contra hneg; replace hneg := not_lt.mp hneg
    have : y₀ * g ≤ 0 := mul_nonpos_of_nonpos_of_nonneg hneg hg0.le
    linarith
  have hcop : Int.gcd y₀ q = 1 := by
    exact Int.gcd_ediv_gcd_ediv_gcd_of_ne_zero_left hβ.ne'
  have heq : Delta ω * y₀ = q * beta ω := by
    calc Delta ω * y₀ = q * g * y₀ := by rw [hqg]
      _ = q * (y₀ * g) := by ring
      _ = q * beta ω := by rw [hyg]
  obtain ⟨hc, hp⟩ := (cycle_equation_q q hq2 ω hω y₀).2 heq
  have hmin := (minimalPeriod_eq_iff_primitive q hq2 ω hω y₀ hc hp).2 hprim
  refine ⟨hq2, hq3, hq0, hcop, hy0, hc, hp, hmin, ?_⟩
  -- all orbit points: positive and prime to q
  have key : ∀ (z : ℤ), 0 < z → Int.gcd z q = 1 → 0 < Tq q z ∧ Int.gcd (Tq q z) q = 1 := by
    intro z hz hzq
    have h2 := two_mul_Tq q hq2 z
    constructor
    · cases hb : odd? z <;> simp [hb, bit] at h2 <;> linarith
    · -- a common divisor of T_q z and q divides 2 T_q z = 3^b z + b q, hence 3^b z, hence z
      by_contra hne
      obtain ⟨p, hpp, hpd⟩ := Nat.exists_prime_and_dvd hne
      have hp1 : (p:ℤ) ∣ Tq q z := (Int.natCast_dvd_natCast.mpr hpd).trans (Int.gcd_dvd_left _ _)
      have hp2 : (p:ℤ) ∣ q := (Int.natCast_dvd_natCast.mpr hpd).trans (Int.gcd_dvd_right _ _)
      have hp3 : (p:ℤ) ∣ 3 ^ (if odd? z then 1 else 0) * z := by
        have : (p:ℤ) ∣ 2 * Tq q z := Dvd.dvd.mul_left hp1 2
        rw [h2] at this
        have := dvd_sub this (Dvd.dvd.mul_left hp2 (bit (odd? z)))
        simpa using this
      have hp3' : (p:ℤ) ∣ z := by
        rcases (Int.Prime.dvd_mul' hpp hp3) with h | h
        · exfalso
          have hp1' : ¬ (p:ℤ) ∣ 1 := by
            intro h1
            have := Int.natCast_dvd_natCast.mp (by simpa using h1 : (p:ℤ) ∣ ((1:ℕ):ℤ))
            exact hpp.one_lt.ne' (Nat.dvd_one.mp this)
          have h3 : (p:ℤ) ∣ 3 := by
            cases hb : odd? z <;> simp [hb] at h
            · exact absurd h hp1'
            · exact h
          have : (p:ℤ) = 3 := by
            have := Int.natCast_dvd_natCast.mp h3
            exact_mod_cast (Nat.prime_dvd_prime_iff_eq hpp Nat.prime_three).mp this
          exact hq3 (this ▸ hp2)
        · exact h
      have : p ∣ Int.gcd z q := Int.dvd_gcd hp3' hp2
      rw [hzq] at this
      exact hpp.one_lt.ne' (Nat.dvd_one.mp this)
  intro j
  induction j with
  | zero => exact ⟨hy0, hcop⟩
  | succ j ih =>
    rw [Function.iterate_succ_apply']
    exact key _ ih.1 ih.2

/-- **Proposition 5.1, converse.** Let `q` be odd and positive, `y₀ > 0` with `gcd(y₀, q) = 1`, and
  suppose `y₀` is a `T_q`-periodic point of minimal period `L ≥ 1` with parity word `ω`
  (with `k` ones). Then `ω` is primitive, `Δ_ω > 0`, `q ∣ Δ_ω` and `gcd(β_ω, Δ_ω) = Δ_ω / q`. -/
theorem rational_converse (q : ℤ) (hq : q % 2 = 1) (hq0 : 0 < q) (y₀ : ℤ) (hy : 0 < y₀)
    (hcop : Int.gcd y₀ q = 1) (L : ℕ) (hL : 0 < L) (hmin : Function.minimalPeriod (Tq q) y₀ = L) :
    let ω := paritiesQ q y₀ L
    Primitive ω ∧ 0 < Delta ω ∧ q ∣ Delta ω ∧ (Int.gcd (beta ω) (Delta ω) : ℤ) = Delta ω / q := by
  intro ω
  have hlen : ω.length = L := length_paritiesQ q y₀ L
  have hω : ω ≠ [] := by intro h; rw [h] at hlen; simp at hlen; omega
  have hc : (Tq q)^[L] y₀ = y₀ := by rw [← hmin]; exact Function.iterate_minimalPeriod
  have heq : Delta ω * y₀ = q * beta ω :=
    (cycle_equation_q q hq ω hω y₀).1 ⟨by rw [hlen]; exact hc, by rw [hlen]⟩
  have hprim : Primitive ω :=
    (minimalPeriod_eq_iff_primitive q hq ω hω y₀ (by rw [hlen]; exact hc) (by rw [hlen])).1 (by rw [hlen, hmin])
  have hβ : 0 ≤ beta ω := beta_nonneg ω
  have hβpos : 0 < beta ω := by
    rcases hβ.lt_or_eq with h | h
    · exact h
    · exfalso
      rw [← h, mul_zero] at heq
      rcases mul_eq_zero.mp heq with h1 | h1
      · exact Delta_ne_zero ω hω h1
      · omega
  have hDpos : 0 < Delta ω := by
    by_contra hneg; replace hneg := not_lt.mp hneg
    have : Delta ω * y₀ ≤ 0 := mul_nonpos_of_nonpos_of_nonneg hneg hy.le
    have : 0 < q * beta ω := mul_pos hq0 hβpos
    linarith
  have hqD : q ∣ Delta ω := by
    have h1 : q ∣ Delta ω * y₀ := ⟨beta ω, heq⟩
    have hc' : IsCoprime q y₀ := by
      rw [Int.isCoprime_iff_gcd_eq_one, Int.gcd_comm]; exact hcop
    exact hc'.dvd_of_dvd_mul_right h1
  refine ⟨hprim, hDpos, hqD, ?_⟩
  obtain ⟨r, hr⟩ := hqD
  have hr0 : 0 < r := by
    by_contra hneg; replace hneg := not_lt.mp hneg
    have : q * r ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hq0.le hneg
    linarith
  have hβr : beta ω = y₀ * r := by
    apply mul_left_cancel₀ hq0.ne'
    calc q * beta ω = Delta ω * y₀ := heq.symm
      _ = q * (y₀ * r) := by rw [hr]; ring
  rw [hr, Int.mul_ediv_cancel_left _ hq0.ne', hβr]
  rw [show q * r = r * q by ring, show y₀ * r = r * y₀ by ring, Int.gcd_mul_left, hcop, mul_one]
  simp [abs_of_pos hr0]

/-- **Corollary 2.7 (with minimality).** Let `ω` be nonempty with `k ≥ 1` ones and `Δ_ω > 0`.
  There is a positive integer `n` whose `T`-orbit is a cycle of minimal period `L = |ω|` with parity
  word `ω` iff `ω` is primitive and `Δ_ω ∣ β_ω`. -/
theorem corollary_2_7 (ω : List Bool) (hω : ω ≠ []) (hk : 1 ≤ ones ω) (hD : 0 < Delta ω) :
    (∃ n : ℤ, 0 < n ∧ T^[ω.length] n = n ∧ parities n ω.length = ω ∧
        Function.minimalPeriod T n = ω.length) ↔ (Primitive ω ∧ Delta ω ∣ beta ω) := by
  have hq : (1:ℤ) % 2 = 1 := by norm_num
  constructor
  · rintro ⟨n, hn, hc, hp, hmin⟩
    refine ⟨?_, (positive_cycle_iff ω hω hk hD).1 ⟨n, hn, hc, hp⟩⟩
    rw [← Tq_one] at hc hmin; rw [← paritiesQ_one] at hp
    exact (minimalPeriod_eq_iff_primitive 1 hq ω hω n hc hp).1 hmin
  · rintro ⟨hprim, hdvd⟩
    obtain ⟨n, hn, hc, hp⟩ := (positive_cycle_iff ω hω hk hD).2 hdvd
    refine ⟨n, hn, hc, hp, ?_⟩
    rw [← Tq_one] at hc ⊢; rw [← paritiesQ_one] at hp
    exact (minimalPeriod_eq_iff_primitive 1 hq ω hω n hc hp).2 hprim

end Collatz
