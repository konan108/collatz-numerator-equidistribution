module

/-
  Collatz v20 -- Lean formalisation, stage 5a and 5c.
  5a: Lemma 3.3 (trace on the relation lattice) in counting form, for prime moduli:
      Σ_{ω ∈ Ω_{L,k}} #Fix(F_ω) = C(L,k) if p ∤ 2^L − 3^k, and = p · A_p(L,k) if p ∣ 2^L − 3^k.
      (As for Proposition 3.1, the identification with the coefficient of z^k in Tr(P₀ + zP₁)^L --
      the trace of a product of permutation matrices counts fixed points -- is standard and not formalised.)
  5c: the consequence of Lemma 2.4 (d ∣ β_ω ⟺ d ∣ β_{ρ(ω)} for every d ∣ Δ), the invariance of g under rotation, and the gcd formula
      of Lemma 2.6 (g(u^m) = |Δ_{u^m}/Δ_u| · g(u)).
-/
public import CollatzLean.Binomial
public import CollatzLean.RationalCycles
public import Mathlib.Algebra.Field.ZMod

@[expose] public section

namespace Collatz

open Finset

section Prime

variable {p : ℕ} [Fact p.Prime] [NeZero p]

/-- Off the relation lattice, every word map is affine with multiplier `≠ 1` and has exactly one fixed point. -/
lemma card_fixed_of_not_dvd (h2 : Nat.Coprime 2 p) (ω : List Bool) (h : ¬ (p : ℤ) ∣ Delta ω) :
    (univ.filter (fun x : ZMod p => F h2 ω x = x)).card = 1 := by
  set D : ZMod p := (2 : ZMod p) ^ ω.length - 3 ^ ones ω with hDdef
  have hD : D ≠ 0 := by
    intro h0
    apply h
    rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
    unfold Delta
    push_cast
    rw [← h0]
  have hunit : IsUnit ((2 : ZMod p) ^ ω.length) := by
    have : IsUnit (2 : ZMod p) := by
      have := (ZMod.unitOfCoprime 2 h2).isUnit; simpa [ZMod.unitOfCoprime] using this
    exact this.pow _
  have hDu : IsUnit D := Ne.isUnit hD
  have key : ∀ x : ZMod p, F h2 ω x = x ↔ D * x = (beta ω : ZMod p) := by
    intro x
    have hA := affine_F h2 ω x
    constructor
    · intro hx
      rw [hx] at hA
      rw [hDdef]; linear_combination hA
    · intro hDx
      apply hunit.mul_left_cancel
      rw [hA, ← hDx, hDdef]; ring
  set y : ZMod p := ((hDu.unit⁻¹ : (ZMod p)ˣ) : ZMod p) * (beta ω : ZMod p) with hy
  have hyD : D * y = (beta ω : ZMod p) := by
    rw [hy, ← mul_assoc]
    have : D * ((hDu.unit⁻¹ : (ZMod p)ˣ) : ZMod p) = 1 := by
      have := hDu.unit.mul_inv; simpa using this
    rw [this, one_mul]
  rw [Finset.card_eq_one]
  refine ⟨y, ?_⟩
  ext x
  simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton, key]
  constructor
  · intro hx; exact hDu.mul_left_cancel (hx.trans hyD.symm)
  · rintro rfl; exact hyD

/-- **Lemma 3.3 (counting form).** For a prime `p ≥ 5` (`p` coprime to 2 suffices for the statement)
  and all `L, k`:
  `Σ_{ω ∈ Ω_{L,k}} #Fix(F_ω) = p · A_p(L,k)` if `p ∣ 2^L − 3^k`, and `= C(L,k)` otherwise. -/
