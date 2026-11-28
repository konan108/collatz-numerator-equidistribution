module

/-
  Collatz v19.5 -- Lean formalisation, stage 1.
  Paper: Definition 2.1, Lemma 2.2 (affine iterate), Lemma 2.4 (rotation),
  Theorem 2.3 (cycle equation, integer form), positive form of Corollary 2.7 (without minimality).
-/
public import Mathlib.Algebra.BigOperators.Ring.Finset
public import Mathlib.Algebra.Ring.Parity
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Positivity
public import Mathlib.Data.ZMod.Basic
public import Mathlib.Tactic.LinearCombination

@[expose] public section

namespace Collatz

/-- The map `T(x) = x/2` (x even), `(3x+1)/2` (x odd), on the integers. -/
def T (x : ℤ) : ℤ := if x % 2 = 0 then x / 2 else (3 * x + 1) / 2

/-- Parity bit of an integer (`true` = odd). -/
def odd? (x : ℤ) : Bool := decide (x % 2 = 1)

/-- The first `L` parities of the orbit of `x`: `(x mod 2, T x mod 2, ...)`. -/
def parities : ℤ → ℕ → List Bool
  | _, 0 => []
  | x, n + 1 => odd? x :: parities (T x) n

/-- Number of ones (odd steps) of a parity word. -/
def ones (ω : List Bool) : ℕ := ω.count true

/-- Bit value of a Boolean. -/
def bit (b : Bool) : ℤ := if b then 1 else 0

/-- The numerator `β_ω`, defined by the recursion used in the proof of Lemma 2.2:
  `β(b :: ω') = b · 3^{ones ω'} + 2 β(ω')`, `β([]) = 0`. -/
def beta : List Bool → ℤ
  | [] => 0
  | b :: ω => bit b * 3 ^ ones ω + 2 * beta ω

/-- `Δ_{L,k} = 2^L − 3^k` for a word of length `L` with `k` ones. -/
def Delta (ω : List Bool) : ℤ := 2 ^ ω.length - 3 ^ ones ω

/-! ### Basic facts -/

lemma ones_cons (b : Bool) (ω : List Bool) : ones (b :: ω) = (if b then 1 else 0) + ones ω := by
  cases b <;> simp [ones, List.count_cons] <;> omega

lemma two_mul_T (x : ℤ) : 2 * T x = 3 ^ (if odd? x then 1 else 0) * x + bit (odd? x) := by
  unfold T odd? bit
  rcases Int.emod_two_eq_zero_or_one x with h | h
  · simp [h]; omega
  · simp [h]; omega

/-! ### Lemma 2.2 (affine iterate) -/

/-- **Lemma 2.2.** `2^L T^L(x) = 3^k x + β_ω`, where `ω` is the word of the first `L` parities of `x`. -/
theorem affine_iterate (L : ℕ) (x : ℤ) :
    2 ^ L * (T^[L] x) = 3 ^ ones (parities x L) * x + beta (parities x L) := by
  induction L generalizing x with
  | zero => simp [parities, ones, beta]
  | succ n ih =>
    have h1 := ih (T x)
    have h2 := two_mul_T x
    simp only [Function.iterate_succ_apply, parities, beta, ones_cons]
    cases hb : odd? x <;> simp [hb, bit] at h2 ⊢ <;> [skip; skip]
    · -- even step
      rw [pow_succ]
      calc 2 ^ n * 2 * T^[n] (T x) = 2 * (2 ^ n * T^[n] (T x)) := by ring
        _ = 2 * (3 ^ ones (parities (T x) n) * T x + beta (parities (T x) n)) := by rw [h1]
        _ = 3 ^ ones (parities (T x) n) * (2 * T x) + 2 * beta (parities (T x) n) := by ring
        _ = _ := by rw [h2]
    · -- odd step
      rw [pow_succ]
      calc 2 ^ n * 2 * T^[n] (T x) = 2 * (2 ^ n * T^[n] (T x)) := by ring
        _ = 2 * (3 ^ ones (parities (T x) n) * T x + beta (parities (T x) n)) := by rw [h1]
        _ = 3 ^ ones (parities (T x) n) * (2 * T x) + 2 * beta (parities (T x) n) := by ring
        _ = _ := by rw [h2]; ring

/-! ### The sum formula of Definition 2.1 -/

