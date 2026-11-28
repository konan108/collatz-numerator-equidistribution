module

/-
  Collatz v20 -- Lean formalisation, stage 5b.
  Paper: Theorem 3.2, second statement (primitive sequences).
  Proof (elementary, a variant of the paper's): the non-primitive words of Ω_{L,k} are repetitions u^m
  with m ≥ 2, m ∣ L, m ∣ k, u ∈ Ω_{L/m,k/m}; their number P satisfies P ≤ L·√((L+1)·C(L,k)), because
  C(e,j)^m · k^k (L−k)^{L−k} ≤ L^L for L = me, k = mj, and L^L ≤ (L+1)·C(L,k)·k^k(L−k)^{L−k}.
  Moreover C(L,k) ≥ (L/k)^k/(L+1) ≥ c^L/(L+1) with c = (1/b)^a > 1 when a ≤ k/L ≤ b.
-/
public import CollatzLean.Equidistribution
public import CollatzLean.TraceLattice
public import Mathlib.Analysis.SpecialFunctions.Pow.Real

@[expose] public section

namespace Collatz

open Finset

/-! ### Counting non-primitive words -/

open Classical in
/-- Number of primitive words in `Ω_{L,k}`. -/
noncomputable def Nprim (L k : ℕ) : ℕ := ((words L k).filter (fun ω => Primitive ω)).card

open Classical in
/-- `A^prim_d(L,k)`: primitive words in `Ω_{L,k}` with `d ∣ β_ω`. -/
noncomputable def Aprim (d L k : ℕ) : ℕ :=
  ((words L k).filter (fun ω => Primitive ω ∧ (d : ℤ) ∣ beta ω)).card

open Classical in
/-- Number of non-primitive words in `Ω_{L,k}`. -/
noncomputable def Pcount (L k : ℕ) : ℕ := ((words L k).filter (fun ω => ¬ Primitive ω)).card

/-- The admissible repetition exponents. -/
def repExps (L k : ℕ) : Finset ℕ := L.divisors.filter (fun m => 2 ≤ m ∧ m ∣ k)

open Classical in
lemma nonprim_subset (L k : ℕ) (hL : 0 < L) :
    (words L k).filter (fun ω => ¬ Primitive ω) ⊆
      (repExps L k).biUnion (fun m => (words (L / m) (k / m)).image (fun u => (List.replicate m u).flatten)) := by
  intro ω hω
  rw [mem_filter] at hω
  obtain ⟨hω1, hnp⟩ := hω
  obtain ⟨hlen, hk⟩ := mem_words.1 hω1
  unfold Primitive at hnp
  obtain ⟨u, m, hm, rfl⟩ := not_not.mp hnp
  rw [length_flatten_replicate] at hlen
  rw [ones_flatten_replicate] at hk
  have hm0 : 0 < m := by omega
  rw [mem_biUnion]
  refine ⟨m, ?_, ?_⟩
  · simp only [repExps, mem_filter, Nat.mem_divisors]
    exact ⟨⟨⟨u.length, hlen.symm⟩, by omega⟩, by omega, ⟨ones u, hk.symm⟩⟩
  · rw [mem_image]
    refine ⟨u, mem_words.2 ⟨?_, ?_⟩, rfl⟩
    · rw [← hlen, Nat.mul_div_cancel_left _ hm0]
    · rw [← hk, Nat.mul_div_cancel_left _ hm0]

lemma Pcount_le (L k : ℕ) (hL : 0 < L) :
    Pcount L k ≤ ∑ m ∈ repExps L k, Nat.choose (L / m) (k / m) := by
  classical
  unfold Pcount
  calc _ ≤ ((repExps L k).biUnion
          (fun m => (words (L / m) (k / m)).image (fun u => (List.replicate m u).flatten))).card :=
        card_le_card (nonprim_subset L k hL)
    _ ≤ ∑ m ∈ repExps L k, ((words (L / m) (k / m)).image (fun u => (List.replicate m u).flatten)).card :=
        card_biUnion_le
    _ ≤ ∑ m ∈ repExps L k, (words (L / m) (k / m)).card := sum_le_sum (fun _ _ => card_image_le)
    _ = _ := by simp [card_words]

lemma card_repExps_le (L k : ℕ) : (repExps L k).card ≤ L := by
  calc (repExps L k).card ≤ L.divisors.card := card_filter_le _ _
    _ ≤ L := Nat.card_divisors_le_self L

/-! ### Binomial estimates -/

/-- The single binomial term is at most the whole sum: `C(e,j) j^j (e−j)^{e−j} ≤ e^e`. -/
lemma binom_term_le (e j : ℕ) (hj : j ≤ e) : Nat.choose e j * j ^ j * (e - j) ^ (e - j) ≤ e ^ e := by
  have hsum := add_pow j (e - j) e
  rw [show j + (e - j) = e by omega] at hsum
  rw [hsum]
  have := Finset.single_le_sum (f := fun i => j ^ i * (e - j) ^ (e - i) * Nat.choose e i)
    (fun _ _ => Nat.zero_le _) (Finset.mem_range.2 (show j < e + 1 by omega))
  calc Nat.choose e j * j ^ j * (e - j) ^ (e - j) = j ^ j * (e - j) ^ (e - j) * Nat.choose e j := by ring
    _ ≤ _ := this

/-- For `L = m e`, `k = m j`: `C(e,j)^m · k^k (L−k)^{L−k} ≤ L^L`. -/
lemma choose_pow_bound (e j m : ℕ) (hj : j ≤ e) :
    Nat.choose e j ^ m * ((m * j) ^ (m * j) * (m * e - m * j) ^ (m * e - m * j)) ≤ (m * e) ^ (m * e) := by
  set r := e - j with hr
  have he : e = j + r := by omega
  have hsub : m * e - m * j = m * r := by rw [he, mul_add]; omega
  rw [hsub]
  have h1 := binom_term_le e j hj
  rw [← hr] at h1
  have h2 : (Nat.choose e j * j ^ j * r ^ r) ^ m ≤ (e ^ e) ^ m := Nat.pow_le_pow_left h1 m
  have hj' : (m * j) ^ (m * j) = (m ^ j * j ^ j) ^ m := by
    rw [mul_comm m j, pow_mul, ← mul_pow, mul_comm j m]
  have hr' : (m * r) ^ (m * r) = (m ^ r * r ^ r) ^ m := by
    rw [mul_comm m r, pow_mul, ← mul_pow, mul_comm r m]
  have he' : (m * e) ^ (m * e) = (m ^ e * e ^ e) ^ m := by
    rw [mul_comm m e, pow_mul, ← mul_pow, mul_comm e m]
  rw [hj', hr', he', mul_pow (m ^ e), ← mul_pow, ← mul_pow]
  have hme : m ^ e = m ^ j * m ^ r := by rw [he, pow_add]
  calc (Nat.choose e j * (m ^ j * j ^ j * (m ^ r * r ^ r))) ^ m
      = (m ^ e) ^ m * (Nat.choose e j * j ^ j * r ^ r) ^ m := by rw [hme, ← mul_pow]; ring
    _ ≤ (m ^ e) ^ m * (e ^ e) ^ m := Nat.mul_le_mul_left _ h2

/-- Each repetition term: `C(L/m,k/m)^2 · k^k (L−k)^{L−k} ≤ L^L`. -/
lemma rep_term_bound (L k m : ℕ) (hm : m ∈ repExps L k) (hk : k ≤ L) :
    Nat.choose (L / m) (k / m) ^ 2 * (k ^ k * (L - k) ^ (L - k)) ≤ L ^ L := by
  simp only [repExps, mem_filter, Nat.mem_divisors] at hm
  obtain ⟨⟨hmL, _⟩, hm2, hmk⟩ := hm
  obtain ⟨e, rfl⟩ := hmL
  obtain ⟨j, rfl⟩ := hmk
  have hm0 : 0 < m := by omega
  rw [Nat.mul_div_cancel_left _ hm0, Nat.mul_div_cancel_left _ hm0]
  have hje : j ≤ e := Nat.le_of_mul_le_mul_left hk hm0
  have hb := choose_pow_bound e j m hje
  have hpow : Nat.choose e j ^ 2 ≤ Nat.choose e j ^ m := by
    rcases Nat.eq_zero_or_pos (Nat.choose e j) with h0 | hpos
    · rw [h0, zero_pow (by norm_num)]; exact Nat.zero_le _
    · exact Nat.pow_le_pow_right hpos hm2
  calc _ ≤ Nat.choose e j ^ m * ((m * j) ^ (m * j) * (m * e - m * j) ^ (m * e - m * j)) :=
        Nat.mul_le_mul_right _ hpow
    _ ≤ _ := hb

lemma Y_pos (L k : ℕ) : 0 < k ^ k * (L - k) ^ (L - k) := by
  apply Nat.mul_pos
  · rcases Nat.eq_zero_or_pos k with h | h
    · rw [h]; simp
    · exact Nat.pow_pos h
  · rcases Nat.eq_zero_or_pos (L - k) with h | h
    · rw [h]; simp
    · exact Nat.pow_pos h

lemma rep_sq_le (L k m : ℕ) (hm : m ∈ repExps L k) (hk : k ≤ L) :
    Nat.choose (L / m) (k / m) ^ 2 ≤ (L + 1) * Nat.choose L k := by
  have h1 := rep_term_bound L k m hm hk
  have h2 := pow_self_le_binom L k hk
  have : Nat.choose (L / m) (k / m) ^ 2 * (k ^ k * (L - k) ^ (L - k))
      ≤ ((L + 1) * Nat.choose L k) * (k ^ k * (L - k) ^ (L - k)) := by
    calc _ ≤ L ^ L := h1
      _ ≤ (L + 1) * (Nat.choose L k * k ^ k * (L - k) ^ (L - k)) := h2
      _ = _ := by ring
  exact Nat.le_of_mul_le_mul_right this (Y_pos L k)

lemma Pcount_real_le (L k : ℕ) (hL : 0 < L) (hk : k ≤ L) :
    (Pcount L k : ℝ) ≤ L * Real.sqrt ((L + 1) * Nat.choose L k) := by
  have h1 : (Pcount L k : ℝ) ≤ ∑ m ∈ repExps L k, (Nat.choose (L / m) (k / m) : ℝ) := by
    exact_mod_cast Pcount_le L k hL
  have h2 : ∀ m ∈ repExps L k, (Nat.choose (L / m) (k / m) : ℝ) ≤ Real.sqrt ((L + 1) * Nat.choose L k) := by
    intro m hm
    rw [← Real.sqrt_sq (Nat.cast_nonneg (Nat.choose (L / m) (k / m)))]
    apply Real.sqrt_le_sqrt
    have := rep_sq_le L k m hm hk
    exact_mod_cast this
  calc (Pcount L k : ℝ) ≤ ∑ m ∈ repExps L k, (Nat.choose (L / m) (k / m) : ℝ) := h1
    _ ≤ ∑ _m ∈ repExps L k, Real.sqrt ((L + 1) * Nat.choose L k) := sum_le_sum h2
    _ = (repExps L k).card * Real.sqrt ((L + 1) * Nat.choose L k) := by rw [sum_const, nsmul_eq_mul]
    _ ≤ L * Real.sqrt ((L + 1) * Nat.choose L k) := by
        apply mul_le_mul_of_nonneg_right _ (Real.sqrt_nonneg _)
        exact_mod_cast card_repExps_le L k

/-- `(L/k)^k ≤ (L+1) C(L,k)` for `0 < k < L`. -/
lemma choose_lower (L k : ℕ) (hkL : k < L) :
    ((L : ℝ) / k) ^ k ≤ (L + 1) * Nat.choose L k := by
  have h2 := pow_self_le_binom L k hkL.le
  have h3 : L ^ k * (L - k) ^ (L - k) ≤ L ^ L := by
    calc L ^ k * (L - k) ^ (L - k) ≤ L ^ k * L ^ (L - k) :=
          Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (Nat.sub_le L k) _)
      _ = L ^ L := by rw [← pow_add, Nat.add_sub_cancel' hkL.le]
  have hpos : 0 < (L - k) ^ (L - k) := Nat.pow_pos (by omega)
  have h4 : L ^ k ≤ (L + 1) * Nat.choose L k * k ^ k := by
    have : L ^ k * (L - k) ^ (L - k) ≤ ((L + 1) * Nat.choose L k * k ^ k) * (L - k) ^ (L - k) := by
      calc _ ≤ L ^ L := h3
        _ ≤ (L + 1) * (Nat.choose L k * k ^ k * (L - k) ^ (L - k)) := h2
        _ = _ := by ring
    exact Nat.le_of_mul_le_mul_right this hpos
  rcases Nat.eq_zero_or_pos k with h0 | hk0
  · subst h0; simp
  have hkpos : (0 : ℝ) < (k : ℝ) ^ k := by positivity
  rw [div_pow, div_le_iff₀ hkpos]
  exact_mod_cast h4

/-- Exponential growth: with `c = (1/b)^a > 1`, `c^L ≤ (L/k)^k` whenever `a ≤ k/L ≤ b`. -/
lemma growth (a b : ℝ) (ha : 0 < a) (hab : a < b) (hb : b < 1) (L k : ℕ) (hk0 : 0 < k)
    (hka : a ≤ (k : ℝ) / L) (hkb : (k : ℝ) / L ≤ b) (hL : 0 < L) :
    ((1 / b) ^ a) ^ L ≤ ((L : ℝ) / k) ^ k := by
  have hb0 : 0 < b := by linarith
  have hLr : (0 : ℝ) < L := by exact_mod_cast hL
  have hkr : (0 : ℝ) < k := by exact_mod_cast hk0
  have h1b : 1 ≤ 1 / b := by rw [le_div_iff₀ hb0]; linarith
  have hLk : 1 / b ≤ (L : ℝ) / k := by
    rw [div_le_div_iff₀ hb0 hkr]
    rw [div_le_iff₀ hLr] at hkb; linarith
  have hakL : a * L ≤ k := by rw [le_div_iff₀ hLr] at hka; linarith
  calc ((1 / b) ^ a) ^ L = (1 / b) ^ (a * L) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul (by positivity)]
    _ ≤ (1 / b) ^ (k : ℝ) := Real.rpow_le_rpow_of_exponent_le h1b hakL
    _ = (1 / b) ^ k := Real.rpow_natCast _ _
    _ ≤ ((L : ℝ) / k) ^ k := pow_le_pow_left₀ (by positivity) hLk k

lemma bdd_mul_pow (t : ℝ) (h0 : 0 ≤ t) (h1 : t < 1) : ∃ C : ℝ, 0 ≤ C ∧ ∀ L : ℕ, (L : ℝ) * t ^ L ≤ C := by
  have hlim := tendsto_self_mul_const_pow_of_lt_one h0 h1
  obtain ⟨N0, hN0⟩ := Filter.eventually_atTop.mp (hlim.eventually (gt_mem_nhds (show (0:ℝ) < 1 by norm_num)))
  refine ⟨1 + ∑ i ∈ range N0, (i : ℝ) * t ^ i, by positivity, ?_⟩
  intro L
  rcases le_or_gt N0 L with h | h
  · have := (hN0 L h).le
    have : (0:ℝ) ≤ ∑ i ∈ range N0, (i : ℝ) * t ^ i := by positivity
    linarith
  · have := Finset.single_le_sum (f := fun i : ℕ => (i : ℝ) * t ^ i) (fun i _ => by positivity)
      (Finset.mem_range.2 h)
    linarith

section Main

variable {d : ℕ} [NeZero d]

open Classical in
lemma N_split (L k : ℕ) : (Nat.choose L k : ℝ) = Nprim L k + Pcount L k := by
  have := Finset.card_filter_add_card_filter_not (s := words L k) (fun ω => Primitive ω)
  rw [card_words] at this
  unfold Nprim Pcount
  exact_mod_cast this.symm

omit [NeZero d] in
open Classical in
lemma A_split (L k : ℕ) :
    (Aprim d L k : ℝ) ≤ Ad d L k ∧ (Ad d L k : ℝ) ≤ Aprim d L k + Pcount L k := by
  set S := (words L k).filter (fun ω => (d : ℤ) ∣ beta ω)
  have hsplit := Finset.card_filter_add_card_filter_not (s := S) (fun ω => Primitive ω)
  have h1 : (S.filter (fun ω => Primitive ω)).card = Aprim d L k := by
    unfold Aprim; congr 1; ext ω; simp only [S, mem_filter]; tauto
  have h2 : (S.filter (fun ω => ¬ Primitive ω)).card ≤ Pcount L k := by
    unfold Pcount; apply card_le_card
    intro ω; simp only [S, mem_filter]; tauto
  have h3 : S.card = Ad d L k := rfl
  constructor
  · have : Aprim d L k ≤ Ad d L k := by omega
    exact_mod_cast this
  · have : Ad d L k ≤ Aprim d L k + Pcount L k := by omega
    exact_mod_cast this

omit [NeZero d] in
open Classical in
lemma Aprim_le (L k : ℕ) : Aprim d L k ≤ Nprim L k := by
  unfold Aprim Nprim; apply card_le_card; intro ω; simp only [mem_filter]; tauto

/-- **Theorem 3.2 (second statement): primitive sequences.** Same hypotheses as `equidistribution`;
  the same bound holds with `C(L,k)` replaced by the number of primitive words and `A_d(L,k)` by the
  number of primitive words with `d ∣ β_ω`. -/
theorem equidistribution_prim (h6 : Nat.Coprime 6 d) (a b : ℝ) (ha : 0 < a) (hab : a < b) (hb : b < 1) :
    ∃ κ : ℝ, 0 ≤ κ ∧ κ < 1 ∧ ∀ L k : ℕ, a ≤ (k : ℝ) / L → (k : ℝ) / L ≤ b →
      (d : ℤ) ∣ 2 ^ L - 3 ^ k →
      |(Aprim d L k : ℝ) - (Nprim L k : ℝ) / d| ≤ (L + 1) * κ ^ L * Nprim L k := by
  obtain ⟨κ, hκ0, hκ1, hκ⟩ := equidistribution h6 a b ha hab hb
  have hb0 : 0 < b := by linarith
  set c : ℝ := (1 / b) ^ a with hcdef
  have hc1 : 1 < c := Real.one_lt_rpow (by rw [lt_div_iff₀ hb0]; linarith) ha
  set u : ℝ := Real.sqrt c with hudef
  have hu1 : 1 < u := by rw [hudef, show (1:ℝ) = Real.sqrt 1 by simp]; exact Real.sqrt_lt_sqrt (by norm_num) hc1
  have hu0 : 0 < u := by linarith
  have huc : u * u = c := Real.mul_self_sqrt (by linarith)
  set t : ℝ := (Real.sqrt u)⁻¹ with htdef
  have hsu0 : 0 < Real.sqrt u := Real.sqrt_pos.2 hu0
  have hsu1 : 1 < Real.sqrt u := by rw [show (1:ℝ) = Real.sqrt 1 by simp]; exact Real.sqrt_lt_sqrt (by norm_num) hu1
  have ht0 : 0 ≤ t := by positivity
  have ht1 : t < 1 := inv_lt_one_of_one_lt₀ hsu1
  have htt : t * t = u⁻¹ := by rw [htdef, ← mul_inv, Real.mul_self_sqrt hu0.le]
  obtain ⟨C1, hC10, hC1⟩ := bdd_mul_pow t ht0 ht1
  set κ0 := max κ t
  have hκ00 : 0 ≤ κ0 := le_max_of_le_left hκ0
  have hκ01 : κ0 < 1 := max_lt hκ1 ht1
  obtain ⟨κ', hκ'0, hκ'1, hκ'⟩ := absorb (2 + 2 * C1) κ0 hκ00 hκ01
  refine ⟨κ', hκ'0, hκ'1, ?_⟩
  intro L k hka hkb hdvd
  have hd : (1 : ℝ) ≤ d := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr (NeZero.ne d)
  have hd0 : (0 : ℝ) < d := by linarith
  set Np : ℝ := (Nprim L k : ℝ) with hNpdef
  set Ap : ℝ := (Aprim d L k : ℝ)
  have hNp0 : 0 ≤ Np := Nat.cast_nonneg _
  have hAp0 : 0 ≤ Ap := Nat.cast_nonneg _
  -- trivial bound
  have htriv : |Ap - Np / d| ≤ Np := by
    have hApNp : Ap ≤ Np := by
      show (Aprim d L k : ℝ) ≤ (Nprim L k : ℝ); exact_mod_cast Aprim_le (d := d) L k
    have : Np / d ≤ Np := div_le_self hNp0 hd
    have : 0 ≤ Np / d := div_nonneg hNp0 hd0.le
    rw [abs_le]; constructor <;> linarith
  have htriv' : 1 ≤ (L + 1) * κ' ^ L → |Ap - Np / d| ≤ (L + 1) * κ' ^ L * Np := by
    intro h1
    calc |Ap - Np / d| ≤ Np := htriv
      _ = 1 * Np := (one_mul _).symm
      _ ≤ (L + 1) * κ' ^ L * Np := mul_le_mul_of_nonneg_right h1 hNp0
  -- ranges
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
  set N : ℝ := (Nat.choose L k : ℝ) with hNdef
  set P : ℝ := (Pcount L k : ℝ) with hPdef
  set A : ℝ := (Ad d L k : ℝ)
  have hN0 : 0 ≤ N := Nat.cast_nonneg _
  have hP0 : 0 ≤ P := Nat.cast_nonneg _
  have hNsplit : N = Np + P := N_split L k
  obtain ⟨hAA1, hAA2⟩ := A_split (d := d) L k
  have hmain := hκ L k hka hkb hdvd
  have hLr : (0 : ℝ) ≤ L := Nat.cast_nonneg _
  -- size of N
  set X : ℝ := (L + 1) * N with hXdef
  have hcX : c ^ L ≤ X := le_trans (growth a b ha hab hb L k hkpos hka hkb hL0) (choose_lower L k hkL)
  have huX : u ^ L ≤ Real.sqrt X := by
    rw [← Real.sqrt_sq (by positivity : (0:ℝ) ≤ u ^ L)]
    apply Real.sqrt_le_sqrt
    rw [← pow_mul, mul_comm, pow_mul, sq, huc]; exact hcX
  have hX0 : 0 ≤ X := by positivity
  have hsqX : Real.sqrt X ≤ X * (u⁻¹) ^ L := by
    have hupos : 0 < u ^ L := pow_pos hu0 L
    rw [inv_pow, ← div_eq_mul_inv, le_div_iff₀ hupos]
    calc Real.sqrt X * u ^ L ≤ Real.sqrt X * Real.sqrt X := mul_le_mul_of_nonneg_left huX (Real.sqrt_nonneg _)
      _ = X := Real.mul_self_sqrt hX0
  -- P ≤ ε N
  set ε : ℝ := L * (L + 1) * (u⁻¹) ^ L with hεdef
  have hPε : P ≤ ε * N := by
    calc P ≤ L * Real.sqrt X := Pcount_real_le L k hL0 hkL.le
      _ ≤ L * (X * (u⁻¹) ^ L) := mul_le_mul_of_nonneg_left hsqX hLr
      _ = ε * N := by rw [hXdef, hεdef]; ring
  have hut : (u⁻¹) ^ L = t ^ L * t ^ L := by rw [← htt, mul_pow]
  have hLt : (L : ℝ) * t ^ L ≤ C1 := hC1 L
  have htL0 : 0 ≤ t ^ L := pow_nonneg ht0 L
  have hεle : ε ≤ (L + 1) * (C1 * κ0 ^ L) := by
    have h1 : ε = (L + 1) * ((L * t ^ L) * t ^ L) := by rw [hεdef, hut]; ring
    rw [h1]
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    calc (L * t ^ L) * t ^ L ≤ C1 * t ^ L := mul_le_mul_of_nonneg_right hLt htL0
      _ ≤ C1 * κ0 ^ L := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ ht0 (le_max_right _ _) L) hC10
  have hκle : κ ^ L ≤ κ0 ^ L := pow_le_pow_left₀ hκ0 (le_max_left _ _) L
  -- combined error bound in terms of N
  have herr : |Ap - Np / d| ≤ (L + 1) * κ ^ L * N + P := by
    have hNd : Np / d = N / d - P / d := by rw [hNsplit]; ring
    have hPd : P / d ≤ P := div_le_self hP0 hd
    have hPd0 : 0 ≤ P / d := div_nonneg hP0 hd0.le
    rw [abs_le] at hmain ⊢
    obtain ⟨hm1, hm2⟩ := hmain
    constructor <;> rw [hNd] <;> linarith
  rcases hκ' L with hA | hB
  · by_cases hεs : ε ≤ 1 / 2
    · have hN2 : N ≤ 2 * Np := by nlinarith
      calc |Ap - Np / d| ≤ (L + 1) * κ ^ L * N + P := herr
        _ ≤ (L + 1) * κ0 ^ L * N + (L + 1) * (C1 * κ0 ^ L) * N := by
            have : P ≤ (L + 1) * (C1 * κ0 ^ L) * N :=
              le_trans hPε (mul_le_mul_of_nonneg_right hεle hN0)
            have : (L + 1) * κ ^ L * N ≤ (L + 1) * κ0 ^ L * N := by
              apply mul_le_mul_of_nonneg_right _ hN0
              exact mul_le_mul_of_nonneg_left hκle (by positivity)
            linarith
        _ = (L + 1) * ((1 + C1) * κ0 ^ L) * N := by ring
        _ ≤ (L + 1) * ((1 + C1) * κ0 ^ L) * (2 * Np) :=
            mul_le_mul_of_nonneg_left hN2 (by positivity)
        _ = (L + 1) * ((2 + 2 * C1) * κ0 ^ L) * Np := by ring
        _ ≤ (L + 1) * κ' ^ L * Np := by
            apply mul_le_mul_of_nonneg_right _ hNp0
            exact mul_le_mul_of_nonneg_left hA (by positivity)
    · apply htriv'
      replace hεs := lt_of_not_ge hεs
      have h2 : (L + 1) * ((2 + 2 * C1) * κ0 ^ L) ≤ (L + 1) * κ' ^ L :=
        mul_le_mul_of_nonneg_left hA (by positivity)
      have h3 : 0 ≤ (L + 1) * κ0 ^ L := by positivity
      have h4 : (L + 1) * ((2 + 2 * C1) * κ0 ^ L) = 2 * ((L + 1) * (C1 * κ0 ^ L)) + 2 * ((L + 1) * κ0 ^ L) := by
        ring
      linarith
  · exact htriv' hB

end Main

end Collatz