theorem trace_lattice_count (h2 : Nat.Coprime 2 p) (L k : ℕ) :
    ∑ ω ∈ words L k, (univ.filter (fun x : ZMod p => F h2 ω x = x)).card
      = if (p : ℤ) ∣ 2 ^ L - 3 ^ k then p * ((words L k).filter (fun ω => (p : ℤ) ∣ beta ω)).card
        else Nat.choose L k := by
  split_ifs with hdvd
  · exact return_formula_words h2 L k hdvd
  · have : ∀ ω ∈ words L k, (univ.filter (fun x : ZMod p => F h2 ω x = x)).card = 1 := by
      intro ω hω
      obtain ⟨hL, hk⟩ := mem_words.1 hω
      apply card_fixed_of_not_dvd h2 ω
      simpa [Delta, hL, hk] using hdvd
    rw [Finset.sum_congr rfl this, Finset.sum_const, smul_eq_mul, mul_one, card_words]

end Prime

/-! ### Stage 5c: the remaining statements of Section 2 -/

lemma Delta_coprime_two (b : Bool) (ω : List Bool) : IsCoprime (Delta (b :: ω)) 2 := by
  have h32 : IsCoprime (3 : ℤ) 2 := by
    rw [Int.isCoprime_iff_gcd_eq_one]; rfl
  have h : IsCoprime (-(3 : ℤ) ^ ones (b :: ω)) 2 := (h32.pow_left).neg_left
  have := h.add_mul_left_left (2 ^ ω.length)
  have heq : Delta (b :: ω) = -(3 : ℤ) ^ ones (b :: ω) + 2 * 2 ^ ω.length := by
    unfold Delta; rw [List.length_cons, pow_succ]; ring
  rw [heq]; exact this

lemma Delta_coprime_three (ω : List Bool) (h : 0 < ones ω) : IsCoprime (Delta ω) 3 := by
  have h23 : IsCoprime (2 : ℤ) 3 := by
    rw [Int.isCoprime_iff_gcd_eq_one]; rfl
  have := (h23.pow_left (m := ω.length)).add_mul_left_left (-(3 : ℤ) ^ (ones ω - 1))
  have heq : Delta ω = 2 ^ ω.length + 3 * (-(3 : ℤ) ^ (ones ω - 1)) := by
    unfold Delta
    obtain ⟨m, hm⟩ : ∃ m, ones ω = m + 1 := ⟨ones ω - 1, by omega⟩
    rw [hm, Nat.add_sub_cancel, pow_succ]; ring
  rw [heq]; exact this

/-- **Lemma 2.4, consequence.** For every `d ∣ Δ_ω` (no coprimality assumption, as in the text):
  `d ∣ β_ω ⟺ d ∣ β_{ρ(ω)}`, where `ρ(b :: ω) = ω ++ [b]` is the cyclic shift. -/
theorem rotation_dvd_iff (d : ℤ) (b : Bool) (ω : List Bool)
    (hdΔ : d ∣ Delta (b :: ω)) : d ∣ beta (b :: ω) ↔ d ∣ beta (ω ++ [b]) := by
  have h2 : IsCoprime d 2 := (Delta_coprime_two b ω).of_isCoprime_of_dvd_left hdΔ
  have hrot := rotation b ω
  constructor
  · intro hβ
    have : d ∣ 2 * beta (ω ++ [b]) := by
      rw [hrot]; exact dvd_add (dvd_mul_of_dvd_right hβ _) (dvd_mul_of_dvd_right hdΔ _)
    exact h2.dvd_of_dvd_mul_left this
  · intro hβ'
    have h1 : d ∣ 3 ^ (if b then 1 else 0) * beta (b :: ω) := by
      have : d ∣ 2 * beta (ω ++ [b]) := dvd_mul_of_dvd_right hβ' _
      rw [hrot] at this
      exact (dvd_add_left (dvd_mul_of_dvd_right hdΔ _)).mp this
    cases b with
    | false => simpa using h1
    | true =>
      have hpos : 0 < ones (true :: ω) := by rw [ones_cons]; simp
      have h3 : IsCoprime d 3 := (Delta_coprime_three _ hpos).of_isCoprime_of_dvd_left hdΔ
      exact (h3.pow_right).dvd_of_dvd_mul_left h1