/-- **Definition 2.1** in the form of the paper: `β_ω = Σ_j ω_j · 3^{(number of ones after j)} · 2^j`,
  i.e. `Σ_i 3^{k-1-i} 2^{σ_i}` over the positions `σ_0 < … < σ_{k-1}` of the ones. -/
theorem beta_eq_sum (ω : List Bool) :
    beta ω = ∑ j ∈ Finset.range ω.length,
      bit (ω.getD j false) * 3 ^ ones (ω.drop (j + 1)) * 2 ^ j := by
  induction ω with
  | nil => simp [beta]
  | cons b ω ih =>
    rw [List.length_cons, Finset.sum_range_succ']
    simp only [beta, ih, List.getD_cons_succ, List.drop_succ_cons, List.getD_cons_zero,
      List.drop_zero, pow_zero, mul_one, pow_succ]
    rw [Finset.mul_sum]
    ring_nf

/-! ### Lemma 2.4 (rotation) -/

lemma beta_append_single (u : List Bool) (b : Bool) :
    beta (u ++ [b]) = 3 ^ (if b then 1 else 0) * beta u + bit b * 2 ^ u.length := by
  induction u with
  | nil => cases b <;> simp [beta, ones, bit]
  | cons c u ih =>
    simp only [List.cons_append, beta, ih, List.length_cons]
    have : ones (u ++ [b]) = ones u + (if b then 1 else 0) := by
      cases b <;> simp [ones, List.count_append]
    rw [this, pow_add, pow_succ]; ring

/-- **Lemma 2.4.** `2 β_{ρ(ω)} = 3^{ω_0} β_ω + ω_0 Δ`, with `ρ(ω)` the cyclic shift. -/
theorem rotation (b : Bool) (ω : List Bool) :
    2 * beta (ω ++ [b]) = 3 ^ (if b then 1 else 0) * beta (b :: ω) + bit b * Delta (b :: ω) := by
  rw [beta_append_single]
  simp only [beta, Delta, List.length_cons, ones_cons]
  cases b <;> simp [bit, pow_succ, pow_add] <;> ring

/-! ### Theorem 2.3 (cycle equation, integer form) -/

lemma Delta_rotate (b : Bool) (ω : List Bool) : Delta (ω ++ [b]) = Delta (b :: ω) := by
  simp [Delta, ones, List.count_append, List.count_cons, add_comm]

lemma Delta_odd (ω : List Bool) (h : ω ≠ []) : Delta ω % 2 = 1 := by
  unfold Delta
  have hL : 0 < ω.length := List.length_pos_of_ne_nil h
  have h2 : (2 : ℤ) ^ ω.length % 2 = 0 := by
    obtain ⟨m, hm⟩ : ∃ m, ω.length = m + 1 := ⟨ω.length - 1, by omega⟩
    rw [hm, pow_succ]; simp
  have h3 : (3 : ℤ) ^ ones ω % 2 = 1 := by
    exact Int.odd_iff.mp (Odd.pow (by decide))
  omega

lemma Delta_ne_zero (ω : List Bool) (h : ω ≠ []) : Delta ω ≠ 0 := by
  intro h0; have := Delta_odd ω h; rw [h0] at this; simp at this

lemma beta_nonneg : ∀ ω : List Bool, 0 ≤ beta ω
  | [] => le_refl _
  | b :: ω => by
    have := beta_nonneg ω
    have : (0:ℤ) ≤ bit b * 3 ^ ones ω := mul_nonneg (by cases b <;> simp [bit]) (by positivity)
    simp only [beta]; linarith

lemma beta_pos : ∀ ω : List Bool, 1 ≤ ones ω → 0 < beta ω
  | [] => by simp [ones]
  | b :: ω => by
    intro hk
    simp only [beta]
    cases b
    · have : 1 ≤ ones ω := by simpa [ones_cons] using hk
      have := beta_pos ω this; simp [bit]; linarith
    · have := beta_nonneg ω
      have : (0:ℤ) < 3 ^ ones ω := by positivity
      simp [bit]; linarith

/-- One step of the converse: if `Δ n = β_{b::ω}` then `n` has parity `b` and `Δ T(n) = β_{ω ++ [b]}`. -/
lemma step_of_eq (b : Bool) (ω : List Bool) (n : ℤ) (h : Delta (b :: ω) * n = beta (b :: ω)) :
    odd? n = b ∧ Delta (ω ++ [b]) * T n = beta (ω ++ [b]) := by
  have hD : Delta (b :: ω) % 2 = 1 := Delta_odd _ (by simp)
  have hpar : odd? n = b := by
    have hb : beta (b :: ω) % 2 = bit b % 2 := by
      simp only [beta]
      have : (3 : ℤ) ^ ones ω % 2 = 1 := Int.odd_iff.mp (Odd.pow (by decide))
      rw [Int.add_mul_emod_self_left, Int.mul_emod, this, mul_one, Int.emod_emod_of_dvd _ (dvd_refl _)]
    have hn : n % 2 = bit b % 2 := by
      rw [← hb, ← h, Int.mul_emod, hD, one_mul, Int.emod_emod_of_dvd _ (dvd_refl _)]
    unfold odd?; cases b <;> simp [bit] at hn ⊢ <;> omega
  refine ⟨hpar, ?_⟩
  have hT := two_mul_T n
  rw [hpar] at hT
  have hrot := rotation b ω
  rw [Delta_rotate]
  have : 2 * (Delta (b :: ω) * T n) = 2 * beta (ω ++ [b]) := by
    rw [hrot, ← h]
    calc 2 * (Delta (b :: ω) * T n) = Delta (b :: ω) * (2 * T n) := by ring
      _ = _ := by rw [hT]; ring
  linarith

/-- General form: from `Δ_{u++v} n = β_{u++v}` (rotated word) we can walk along `u`. -/
lemma walk (u : List Bool) : ∀ (v : List Bool) (n : ℤ), (u ++ v) ≠ [] →
    Delta (u ++ v) * n = beta (u ++ v) →
    parities n u.length = u ∧ Delta (v ++ u) * T^[u.length] n = beta (v ++ u) := by
  induction u with
  | nil => intro v n _ h; simp_all [parities]
  | cons b u ih =>
    intro v n _ h
    have h1 := step_of_eq b (u ++ v) n (by simpa using h)
    have h2 := ih (v ++ [b]) (T n) (by simp) (by simpa [List.append_assoc] using h1.2)
    refine ⟨?_, ?_⟩
    · simp [parities, h1.1, h2.1]
    · simpa [Function.iterate_succ_apply, List.append_assoc] using h2.2

/-- **Theorem 2.3 (integer form).** For a nonempty word `ω` of length `L` and an integer `n`:
  `T^L(n) = n` and the first `L` parities of `n` are `ω`  ⟺  `Δ_ω · n = β_ω`. -/
theorem cycle_equation (ω : List Bool) (hω : ω ≠ []) (n : ℤ) :
    (T^[ω.length] n = n ∧ parities n ω.length = ω) ↔ Delta ω * n = beta ω := by
  constructor
  · rintro ⟨hc, hp⟩
    have h := affine_iterate ω.length n
    rw [hp, hc] at h
    unfold Delta; linarith
  · intro h
    have hw := walk ω [] n (by simpa using hω) (by simpa using h)
    simp only [List.append_nil, List.nil_append] at hw
    refine ⟨?_, hw.1⟩
    have hD := Delta_ne_zero ω hω
    have : Delta ω * T^[ω.length] n = Delta ω * n := by rw [hw.2, h]
    exact mul_left_cancel₀ hD this

/-- **Corollary 2.7, positive form (without the minimality of the period).**
  For a nonempty word `ω` with `k ≥ 1` ones and `Δ_ω > 0`: there is a positive integer `n` with
  `T^L(n) = n` and parity word `ω` iff `Δ_ω` divides `β_ω`. -/
theorem positive_cycle_iff (ω : List Bool) (hω : ω ≠ []) (hk : 1 ≤ ones ω) (hD : 0 < Delta ω) :
    (∃ n : ℤ, 0 < n ∧ T^[ω.length] n = n ∧ parities n ω.length = ω) ↔ Delta ω ∣ beta ω := by
  constructor
  · rintro ⟨n, -, hc⟩
    exact ⟨n, ((cycle_equation ω hω n).1 hc).symm⟩
  · rintro ⟨n, hn⟩
    refine ⟨n, ?_, (cycle_equation ω hω n).2 hn.symm⟩
    -- β_ω > 0 when ω has a one
    have hβ : 0 < beta ω := beta_pos ω hk
    by_contra hneg
    have hneg' : n ≤ 0 := not_lt.mp hneg
    have : Delta ω * n ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hD.le hneg'
    linarith

end Collatz
