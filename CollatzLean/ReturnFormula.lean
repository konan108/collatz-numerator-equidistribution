module

/-
  Collatz v19.5 -- Lean formalisation, stage 2.
  Paper: Proposition 3.1 (return formula), in counting form:
  for `d ∣ Δ_{L,k}` with `d` odd, `Σ_{ω ∈ Ω_{L,k}} #Fix(F_ω mod d) = d · A_d(L,k)`,
  where `F_ω` is the composition of `A(x) = x/2`, `B(x) = (3x+1)/2` on `ℤ/dℤ` along `ω`
  and `A_d(L,k) = #{ω ∈ Ω_{L,k} : d ∣ β_ω}`.
  (The identification of the left side with `[z^k] Tr (P₀ + z P₁)^L` -- the trace of a product of
  permutation matrices counts the fixed points of the composed permutation -- is standard and not formalised.)
-/
public import CollatzLean.CycleEquation

@[expose] public section

namespace Collatz

open Finset

variable {d : ℕ} [NeZero d]

/-- One step on `ℤ/dℤ`: `A(x) = x/2` (bit false) or `B(x) = (3x+1)/2` (bit true); `h2` says 2 is invertible. -/
def stepZ (h2 : Nat.Coprime 2 d) (b : Bool) (x : ZMod d) : ZMod d :=
  ((3 : ZMod d) ^ (if b then 1 else 0) * x + (bit b : ZMod d)) * ((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ)

/-- `F_ω`: apply the steps along `ω`, first letter first. -/
def F (h2 : Nat.Coprime 2 d) : List Bool → ZMod d → ZMod d
  | [], x => x
  | b :: ω, x => F h2 ω (stepZ h2 b x)

omit [NeZero d] in
lemma two_mul_stepZ (h2 : Nat.Coprime 2 d) (b : Bool) (x : ZMod d) :
    2 * stepZ h2 b x = (3 : ZMod d) ^ (if b then 1 else 0) * x + (bit b : ZMod d) := by
  unfold stepZ
  have hu : ((ZMod.unitOfCoprime 2 h2 : (ZMod d)ˣ) : ZMod d) = 2 := by simp [ZMod.unitOfCoprime]
  calc (2 : ZMod d) * ((3 ^ (if b then 1 else 0) * x + (bit b : ZMod d)) *
        (((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ) : ZMod d))
      = (3 ^ (if b then 1 else 0) * x + (bit b : ZMod d)) *
        (((ZMod.unitOfCoprime 2 h2 : (ZMod d)ˣ) : ZMod d) *
          (((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ) : ZMod d)) := by rw [hu]; ring
    _ = _ := by rw [Units.mul_inv, mul_one]

omit [NeZero d] in
/-- The affine form of `F_ω` (Lemma 2.2 modulo `d`): `2^L F_ω(x) = 3^k x + β_ω`. -/
lemma affine_F (h2 : Nat.Coprime 2 d) : ∀ (ω : List Bool) (x : ZMod d),
    (2 : ZMod d) ^ ω.length * F h2 ω x = (3 : ZMod d) ^ ones ω * x + (beta ω : ZMod d)
  | [], x => by simp [F, ones, beta]
  | b :: ω, x => by
    have ih := affine_F h2 ω (stepZ h2 b x)
    have hs := two_mul_stepZ h2 b x
    simp only [F, List.length_cons, beta, ones_cons, pow_succ]
    push_cast
    calc (2 : ZMod d) ^ ω.length * 2 * F h2 ω (stepZ h2 b x)
        = 2 * ((2 : ZMod d) ^ ω.length * F h2 ω (stepZ h2 b x)) := by ring
      _ = 2 * ((3 : ZMod d) ^ ones ω * stepZ h2 b x + (beta ω : ZMod d)) := by rw [ih]
      _ = (3 : ZMod d) ^ ones ω * (2 * stepZ h2 b x) + 2 * (beta ω : ZMod d) := by ring
      _ = _ := by rw [hs]; cases b <;> simp [bit, pow_add]; ring

omit [NeZero d] in
/-- If `d ∣ Δ_ω`, then `F_ω` is the translation by `β_ω / 2^L`; it fixes `x` iff `d ∣ β_ω`. -/
lemma fixed_iff (h2 : Nat.Coprime 2 d) (ω : List Bool) (hd : (d : ℤ) ∣ Delta ω) (x : ZMod d) :
    F h2 ω x = x ↔ (d : ℤ) ∣ beta ω := by
  have hA := affine_F h2 ω x
  have h23 : (2 : ZMod d) ^ ω.length = (3 : ZMod d) ^ ones ω := by
    have := (ZMod.intCast_zmod_eq_zero_iff_dvd _ d).2 hd
    unfold Delta at this; push_cast at this; exact sub_eq_zero.mp this
  have hunit : IsUnit ((2 : ZMod d) ^ ω.length) := by
    have : IsUnit (2 : ZMod d) := by
      have := (ZMod.unitOfCoprime 2 h2).isUnit; simpa [ZMod.unitOfCoprime] using this
    exact this.pow _
  rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
  constructor
  · intro hx
    rw [hx, h23] at hA
    linear_combination -hA
  · intro hb
    rw [hb, add_zero, ← h23] at hA
    exact hunit.mul_left_cancel hA

/-- Number of fixed points of `F_ω` on `ℤ/dℤ`: `d` if `d ∣ β_ω`, else `0`. -/
lemma card_fixed (h2 : Nat.Coprime 2 d) (ω : List Bool) (hd : (d : ℤ) ∣ Delta ω) :
    (univ.filter (fun x : ZMod d => F h2 ω x = x)).card = if (d : ℤ) ∣ beta ω then d else 0 := by
  have : ∀ x : ZMod d, (F h2 ω x = x ↔ (d : ℤ) ∣ beta ω) := fun x => fixed_iff h2 ω hd x
  split_ifs with hb
  · rw [Finset.filter_true_of_mem (fun x _ => (this x).2 hb), Finset.card_univ, ZMod.card]
  · rw [Finset.filter_false_of_mem (fun x _ hx => hb ((this x).1 hx)), Finset.card_empty]

/-- **Proposition 3.1 (counting form).** For any finite set `S` of words, all with the same `Δ`
  divisible by `d` (in particular `S = Ω_{L,k}` or its primitive part), and `d` odd:
  `Σ_{ω ∈ S} #Fix(F_ω) = d · #{ω ∈ S : d ∣ β_ω}`. -/
theorem return_formula (h2 : Nat.Coprime 2 d) (S : Finset (List Bool))
    (hS : ∀ ω ∈ S, (d : ℤ) ∣ Delta ω) :
    ∑ ω ∈ S, (univ.filter (fun x : ZMod d => F h2 ω x = x)).card
      = d * (S.filter (fun ω => (d : ℤ) ∣ beta ω)).card := by
  rw [Finset.sum_congr rfl (fun ω hω => card_fixed h2 ω (hS ω hω)), Finset.sum_ite, Finset.sum_const_zero,
    add_zero, Finset.sum_const, smul_eq_mul, mul_comm]

/-- The set `Ω_{L,k}` of words of length `L` with `k` ones. -/
def words (L k : ℕ) : Finset (List Bool) :=
  ((univ : Finset (Fin L → Bool)).image List.ofFn).filter (fun ω => ones ω = k)

lemma mem_words {L k : ℕ} {ω : List Bool} : ω ∈ words L k ↔ ω.length = L ∧ ones ω = k := by
  unfold words
  simp only [mem_filter, mem_image, mem_univ, true_and]
  constructor
  · rintro ⟨⟨f, rfl⟩, hk⟩; exact ⟨List.length_ofFn, hk⟩
  · rintro ⟨hL, hk⟩
    refine ⟨⟨fun i => ω.get (i.cast hL.symm), ?_⟩, hk⟩
    subst hL; exact List.ofFn_get ω

/-- **Proposition 3.1 for `Ω_{L,k}`.** If `d` is odd and `d ∣ 2^L − 3^k`, then
  `Σ_{ω ∈ Ω_{L,k}} #Fix(F_ω) = d · A_d(L,k)`. -/
theorem return_formula_words (h2 : Nat.Coprime 2 d) (L k : ℕ) (hd : (d : ℤ) ∣ 2 ^ L - 3 ^ k) :
    ∑ ω ∈ words L k, (univ.filter (fun x : ZMod d => F h2 ω x = x)).card
      = d * ((words L k).filter (fun ω => (d : ℤ) ∣ beta ω)).card := by
  apply return_formula h2
  intro ω hω
  obtain ⟨hL, hk⟩ := mem_words.1 hω
  simpa [Delta, hL, hk] using hd

end Collatz