/-- **Lemma 2.4, last part.** `g(ω) = gcd(β_ω, Δ_ω)` is invariant under the cyclic shift, hence constant on
  rotation classes. -/
theorem gcd_rotation (b : Bool) (ω : List Bool) :
    Int.gcd (beta (ω ++ [b])) (Delta (ω ++ [b])) = Int.gcd (beta (b :: ω)) (Delta (b :: ω)) := by
  rw [Delta_rotate]
  apply Nat.dvd_antisymm
  · have hΔ : (Int.gcd (beta (ω ++ [b])) (Delta (b :: ω)) : ℤ) ∣ Delta (b :: ω) := Int.gcd_dvd_right _ _
    have hβ : (Int.gcd (beta (ω ++ [b])) (Delta (b :: ω)) : ℤ) ∣ beta (b :: ω) :=
      (rotation_dvd_iff _ b ω hΔ).2 (Int.gcd_dvd_left _ _)
    exact Int.natCast_dvd_natCast.mp (Int.dvd_coe_gcd hβ hΔ)
  · have hΔ : (Int.gcd (beta (b :: ω)) (Delta (b :: ω)) : ℤ) ∣ Delta (b :: ω) := Int.gcd_dvd_right _ _
    have hβ : (Int.gcd (beta (b :: ω)) (Delta (b :: ω)) : ℤ) ∣ beta (ω ++ [b]) :=
      (rotation_dvd_iff _ b ω hΔ).1 (Int.gcd_dvd_left _ _)
    exact Int.natCast_dvd_natCast.mp (Int.dvd_coe_gcd hβ hΔ)

lemma sub_dvd_pow_sub_pow' (x y : ℤ) : ∀ m : ℕ, x - y ∣ x ^ m - y ^ m
  | 0 => by simp
  | m + 1 => by
    have ih := sub_dvd_pow_sub_pow' x y m
    have : x ^ (m + 1) - y ^ (m + 1) = x * (x ^ m - y ^ m) + y ^ m * (x - y) := by ring
    rw [this]; exact dvd_add (dvd_mul_of_dvd_right ih _) (dvd_mul_left _ _)

/-- **Lemma 2.6.** For a nonempty word `u` and `ω = u^m`: `Δ_u ∣ Δ_ω` and
  `gcd(β_ω, Δ_ω) = |Δ_ω / Δ_u| · gcd(β_u, Δ_u)`. -/
theorem gcd_power (u : List Bool) (hu : u ≠ []) (m : ℕ) :
    Delta u ∣ Delta (List.replicate m u).flatten ∧
    Int.gcd (beta (List.replicate m u).flatten) (Delta (List.replicate m u).flatten)
      = (Delta (List.replicate m u).flatten / Delta u).natAbs * Int.gcd (beta u) (Delta u) := by
  have hl := length_flatten_replicate m u
  have ho := ones_flatten_replicate m u
  have hdiv : Delta u ∣ Delta (List.replicate m u).flatten := by
    unfold Delta
    rw [hl, ho, show m * u.length = u.length * m by ring, show m * ones u = ones u * m by ring, pow_mul, pow_mul]
    exact sub_dvd_pow_sub_pow' _ _ m
  refine ⟨hdiv, ?_⟩
  obtain ⟨c, hc⟩ := hdiv
  have hDu := Delta_ne_zero u hu
  have key := beta_mul_Delta_power u m
  have hβ : beta (List.replicate m u).flatten = c * beta u := by
    rw [hc] at key
    apply mul_right_cancel₀ hDu
    linear_combination key
  rw [hβ, hc, Int.mul_ediv_cancel_left _ hDu, mul_comm (Delta u) c, Int.gcd_mul_left]

end Collatz
