module

/-
  Collatz v19.5 -- Lean formalisation, stage 4a.
  Paper: Theorem 3.2, first statement (equidistribution of `β_ω` modulo a fixed `d`):
  for `d` prime to 6 and `0 < a < b < 1` there is `κ < 1` with
  `|A_d(L,k) − C(L,k)/d| ≤ (L+1) κ^L C(L,k)` whenever `a ≤ k/L ≤ b` and `d ∣ 2^L − 3^k`.
  The proof is a variant of the one in the paper (norm bound for `M_z²` on the sum-zero
  functions + compactness, coefficient extraction with roots of unity); the key step is the same:
  `B ∘ A` and `A ∘ B` differ by the translation `+1/4`.
-/
public import CollatzLean.Binomial
public import Mathlib.Analysis.InnerProductSpace.PiL2
public import Mathlib.RingTheory.RootsOfUnity.Complex

@[expose] public section

namespace Collatz

open Finset

noncomputable section

variable {d : ℕ} [NeZero d]

/-- The Hilbert space `ℓ²(ℤ/dℤ)`. -/
abbrev Ed (d : ℕ) := EuclideanSpace ℂ (ZMod d)

/-! ### The two maps are permutations -/

omit [NeZero d] in
lemma stepZ_injective (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (b : Bool) :
    Function.Injective (stepZ (d := d) h2 b) := by
  intro x y hxy
  have h := congrArg (fun t => 2 * t) hxy
  simp only [two_mul_stepZ] at h
  cases b
  · simpa using h
  · have hu : IsUnit (3 : ZMod d) := by
      have := (ZMod.unitOfCoprime 3 h3).isUnit; simpa [ZMod.unitOfCoprime] using this
    simp only [ite_true, pow_one] at h
    exact hu.mul_left_cancel (by linear_combination h)

/-- `U_b g = g ∘ step_b` as a linear map. -/
def Uop (h2 : Nat.Coprime 2 d) (b : Bool) : Ed d →ₗ[ℂ] Ed d where
  toFun g := WithLp.toLp 2 (fun x => g (stepZ h2 b x))
  map_add' f g := by ext x; simp
  map_smul' c f := by ext x; simp

omit [NeZero d] in
@[simp] lemma Uop_apply (h2 : Nat.Coprime 2 d) (b : Bool) (g : Ed d) (x : ZMod d) :
    Uop h2 b g x = g (stepZ h2 b x) := rfl

lemma norm_Uop (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (b : Bool) (g : Ed d) :
    ‖Uop h2 b g‖ = ‖g‖ := by
  have hbij : Function.Bijective (stepZ (d := d) h2 b) :=
    (Finite.injective_iff_bijective).mp (stepZ_injective h2 h3 b)
  set e := Equiv.ofBijective _ hbij
  have hsq : ‖Uop h2 b g‖ ^ 2 = ‖g‖ ^ 2 := by
    rw [EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
    simp only [Uop_apply]
    exact Equiv.sum_comp e (fun x => ‖g x‖ ^ 2)
  exact (sq_eq_sq₀ (norm_nonneg _) (norm_nonneg _)).mp hsq

lemma sum_Uop (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (b : Bool) (g : Ed d) :
    ∑ x, Uop h2 b g x = ∑ x, g x := by
  have hbij : Function.Bijective (stepZ (d := d) h2 b) :=
    (Finite.injective_iff_bijective).mp (stepZ_injective h2 h3 b)
  simp only [Uop_apply]
  exact Equiv.sum_comp (Equiv.ofBijective _ hbij) (fun x => g x)

/-! ### The operator `M_z = U_0 + z U_1` -/

def Mz (h2 : Nat.Coprime 2 d) (z : ℂ) (g : Ed d) : Ed d := Uop h2 false g + z • Uop h2 true g

omit [NeZero d] in
lemma Mz_apply (h2 : Nat.Coprime 2 d) (z : ℂ) (g : Ed d) (x : ZMod d) :
    Mz h2 z g x = g (stepZ h2 false x) + z * g (stepZ h2 true x) := by
  simp [Mz]

lemma norm_Mz_le (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (z : ℂ) (g : Ed d) :
    ‖Mz h2 z g‖ ≤ (1 + ‖z‖) * ‖g‖ := by
  unfold Mz
  calc ‖Uop h2 false g + z • Uop h2 true g‖ ≤ ‖Uop h2 false g‖ + ‖z • Uop h2 true g‖ := norm_add_le _ _
    _ = (1 + ‖z‖) * ‖g‖ := by rw [norm_smul, norm_Uop h2 h3, norm_Uop h2 h3]; ring

lemma sum_Mz (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (z : ℂ) (g : Ed d) :
    ∑ x, Mz h2 z g x = (1 + z) * ∑ x, g x := by
  simp only [Mz_apply, Finset.sum_add_distrib, ← Finset.mul_sum]
  have h0 := sum_Uop h2 h3 false g
  have h1 := sum_Uop h2 h3 true g
  simp only [Uop_apply] at h0 h1
  rw [h0, h1]; ring

lemma continuous_Mz (h2 : Nat.Coprime 2 d) :
    Continuous (fun p : ℂ × Ed d => Mz h2 p.1 (Mz h2 p.1 p.2)) := by
  have hU : ∀ b, Continuous (Uop (d := d) h2 b) := fun b => LinearMap.continuous_of_finiteDimensional _
  unfold Mz
  have hM : Continuous (fun p : ℂ × Ed d => Uop h2 false p.2 + p.1 • Uop h2 true p.2) :=
    ((hU false).comp continuous_snd).add (continuous_fst.smul ((hU true).comp continuous_snd))
  refine ((hU false).comp hM).add (continuous_fst.smul ((hU true).comp hM))

/-! ### The key identity: `B ∘ A = A ∘ B + 1/4` -/

omit [NeZero d] in
lemma stepZ_comm (h2 : Nat.Coprime 2 d) (x : ZMod d) :
    stepZ h2 true (stepZ h2 false x) = stepZ h2 false (stepZ h2 true x) +
      (((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ) : ZMod d) ^ 2 := by
  have h2h : 2 * (((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ) : ZMod d) = 1 := by
    have : ((ZMod.unitOfCoprime 2 h2 : (ZMod d)ˣ) : ZMod d) *
        (((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ) : ZMod d) = 1 := Units.mul_inv _
    simpa [ZMod.unitOfCoprime] using this
  simp only [stepZ, bit, ite_true, Bool.false_eq_true, ite_false, pow_one, pow_zero, one_mul,
    Int.cast_one, Int.cast_zero, add_zero]
  linear_combination (-(((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ) : ZMod d)) * h2h

/-! ### Shift invariance forces constancy -/

lemma eq_zero_of_shift_invariant (f : Ed d) (t : ZMod d) (ht : IsUnit t)
    (hinv : ∀ y, f (y + t) = f y) (hsum : ∑ x, f x = 0) : f = 0 := by
  obtain ⟨u, rfl⟩ := ht
  have hn : ∀ n : ℕ, f ((n : ZMod d) * u) = f 0 := by
    intro n; induction n with
    | zero => simp
    | succ n ih => rw [Nat.cast_succ, add_mul, one_mul, hinv, ih]
  have hconst : ∀ y, f y = f 0 := by
    intro y
    have : y = (((y * ((u⁻¹ : (ZMod d)ˣ) : ZMod d)).val : ℕ) : ZMod d) * u := by
      rw [ZMod.natCast_zmod_val, mul_assoc, Units.inv_mul, mul_one]
    rw [this, hn]
  have hd : (d : ℂ) ≠ 0 := by exact_mod_cast NeZero.ne d
  have h0 : (d : ℂ) * f 0 = 0 := by
    rw [← hsum, Finset.sum_congr rfl (fun y _ => hconst y), Finset.sum_const, Finset.card_univ, ZMod.card,
      nsmul_eq_mul]
  have hf0 : f 0 = 0 := (mul_eq_zero.mp h0).resolve_left hd
  ext y; rw [hconst y, hf0]; simp

/-! ### Strict contraction of `M_z²` on sum-zero functions -/

omit [NeZero d] in
lemma Mz_smul (h2 : Nat.Coprime 2 d) (z c : ℂ) (g : Ed d) : Mz h2 z (c • g) = c • Mz h2 z g := by
  unfold Mz; rw [map_smul, map_smul, smul_add, smul_comm z c]

omit [NeZero d] in
lemma Mz_zero (h2 : Nat.Coprime 2 d) (z : ℂ) : Mz h2 z (0 : Ed d) = 0 := by
  unfold Mz; simp

lemma norm_MzMz_lt (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (z : ℂ) (hz : z ≠ 0) (f : Ed d)
    (hsum : ∑ x, f x = 0) (hf : f ≠ 0) :
    ‖Mz h2 z (Mz h2 z f)‖ < (1 + ‖z‖) ^ 2 * ‖f‖ := by
  set U0 := Uop (d := d) h2 false
  set U1 := Uop (d := d) h2 true
  have hexp : Mz h2 z (Mz h2 z f) =
      U0 (U0 f) + (z • U0 (U1 f) + z • U1 (U0 f)) + (z ^ 2) • U1 (U1 f) := by
    simp only [Mz, map_add, map_smul, smul_add, smul_smul, U0, U1]
    rw [pow_two]; abel
  have nU : ∀ b g, ‖Uop (d := d) h2 b g‖ = ‖g‖ := fun b g => norm_Uop h2 h3 b g
  have na : ‖U0 (U0 f)‖ = ‖f‖ := by simp only [U0, nU]
  have nb : ‖z • U0 (U1 f)‖ = ‖z‖ * ‖f‖ := by rw [norm_smul]; simp only [U0, U1, nU]
  have nc : ‖z • U1 (U0 f)‖ = ‖z‖ * ‖f‖ := by rw [norm_smul]; simp only [U0, U1, nU]
  have ne : ‖(z ^ 2) • U1 (U1 f)‖ = ‖z‖ ^ 2 * ‖f‖ := by rw [norm_smul, norm_pow]; simp only [U1, nU]
  by_contra hge
  replace hge := not_lt.mp hge
  rw [hexp] at hge
  set b := z • U0 (U1 f)
  set c := z • U1 (U0 f)
  have htri : ‖U0 (U0 f) + (b + c) + (z ^ 2) • U1 (U1 f)‖ ≤
      ‖U0 (U0 f)‖ + ‖b + c‖ + ‖(z ^ 2) • U1 (U1 f)‖ := norm_add₃_le
  have hbc : 2 * (‖z‖ * ‖f‖) ≤ ‖b + c‖ := by nlinarith [norm_nonneg f, norm_nonneg z]
  have hbc' : ‖b + c‖ ≤ ‖b‖ + ‖c‖ := norm_add_le _ _
  have hpar := parallelogram_law_with_norm ℂ b c
  have hsub : ‖b - c‖ ^ 2 ≤ 0 := by
    rw [nb, nc] at hbc' hpar
    nlinarith [norm_nonneg (b + c), norm_nonneg z, norm_nonneg f]
  have hbcEq : b = c := by
    have : ‖b - c‖ = 0 := by nlinarith [norm_nonneg (b - c), sq_nonneg ‖b - c‖]
    exact sub_eq_zero.mp (norm_eq_zero.mp this)
  have hcomm : U0 (U1 f) = U1 (U0 f) := smul_right_injective _ hz hbcEq
  have hpt : ∀ x, f (stepZ h2 true (stepZ h2 false x)) = f (stepZ h2 false (stepZ h2 true x)) := by
    intro x
    have := congrArg (fun g : Ed d => g x) hcomm
    simpa [U0, U1] using this
  set t : ZMod d := (((ZMod.unitOfCoprime 2 h2)⁻¹ : (ZMod d)ˣ) : ZMod d) ^ 2
  have ht : IsUnit t := (Units.isUnit _).pow 2
  have hAB : Function.Surjective (fun x => stepZ (d := d) h2 false (stepZ h2 true x)) := by
    have hi : Function.Injective (fun x => stepZ (d := d) h2 false (stepZ h2 true x)) :=
      (stepZ_injective h2 h3 false).comp (stepZ_injective h2 h3 true)
    exact (Finite.injective_iff_bijective.mp hi).2
  have hinv : ∀ y, f (y + t) = f y := by
    intro y
    obtain ⟨x, rfl⟩ := hAB y
    simp only
    rw [← stepZ_comm h2 x, hpt x]
  exact hf (eq_zero_of_shift_invariant f t ht hinv hsum)

/-! ### Uniform bound by compactness -/

lemma exists_theta (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (r1 r2 : ℝ) (hr1 : 0 < r1) :
    ∃ θ : ℝ, 0 ≤ θ ∧ θ < 1 ∧ ∀ z : ℂ, r1 ≤ ‖z‖ → ‖z‖ ≤ r2 → ∀ f : Ed d, ∑ x, f x = 0 →
      ‖Mz h2 z (Mz h2 z f)‖ ≤ θ * (1 + ‖z‖) ^ 2 * ‖f‖ := by
  let Z : Set ℂ := {z | r1 ≤ ‖z‖ ∧ ‖z‖ ≤ r2}
  let S : Set (Ed d) := {f | ∑ x, f x = 0 ∧ ‖f‖ = 1}
  have hsumc : Continuous (fun f : Ed d => ∑ x, f x) :=
    continuous_finsetSum _ (fun x _ => PiLp.continuous_apply 2 _ x)
  have hZ : IsCompact Z := by
    apply Metric.isCompact_of_isClosed_isBounded
    · exact (isClosed_le continuous_const continuous_norm).inter (isClosed_le continuous_norm continuous_const)
    · exact (Metric.isBounded_closedBall (x := (0:ℂ)) (r := r2)).subset
        (fun z hz => by simpa using hz.2)
  have hS : IsCompact S := by
    apply Metric.isCompact_of_isClosed_isBounded
    · exact (isClosed_eq hsumc continuous_const).inter (isClosed_eq continuous_norm continuous_const)
    · exact (Metric.isBounded_closedBall (x := (0 : Ed d)) (r := 1)).subset
        (fun f hf => by simp [hf.2])
  let Φ : ℂ × Ed d → ℝ := fun p => ‖Mz h2 p.1 (Mz h2 p.1 p.2)‖ / (1 + ‖p.1‖) ^ 2
  have hΦc : Continuous Φ := by
    apply Continuous.div ((continuous_Mz h2).norm)
    · exact (continuous_const.add (continuous_norm.comp continuous_fst)).pow 2
    · intro p; positivity
  have hlt : ∀ p ∈ Z ×ˢ S, Φ p < 1 := by
    rintro ⟨z, f⟩ ⟨⟨hz1, _⟩, ⟨hfs, hf1⟩⟩
    have hz0 : z ≠ 0 := by intro h; rw [h, norm_zero] at hz1; linarith
    have hf0 : f ≠ 0 := by intro h; rw [h, norm_zero] at hf1; exact zero_ne_one hf1
    have := norm_MzMz_lt h2 h3 z hz0 f hfs hf0
    rw [hf1, mul_one] at this
    show ‖Mz h2 z (Mz h2 z f)‖ / (1 + ‖z‖) ^ 2 < 1
    rw [div_lt_one (by positivity)]; exact this
  -- bound for sum-zero f, from the bound for unit vectors
  have scale : ∀ θ : ℝ, (∀ p ∈ Z ×ˢ S, Φ p ≤ θ) → ∀ z : ℂ, r1 ≤ ‖z‖ → ‖z‖ ≤ r2 →
      ∀ f : Ed d, ∑ x, f x = 0 → ‖Mz h2 z (Mz h2 z f)‖ ≤ θ * (1 + ‖z‖) ^ 2 * ‖f‖ := by
    intro θ hθ z hz1 hz2 f hf
    by_cases hf0 : f = 0
    · simp [hf0, Mz_zero]
    have hnf : 0 < ‖f‖ := norm_pos_iff.mpr hf0
    set u : Ed d := ((‖f‖⁻¹ : ℝ) : ℂ) • f
    have hu : u ∈ S := by
      refine ⟨?_, ?_⟩
      · simp only [u, PiLp.smul_apply, smul_eq_mul, ← Finset.mul_sum, hf, mul_zero]
      · rw [norm_smul, Complex.norm_real, Real.norm_eq_abs, abs_inv, abs_norm, inv_mul_cancel₀ hnf.ne']
    have h1 := hθ (z, u) ⟨⟨hz1, hz2⟩, hu⟩
    simp only [Φ] at h1
    rw [div_le_iff₀ (by positivity)] at h1
    have hMu : Mz h2 z (Mz h2 z u) = ((‖f‖⁻¹ : ℝ) : ℂ) • Mz h2 z (Mz h2 z f) := by
      simp only [u, Mz_smul]
    rw [hMu, norm_smul, Complex.norm_real, Real.norm_eq_abs, abs_inv, abs_norm] at h1
    have := mul_le_mul_of_nonneg_left h1 hnf.le
    rw [← mul_assoc, mul_inv_cancel₀ hnf.ne', one_mul] at this
    linarith
  by_cases hne : (Z ×ˢ S).Nonempty
  · obtain ⟨p0, hp0, hmax⟩ := (hZ.prod hS).exists_isMaxOn hne hΦc.continuousOn
    refine ⟨max (Φ p0) 0, le_max_right _ _, max_lt (hlt p0 hp0) one_pos, ?_⟩
    exact scale _ (fun p hp => (hmax hp).trans (le_max_left _ _))
  · refine ⟨0, le_refl _, one_pos, ?_⟩
    exact scale 0 (fun p hp => absurd ⟨p, hp⟩ hne)

/-! ### Iterates -/

lemma sum_iterate_Mz_zero (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (z : ℂ) (f : Ed d)
    (hf : ∑ x, f x = 0) : ∀ n, ∑ x, ((Mz h2 z)^[n] f) x = 0 := by
  intro n; induction n with
  | zero => simpa using hf
  | succ n ih => rw [Function.iterate_succ_apply', sum_Mz h2 h3, ih, mul_zero]

lemma norm_iterate_Mz (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (θ : ℝ) (hθ : 0 ≤ θ) (z : ℂ)
    (hz : ∀ f : Ed d, ∑ x, f x = 0 → ‖Mz h2 z (Mz h2 z f)‖ ≤ θ * (1 + ‖z‖) ^ 2 * ‖f‖)
    (L : ℕ) (f : Ed d) (hf : ∑ x, f x = 0) :
    ‖(Mz h2 z)^[L] f‖ ≤ θ ^ (L / 2) * (1 + ‖z‖) ^ L * ‖f‖ := by
  have even : ∀ m : ℕ, ∀ f : Ed d, ∑ x, f x = 0 →
      ‖(Mz h2 z)^[2 * m] f‖ ≤ θ ^ m * (1 + ‖z‖) ^ (2 * m) * ‖f‖ := by
    intro m; induction m with
    | zero => intro f _; simp
    | succ m ih =>
      intro f hf
      rw [show 2 * (m + 1) = 2 * m + 2 by ring, Function.iterate_add_apply]
      have hs : ∑ x, (Mz h2 z)^[2] f x = 0 := sum_iterate_Mz_zero h2 h3 z f hf 2
      have h1 := ih _ hs
      have h2' : ‖(Mz h2 z)^[2] f‖ ≤ θ * (1 + ‖z‖) ^ 2 * ‖f‖ := by
        simpa [Function.iterate_succ_apply] using hz f hf
      calc ‖(Mz h2 z)^[2 * m] ((Mz h2 z)^[2] f)‖ ≤ θ ^ m * (1 + ‖z‖) ^ (2 * m) * ‖(Mz h2 z)^[2] f‖ := h1
        _ ≤ θ ^ m * (1 + ‖z‖) ^ (2 * m) * (θ * (1 + ‖z‖) ^ 2 * ‖f‖) :=
            mul_le_mul_of_nonneg_left h2' (by positivity)
        _ = θ ^ (m + 1) * (1 + ‖z‖) ^ (2 * m + 2) * ‖f‖ := by ring
  obtain ⟨m, rfl | rfl⟩ := Nat.even_or_odd' L
  · rw [show 2 * m / 2 = m by omega]; exact even m f hf
  · rw [show (2 * m + 1) / 2 = m by omega, Function.iterate_add_apply]
    have hs : ∑ x, (Mz h2 z)^[1] f x = 0 := sum_iterate_Mz_zero h2 h3 z f hf 1
    have h1 := even m _ hs
    have h2' : ‖(Mz h2 z)^[1] f‖ ≤ (1 + ‖z‖) * ‖f‖ := by simpa using norm_Mz_le h2 h3 z f
    calc ‖(Mz h2 z)^[2 * m] ((Mz h2 z)^[1] f)‖ ≤ θ ^ m * (1 + ‖z‖) ^ (2 * m) * ‖(Mz h2 z)^[1] f‖ := h1
      _ ≤ θ ^ m * (1 + ‖z‖) ^ (2 * m) * ((1 + ‖z‖) * ‖f‖) :=
          mul_le_mul_of_nonneg_left h2' (by positivity)
      _ = θ ^ m * (1 + ‖z‖) ^ (2 * m + 1) * ‖f‖ := by ring

/-! ### Expansion over words -/

lemma allWords_zero : allWords 0 = {[]} := by
  ext ω; simp [mem_allWords]

omit [NeZero d] in
lemma iterate_Mz_apply (h2 : Nat.Coprime 2 d) (z : ℂ) : ∀ (L : ℕ) (g : Ed d) (x : ZMod d),
    ((Mz h2 z)^[L] g) x = ∑ ω ∈ allWords L, z ^ ones ω * g (F h2 ω x)
  | 0, g, x => by simp [allWords_zero, F, ones]
  | L + 1, g, x => by
    rw [Function.iterate_succ_apply', Mz_apply, iterate_Mz_apply h2 z L g, iterate_Mz_apply h2 z L g,
      allWords_succ, Finset.sum_image (fun p _ q _ h => by simpa [Prod.ext_iff] using h), Finset.sum_product,
      Fintype.sum_bool]
    simp only [F, ones_cons, ite_true, Bool.false_eq_true, ite_false, zero_add, Finset.mul_sum]
    rw [add_comm]
    congr 1
    apply Finset.sum_congr rfl; intro ω _; ring

/-! ### The trace on sum-zero functions -/

/-- `#Fix(F_ω) − 1`. -/
def cfix (h2 : Nat.Coprime 2 d) (ω : List Bool) : ℂ :=
  ((univ.filter (fun x : ZMod d => F h2 ω x = x)).card : ℂ) - 1

/-- `δ_x − 1/d`, a function with sum zero. -/
def δq (x : ZMod d) : Ed d := WithLp.toLp 2 (fun y => (if y = x then (1 : ℂ) else 0) - 1 / (d : ℂ))

omit [NeZero d] in
lemma δq_apply (x y : ZMod d) : δq x y = (if y = x then (1 : ℂ) else 0) - 1 / (d : ℂ) := rfl

lemma sum_δq (x : ZMod d) : ∑ y, δq x y = 0 := by
  have hd : (d : ℂ) ≠ 0 := by exact_mod_cast NeZero.ne d
  simp only [δq_apply, Finset.sum_sub_distrib, Finset.sum_ite_eq', Finset.mem_univ, ite_true,
    Finset.sum_const, Finset.card_univ, ZMod.card, nsmul_eq_mul]
  field_simp; ring

lemma norm_δq_le (x : ZMod d) : ‖δq x‖ ≤ 2 * d := by
  have hd1 : (1 : ℝ) ≤ d := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr (NeZero.ne d)
  have hpt : ∀ y, ‖δq x y‖ ≤ 2 := by
    intro y
    rw [δq_apply]
    calc ‖(if y = x then (1 : ℂ) else 0) - 1 / (d : ℂ)‖ ≤ ‖(if y = x then (1 : ℂ) else 0)‖ + ‖1 / (d : ℂ)‖ :=
          norm_sub_le _ _
      _ ≤ 1 + 1 := by
          apply add_le_add
          · split_ifs <;> simp
          · rw [norm_div, norm_one, Complex.norm_natCast]
            exact (div_le_one (by linarith)).mpr hd1
      _ = 2 := by norm_num
  have hsq : ‖δq x‖ ^ 2 ≤ (2 * d) ^ 2 := by
    rw [EuclideanSpace.norm_sq_eq]
    calc ∑ y, ‖δq x y‖ ^ 2 ≤ ∑ _y : ZMod d, (2:ℝ) ^ 2 :=
          Finset.sum_le_sum (fun y _ => pow_le_pow_left₀ (norm_nonneg _) (hpt y) 2)
      _ = d * 4 := by rw [Finset.sum_const, Finset.card_univ, ZMod.card, nsmul_eq_mul]; ring
      _ ≤ (2 * d) ^ 2 := by nlinarith
  exact (pow_le_pow_iff_left₀ (norm_nonneg _) (by positivity) (by norm_num)).mp hsq

/-- The generating function `G(z) = Σ_ω z^{|ω|} (#Fix F_ω − 1)` as a trace on sum-zero functions. -/
lemma G_eq (h2 : Nat.Coprime 2 d) (z : ℂ) (L : ℕ) :
    ∑ x, ((Mz h2 z)^[L] (δq x)) x = ∑ ω ∈ allWords L, z ^ ones ω * cfix h2 ω := by
  have hd : (d : ℂ) ≠ 0 := by exact_mod_cast NeZero.ne d
  simp only [iterate_Mz_apply h2 z L]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro ω _
  rw [← Finset.mul_sum]
  congr 1
  simp only [δq_apply, cfix, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, ZMod.card,
    nsmul_eq_mul]
  rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul, mul_one]
  field_simp

lemma norm_G_le (h2 : Nat.Coprime 2 d) (h3 : Nat.Coprime 3 d) (θ : ℝ) (hθ : 0 ≤ θ) (z : ℂ)
    (hz : ∀ f : Ed d, ∑ x, f x = 0 → ‖Mz h2 z (Mz h2 z f)‖ ≤ θ * (1 + ‖z‖) ^ 2 * ‖f‖) (L : ℕ) :
    ‖∑ ω ∈ allWords L, z ^ ones ω * cfix h2 ω‖ ≤ 2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + ‖z‖) ^ L) := by
  rw [← G_eq]
  calc ‖∑ x, ((Mz h2 z)^[L] (δq x)) x‖ ≤ ∑ x, ‖((Mz h2 z)^[L] (δq x)) x‖ := norm_sum_le _ _
    _ ≤ ∑ x : ZMod d, ‖(Mz h2 z)^[L] (δq x)‖ :=
        Finset.sum_le_sum (fun x _ => PiLp.norm_apply_le _ x)
    _ ≤ ∑ _x : ZMod d, θ ^ (L / 2) * (1 + ‖z‖) ^ L * (2 * d) := by
        apply Finset.sum_le_sum; intro x _
        calc ‖(Mz h2 z)^[L] (δq x)‖ ≤ θ ^ (L / 2) * (1 + ‖z‖) ^ L * ‖δq x‖ :=
              norm_iterate_Mz h2 h3 θ hθ z hz L (δq x) (sum_δq x)
          _ ≤ θ ^ (L / 2) * (1 + ‖z‖) ^ L * (2 * d) :=
              mul_le_mul_of_nonneg_left (norm_δq_le x) (by positivity)
    _ = 2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + ‖z‖) ^ L) := by
        simp [Finset.card_univ, ZMod.card]; ring

/-! ### Coefficient extraction with roots of unity -/

lemma ones_le_length (ω : List Bool) : ones ω ≤ ω.length := List.count_le_length

lemma coeff_extract (L k : ℕ) (hk : k ≤ L) (c : List Bool → ℂ) (r : ℂ) :
    ∑ j ∈ range (L + 1), (∑ ω ∈ allWords L, (r * Complex.exp (2 * Real.pi * Complex.I / (L + 1 : ℕ)) ^ j) ^ ones ω * c ω) *
        Complex.exp (2 * Real.pi * Complex.I / (L + 1 : ℕ)) ^ (j * (L + 1 - k))
      = (L + 1 : ℕ) * r ^ k * ∑ ω ∈ words L k, c ω := by
  set N := L + 1
  set ζ := Complex.exp (2 * Real.pi * Complex.I / (N : ℕ))
  have hζ : IsPrimitiveRoot ζ N := Complex.isPrimitiveRoot_exp N (by omega)
  have key : ∀ ω ∈ allWords L, ∑ j ∈ range N, (r * ζ ^ j) ^ ones ω * c ω * ζ ^ (j * (N - k))
      = if ones ω = k then N * r ^ k * c ω else 0 := by
    intro ω hω
    have hlen : ones ω ≤ L := (ones_le_length ω).trans (mem_allWords.mp hω).le
    have hterm : ∀ j, (r * ζ ^ j) ^ ones ω * c ω * ζ ^ (j * (N - k))
        = r ^ ones ω * c ω * (ζ ^ (ones ω + (N - k))) ^ j := by
      intro j
      rw [mul_pow, ← pow_mul, ← pow_mul, show (ones ω + (N - k)) * j = j * ones ω + j * (N - k) by ring,
        pow_add]
      ring
    simp only [hterm, ← Finset.mul_sum]
    split_ifs with hok
    · rw [hok, show k + (N - k) = N by omega, hζ.pow_eq_one]
      simp only [one_pow, Finset.sum_const, Finset.card_range, nsmul_eq_mul, mul_one]
      ring
    · have hne : ζ ^ (ones ω + (N - k)) ≠ 1 := by
        rw [Ne, hζ.pow_eq_one_iff_dvd]
        rintro ⟨m, hm⟩
        have hlt2 : ones ω + (N - k) < 2 * N := by omega
        have hne' : ones ω + (N - k) ≠ N := by omega
        have hpos : 0 < ones ω + (N - k) := by omega
        rcases m with _ | _ | m
        · simp at hm; omega
        · simp at hm; omega
        · have : N * (m + 1 + 1) = N * m + 2 * N := by ring
          rw [this] at hm; omega
      rw [geom_sum_eq hne, ← pow_mul, mul_comm (ones ω + (N - k)) N, pow_mul, hζ.pow_eq_one, one_pow,
        sub_self, zero_div, mul_zero]
  calc ∑ j ∈ range N, (∑ ω ∈ allWords L, (r * ζ ^ j) ^ ones ω * c ω) * ζ ^ (j * (N - k))
      = ∑ ω ∈ allWords L, ∑ j ∈ range N, (r * ζ ^ j) ^ ones ω * c ω * ζ ^ (j * (N - k)) := by
        rw [Finset.sum_comm]; apply Finset.sum_congr rfl; intro j _; rw [Finset.sum_mul]
    _ = ∑ ω ∈ allWords L, if ones ω = k then N * r ^ k * c ω else 0 := Finset.sum_congr rfl key
    _ = N * r ^ k * ∑ ω ∈ words L k, c ω := by
        rw [← Finset.sum_filter, words_eq_filter, Finset.mul_sum]

/-! ### Absorbing constants -/

lemma absorb (C κ0 : ℝ) (hκ0 : 0 ≤ κ0) (hκ1 : κ0 < 1) :
    ∃ κ : ℝ, 0 ≤ κ ∧ κ < 1 ∧ ∀ L : ℕ, C * κ0 ^ L ≤ κ ^ L ∨ 1 ≤ (L + 1) * κ ^ L := by
  have hκ1pos : 0 < (1 + κ0) / 2 := by linarith
  have hκ01 : κ0 < (1 + κ0) / 2 := by linarith
  have hκ1lt : (1 + κ0) / 2 < 1 := by linarith
  set κ1 := (1 + κ0) / 2 with hκ1def
  have hlim : Filter.Tendsto (fun L : ℕ => C * (κ0 / κ1) ^ L) Filter.atTop (nhds 0) := by
    have := tendsto_pow_atTop_nhds_zero_of_lt_one (div_nonneg hκ0 hκ1pos.le)
      ((div_lt_one hκ1pos).mpr hκ01)
    simpa using this.const_mul C
  obtain ⟨L0, hL0⟩ := Filter.eventually_atTop.mp (hlim.eventually (gt_mem_nhds (show (0:ℝ) < 1 by norm_num)))
  have hεpos : (0:ℝ) < 1 / (2 * ((L0:ℝ) + 1)) := by positivity
  have hεle : 1 / (2 * ((L0:ℝ) + 1)) ≤ 1 / 2 := by
    apply div_le_div_of_nonneg_left (by norm_num) (by norm_num)
    nlinarith [(L0.cast_nonneg : (0:ℝ) ≤ L0)]
  have hκ2lt : 1 - 1 / (2 * ((L0:ℝ) + 1)) < 1 := by linarith
  have hκ2nonneg : 0 ≤ 1 - 1 / (2 * ((L0:ℝ) + 1)) := by linarith
  set κ2 : ℝ := 1 - 1 / (2 * ((L0:ℝ) + 1)) with hκ2def
  refine ⟨max κ1 κ2, le_max_of_le_right hκ2nonneg, max_lt hκ1lt hκ2lt, ?_⟩
  intro L
  rcases le_or_gt L0 L with hL | hL
  · left
    have h1 := (hL0 L hL).le
    have hpow : κ0 ^ L = κ1 ^ L * (κ0 / κ1) ^ L := by rw [← mul_pow, mul_div_cancel₀ _ hκ1pos.ne']
    calc C * κ0 ^ L = κ1 ^ L * (C * (κ0 / κ1) ^ L) := by rw [hpow]; ring
      _ ≤ κ1 ^ L * 1 := mul_le_mul_of_nonneg_left h1 (by positivity)
      _ ≤ (max κ1 κ2) ^ L := by rw [mul_one]; exact pow_le_pow_left₀ hκ1pos.le (le_max_left _ _) L
  · right
    -- κ2^L ≥ 1 - L/(2(L0+1)) ≥ 1/2 by Bernoulli
    have hb : 1 + (L : ℝ) * (-(1 / (2 * ((L0:ℝ) + 1)))) ≤ κ2 ^ L := by
      have := one_add_mul_le_pow (show (-2 : ℝ) ≤ -(1 / (2 * ((L0:ℝ) + 1))) by linarith) L
      rw [hκ2def]; convert this using 2
    have hhalf : (1:ℝ) / 2 ≤ 1 + (L : ℝ) * (-(1 / (2 * ((L0:ℝ) + 1)))) := by
      have hLL : (L : ℝ) ≤ L0 := by exact_mod_cast hL.le
      have : (L : ℝ) * (1 / (2 * ((L0:ℝ) + 1))) ≤ 1 / 2 := by
        rw [mul_one_div, div_le_iff₀ (by positivity)]; nlinarith
      linarith
    have hpow : κ2 ^ L ≤ (max κ1 κ2) ^ L := pow_le_pow_left₀ hκ2nonneg (le_max_right _ _) L
    rcases Nat.eq_zero_or_pos L with h0 | hpos
    · subst h0; simp
    · have h1L : (1:ℝ) ≤ L := by exact_mod_cast hpos
      nlinarith [pow_nonneg hκ2nonneg L]

/-! ### Theorem 3.2, first statement -/

/-- `A_d(L,k)`: the number of `ω ∈ Ω_{L,k}` with `d ∣ β_ω`. -/
def Ad (d L k : ℕ) : ℕ := ((words L k).filter (fun ω => (d : ℤ) ∣ beta ω)).card

/-- **Theorem 3.2 (first statement).** Let `d` be prime to 6 and `0 < a < b < 1`. There is `κ < 1`
  such that for all `L, k` with `a ≤ k/L ≤ b` and `d ∣ 2^L − 3^k`:
  `|A_d(L,k) − C(L,k)/d| ≤ (L+1) κ^L C(L,k)`. -/
theorem equidistribution (h6 : Nat.Coprime 6 d) (a b : ℝ) (ha : 0 < a) (hab : a < b) (hb : b < 1) :
    ∃ κ : ℝ, 0 ≤ κ ∧ κ < 1 ∧ ∀ L k : ℕ, a ≤ (k : ℝ) / L → (k : ℝ) / L ≤ b →
      (d : ℤ) ∣ 2 ^ L - 3 ^ k →
      |(Ad d L k : ℝ) - (Nat.choose L k : ℝ) / d| ≤ (L + 1) * κ ^ L * Nat.choose L k := by
  have h2 : Nat.Coprime 2 d := Nat.Coprime.coprime_dvd_left (by norm_num) h6
  have h3 : Nat.Coprime 3 d := Nat.Coprime.coprime_dvd_left (by norm_num) h6
  have ha1 : a < 1 := lt_trans hab hb
  have hr1 : 0 < a / (1 - a) := div_pos ha (by linarith)
  set r1 := a / (1 - a)
  set r2 := b / (1 - b)
  obtain ⟨θ, hθ0, hθ1, hθ⟩ := exists_theta (d := d) h2 h3 r1 r2 hr1
  have hκ0pos : 0 < (1 + θ) / 2 := by linarith
  have hκ0lt : (1 + θ) / 2 < 1 := by linarith
  have hθκ : θ ≤ ((1 + θ) / 2) ^ 2 := by nlinarith [sq_nonneg (1 - θ)]
  set κ0 := (1 + θ) / 2 with hκ0def
  have hd : (1 : ℝ) ≤ d := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr (NeZero.ne d)
  obtain ⟨κ, hκ0', hκ1', hκ⟩ := absorb (2 * d / κ0) κ0 hκ0pos.le hκ0lt
  refine ⟨κ, hκ0', hκ1', ?_⟩
  intro L k hka hkb hdvd
  set Nb := (Nat.choose L k : ℝ)
  have hNb : 0 ≤ Nb := Nat.cast_nonneg _
  -- trivial bound
  have hA_le : (Ad d L k : ℝ) ≤ Nb := by
    have : Ad d L k ≤ (words L k).card := Finset.card_filter_le _ _
    rw [card_words] at this
    show (Ad d L k : ℝ) ≤ (Nat.choose L k : ℝ); exact_mod_cast this
  have htriv : |(Ad d L k : ℝ) - Nb / d| ≤ Nb := by
    rw [abs_le]; constructor
    · have : Nb / d ≤ Nb := div_le_self hNb hd
      have : (0:ℝ) ≤ Ad d L k := Nat.cast_nonneg _
      linarith
    · have : 0 ≤ Nb / d := div_nonneg hNb (by linarith)
      linarith
  -- main bound
  have hL0 : 0 < L := by
    rcases Nat.eq_zero_or_pos L with h | h
    · subst h; simp at hka; linarith
    · exact h
  have hkpos : 0 < k := by
    rcases Nat.eq_zero_or_pos k with h | h
    · subst h; simp at hka; linarith
    · exact h
  have hkL : k < L := by
    by_contra hc; replace hc := not_lt.mp hc
    have : (1:ℝ) ≤ (k : ℝ) / L := by
      rw [le_div_iff₀ (by exact_mod_cast hL0)]; simpa using (show (L:ℝ) ≤ k by exact_mod_cast hc)
    linarith
  set p : ℝ := (k : ℝ) / L
  set r : ℝ := (k : ℝ) / (L - k)
  have hkL' : (k:ℝ) < L := by exact_mod_cast hkL
  have hLk : (0 : ℝ) < L - k := by linarith
  have hrpos : 0 < r := div_pos (by exact_mod_cast hkpos) hLk
  have hr_eq : r = p / (1 - p) := by
    simp only [r, p]; field_simp
  have hp1 : p < 1 := lt_of_le_of_lt hkb hb
  have hmono : ∀ x y : ℝ, x ≤ y → y < 1 → x / (1 - x) ≤ y / (1 - y) := by
    intro x y hxy hy
    rw [div_le_div_iff₀ (by linarith) (by linarith)]; nlinarith
  have hr1le : r1 ≤ r := by rw [hr_eq]; exact hmono a p hka hp1
  have hrle2 : r ≤ r2 := by rw [hr_eq]; exact hmono p b hkb hb
  -- the root-of-unity identity
  set c : List Bool → ℂ := cfix h2
  have hext := coeff_extract L k hkL.le c (r : ℂ)
  set ζ := Complex.exp (2 * Real.pi * Complex.I / (L + 1 : ℕ))
  have hζnorm : ∀ j : ℕ, ‖(r : ℂ) * ζ ^ j‖ = r := by
    intro j
    have : ‖ζ‖ = 1 := by
      simp only [ζ, Complex.norm_exp]
      simp [Complex.mul_re, Complex.div_re]
    rw [norm_mul, norm_pow, this, one_pow, mul_one, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hrpos]
  have hbound : ∀ j : ℕ, ‖∑ ω ∈ allWords L, ((r : ℂ) * ζ ^ j) ^ ones ω * c ω‖
      ≤ 2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + r) ^ L) := by
    intro j
    have := norm_G_le h2 h3 θ hθ0 ((r : ℂ) * ζ ^ j)
      (hθ _ (by rw [hζnorm]; exact hr1le) (by rw [hζnorm]; exact hrle2)) L
    rwa [hζnorm] at this
  -- Σ_{words} c = d·A − N
  have hsumc : ∑ ω ∈ words L k, c ω = (d : ℂ) * (Ad d L k : ℂ) - (Nb : ℂ) := by
    have hrf := return_formula_words h2 L k (by exact_mod_cast hdvd)
    simp only [c, cfix, Finset.sum_sub_distrib, Finset.sum_const, nsmul_eq_mul, mul_one]
    rw [card_words]
    have : (∑ ω ∈ words L k, ((univ.filter (fun x : ZMod d => F h2 ω x = x)).card : ℂ))
        = ((d * ((words L k).filter (fun ω => (d : ℤ) ∣ beta ω)).card : ℕ) : ℂ) := by
      rw [← hrf]; push_cast; rfl
    rw [this]; simp [Ad, Nb]
  -- |N r^k (dA − Nb)| ≤ N · bound
  have hmain : (L + 1 : ℝ) * r ^ k * |(d : ℝ) * Ad d L k - Nb|
      ≤ (L + 1 : ℝ) * (2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + r) ^ L)) := by
    have hlhs : ‖((L + 1 : ℕ) : ℂ) * (r : ℂ) ^ k * ∑ ω ∈ words L k, c ω‖
        = (L + 1 : ℝ) * r ^ k * |(d : ℝ) * Ad d L k - Nb| := by
      rw [hsumc, norm_mul, norm_mul, norm_pow, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hrpos,
        Complex.norm_natCast]
      have : ((d : ℂ) * (Ad d L k : ℂ) - (Nb : ℂ)) = (((d : ℝ) * Ad d L k - Nb : ℝ) : ℂ) := by push_cast; rfl
      rw [this, Complex.norm_real, Real.norm_eq_abs]; push_cast; ring
    rw [← hlhs, ← hext]
    calc ‖∑ j ∈ range (L + 1), (∑ ω ∈ allWords L, ((r : ℂ) * ζ ^ j) ^ ones ω * c ω) * ζ ^ (j * (L + 1 - k))‖
        ≤ ∑ j ∈ range (L + 1), ‖(∑ ω ∈ allWords L, ((r : ℂ) * ζ ^ j) ^ ones ω * c ω) * ζ ^ (j * (L + 1 - k))‖ :=
          norm_sum_le _ _
      _ ≤ ∑ _j ∈ range (L + 1), 2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + r) ^ L) := by
          apply Finset.sum_le_sum; intro j _
          rw [norm_mul, norm_pow]
          have : ‖ζ‖ = 1 := by
            have := hζnorm 0; simp at this ⊢
            simp only [ζ, Complex.norm_exp]; simp [Complex.mul_re, Complex.div_re]
          rw [this, one_pow, mul_one]; exact hbound j
      _ = (L + 1 : ℝ) * (2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + r) ^ L)) := by simp
  have hdiff : |(d : ℝ) * Ad d L k - Nb| ≤ 2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + r) ^ L) / r ^ k := by
    rw [le_div_iff₀ (by positivity)]
    have hL1 : (0:ℝ) < L + 1 := by positivity
    nlinarith [hmain, abs_nonneg ((d : ℝ) * Ad d L k - Nb), pow_pos hrpos k]
  -- (1+r)^L / r^k ≤ (L+1) Nb
  have hbin : (1 + r) ^ L / r ^ k ≤ (L + 1) * Nb := by
    have hpb := pow_self_le_binom L k hkL.le
    have hk0 : (0:ℝ) < k := by exact_mod_cast hkpos
    have hcast : ((L : ℝ)) ^ L ≤ (L + 1) * (Nb * (k : ℝ) ^ k * ((L : ℝ) - k) ^ (L - k)) := by
      have := (Nat.cast_le (α := ℝ)).mpr hpb
      push_cast [Nat.cast_sub hkL.le] at this
      simpa [Nb] using this
    have h1r : 1 + r = (L : ℝ) / (L - k) := by simp only [r]; field_simp; ring
    rw [h1r, div_pow, show r ^ k = (k : ℝ) ^ k / ((L : ℝ) - k) ^ k by simp only [r]; rw [div_pow]]
    rw [div_div_eq_mul_div, div_le_iff₀ (by positivity)]
    have hsplit : ((L : ℝ) - k) ^ L = ((L : ℝ) - k) ^ k * ((L : ℝ) - k) ^ (L - k) := by
      rw [← pow_add, Nat.add_sub_cancel' hkL.le]
    rw [hsplit]
    have hpos1 : (0:ℝ) < ((L : ℝ) - k) ^ k := pow_pos hLk k
    have hpos2 : (0:ℝ) < ((L : ℝ) - k) ^ (L - k) := pow_pos hLk _
    have hpos3 : (0:ℝ) < (k : ℝ) ^ k := pow_pos hk0 k
    rw [div_le_iff₀ (by positivity)] at *
    field_simp
    nlinarith [hcast, hpos1, hpos2, hpos3]
  -- θ^(L/2) ≤ κ0^L / κ0
  have hθpow : θ ^ (L / 2) ≤ κ0 ^ L / κ0 := by
    rw [le_div_iff₀ hκ0pos]
    calc θ ^ (L / 2) * κ0 ≤ (κ0 ^ 2) ^ (L / 2) * κ0 :=
          mul_le_mul_of_nonneg_right (pow_le_pow_left₀ hθ0 hθκ _) hκ0pos.le
      _ = κ0 ^ (2 * (L / 2) + 1) := by rw [← pow_mul, pow_succ]
      _ ≤ κ0 ^ L := pow_le_pow_of_le_one hκ0pos.le hκ0lt.le (by omega)
  have hfinal : |(Ad d L k : ℝ) - Nb / d| ≤ (2 * d / κ0) * κ0 ^ L * ((L + 1) * Nb) := by
    have hdpos : (0:ℝ) < d := by linarith
    have e1 : |(Ad d L k : ℝ) - Nb / d| = |(d : ℝ) * Ad d L k - Nb| / d := by
      rw [show (d : ℝ) * Ad d L k - Nb = d * ((Ad d L k : ℝ) - Nb / d) by field_simp, abs_mul,
        abs_of_pos hdpos]; field_simp
    rw [e1, div_le_iff₀ hdpos]
    calc |(d : ℝ) * Ad d L k - Nb| ≤ 2 * (d : ℝ) ^ 2 * (θ ^ (L / 2) * (1 + r) ^ L) / r ^ k := hdiff
      _ = 2 * (d : ℝ) ^ 2 * θ ^ (L / 2) * ((1 + r) ^ L / r ^ k) := by ring
      _ ≤ 2 * (d : ℝ) ^ 2 * (κ0 ^ L / κ0) * ((L + 1) * Nb) := by
          apply mul_le_mul (mul_le_mul_of_nonneg_left hθpow (by positivity)) hbin (by positivity) (by positivity)
      _ = (2 * d / κ0) * κ0 ^ L * ((L + 1) * Nb) * d := by field_simp
  rcases hκ L with h | h
  · calc |(Ad d L k : ℝ) - Nb / d| ≤ (2 * d / κ0) * κ0 ^ L * ((L + 1) * Nb) := hfinal
      _ ≤ κ ^ L * ((L + 1) * Nb) := mul_le_mul_of_nonneg_right h (by positivity)
      _ = (L + 1) * κ ^ L * Nb := by ring
  · calc |(Ad d L k : ℝ) - Nb / d| ≤ Nb := htriv
      _ = 1 * Nb := by ring
      _ ≤ ((L + 1) * κ ^ L) * Nb := mul_le_mul_of_nonneg_right h hNb

end

end Collatz
