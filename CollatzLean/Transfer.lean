module

/-
  Transfer to Syracuse compositions (paper v2, Corollary 4).
  A positive composition `a = (a_0, …, a_{k-1})` of `L` gives the parity word
  `ω(a) = 1 0^{a_0-1} 1 0^{a_1-1} ⋯`, and its Syracuse numerator
  `C(a) = Σ_j 3^{k-1-j} 2^{a_0+⋯+a_{j-1}}` (rStation paper 8) equals `β_{ω(a)}`.
  `ω` is a bijection onto the words of `Ω_{L,k}` that start with `1`, and rotation invariance of
  `d ∣ β` (for `d ∣ Δ`) gives `L · #{ω ∈ R : ω_0 = 1} = k · #R`. Hence
  `L · #{a : d ∣ C(a)} = k · A_d(L,k)`, and Theorem 1 transfers to compositions.
-/
public import CollatzLean.Equidistribution
public import CollatzLean.TraceLattice
public import Mathlib.Combinatorics.Enumerative.Composition

@[expose] public section

namespace Collatz

open Finset

/-! ### The Syracuse numerator of a composition and its parity word -/

/-- `C(a) = Σ_j 3^{k-1-j} 2^{S_j}`, by the recursion `C([]) = 0`, `C(a :: as) = 3^{|as|} + 2^a C(as)`. -/
def Csyr : List ℕ → ℤ
  | [] => 0
  | a :: as => 3 ^ as.length + 2 ^ a * Csyr as

/-- The closed form of rStation paper 8: `C(a) = Σ_{j<k} 3^{k-1-j} 2^{a_0+⋯+a_{j-1}}`. -/
theorem Csyr_eq_sum (a : List ℕ) :
    Csyr a = ∑ j ∈ range a.length, (3 : ℤ) ^ (a.length - 1 - j) * 2 ^ (a.take j).sum := by
  induction a with
  | nil => simp [Csyr]
  | cons x as ih =>
    rw [Csyr, ih, List.length_cons, Finset.sum_range_succ', Finset.mul_sum]
    have h0 : (3 : ℤ) ^ (as.length + 1 - 1 - 0) * 2 ^ ((x :: as).take 0).sum = 3 ^ as.length := by
      simp
    rw [h0, add_comm]
    congr 1
    refine Finset.sum_congr rfl (fun j _ => ?_)
    rw [show (x :: as).take (j + 1) = x :: as.take j from rfl, List.sum_cons, pow_add,
      show as.length + 1 - 1 - (j + 1) = as.length - 1 - j by omega]
    ring

/-- The parity word `ω(a) = 1 0^{a_0-1} 1 0^{a_1-1} ⋯` of a composition. -/
def compWord : List ℕ → List Bool
  | [] => []
  | a :: as => true :: (List.replicate (a - 1) false ++ compWord as)

lemma beta_replicate_false (n : ℕ) (w : List Bool) :
    beta (List.replicate n false ++ w) = 2 ^ n * beta w := by
  induction n with
  | zero => simp
  | succ n ih =>
    have hb : bit false = 0 := by simp [bit]
    rw [List.replicate_succ, List.cons_append, beta, ih, hb, pow_succ]
    ring

lemma ones_replicate_false (n : ℕ) (w : List Bool) :
    ones (List.replicate n false ++ w) = ones w := by
  simp [ones, List.count_append, List.count_replicate]

lemma ones_compWord (a : List ℕ) : ones (compWord a) = a.length := by
  induction a with
  | nil => simp [compWord, ones]
  | cons x as ih =>
    rw [compWord, ones_cons, ones_replicate_false, ih]
    simp [Nat.add_comm]

lemma length_compWord (a : List ℕ) (ha : ∀ x ∈ a, 0 < x) : (compWord a).length = a.sum := by
  induction a with
  | nil => simp [compWord]
  | cons x as ih =>
    have hx : 0 < x := ha x (by simp)
    have has : ∀ y ∈ as, 0 < y := fun y hy => ha y (by simp [hy])
    simp only [compWord, List.length_cons, List.length_append, List.length_replicate, ih has,
      List.sum_cons]
    omega

/-- `C(a) = β_{ω(a)}` for every positive composition. -/
theorem beta_compWord (a : List ℕ) (ha : ∀ x ∈ a, 0 < x) : beta (compWord a) = Csyr a := by
  induction a with
  | nil => simp [compWord, Csyr, beta]
  | cons x as ih =>
    have hx : 0 < x := ha x (by simp)
    have has : ∀ y ∈ as, 0 < y := fun y hy => ha y (by simp [hy])
    rw [compWord, beta, beta_replicate_false, ih has, Csyr, ones_replicate_false, ones_compWord]
    have hpow : (2 : ℤ) * 2 ^ (x - 1) = 2 ^ x := by
      rw [← pow_succ']
      congr 1
      omega
    have hb : bit true = 1 := by simp [bit]
    rw [hb, ← hpow]
    ring

lemma compWord_head (a : List ℕ) : compWord a = [] ∨ ∃ t, compWord a = true :: t := by
  cases a with
  | nil => left; rfl
  | cons x as => right; exact ⟨_, rfl⟩

/-- Leading zeros determine the split: `0^n w = 0^m w'` with `w, w'` empty or starting with `1`. -/
lemma replicate_false_append_inj (n m : ℕ) (w w' : List Bool)
    (hw : w = [] ∨ ∃ t, w = true :: t) (hw' : w' = [] ∨ ∃ t, w' = true :: t)
    (h : List.replicate n false ++ w = List.replicate m false ++ w') : n = m ∧ w = w' := by
  induction n generalizing m with
  | zero =>
    cases m with
    | zero => simpa using h
    | succ m =>
      exfalso
      rcases hw with rfl | ⟨t, rfl⟩
      · simp at h
      · simp [List.replicate_succ] at h
  | succ n ih =>
    cases m with
    | zero =>
      exfalso
      rcases hw' with rfl | ⟨t, rfl⟩
      · simp at h
      · simp [List.replicate_succ] at h
    | succ m =>
      simp only [List.replicate_succ, List.cons_append] at h
      obtain ⟨h1, h2⟩ := ih m (List.cons.inj h).2
      exact ⟨by omega, h2⟩

theorem compWord_injective (a b : List ℕ) (ha : ∀ x ∈ a, 0 < x) (hb : ∀ x ∈ b, 0 < x)
    (h : compWord a = compWord b) : a = b := by
  induction a generalizing b with
  | nil =>
    cases b with
    | nil => rfl
    | cons y bs => simp [compWord] at h
  | cons x as ih =>
    cases b with
    | nil => simp [compWord] at h
    | cons y bs =>
      have hx : 0 < x := ha x (by simp)
      have hy : 0 < y := hb y (by simp)
      simp only [compWord] at h
      obtain ⟨h1, h2⟩ := replicate_false_append_inj _ _ _ _ (compWord_head as) (compWord_head bs)
        (List.cons.inj h).2
      have hxy : x = y := by omega
      rw [hxy, ih bs (fun z hz => ha z (by simp [hz])) (fun z hz => hb z (by simp [hz])) h2]

/-- Every word `1 0^{m-1} r` (with `m ≥ 1`) is the word of a positive composition. -/
lemma exists_compWord_aux (r : List Bool) :
    ∀ m : ℕ, 0 < m → ∃ a : List ℕ, (∀ x ∈ a, 0 < x) ∧
      compWord a = true :: (List.replicate (m - 1) false ++ r) := by
  induction r with
  | nil =>
    intro m hm
    refine ⟨[m], by simpa using hm, ?_⟩
    simp [compWord]
  | cons b r ih =>
    intro m hm
    cases b with
    | false =>
      obtain ⟨a, ha, h⟩ := ih (m + 1) (by omega)
      refine ⟨a, ha, ?_⟩
      rw [h]
      have e : List.replicate (m + 1 - 1) false ++ r = List.replicate (m - 1) false ++ false :: r := by
        rw [show m + 1 - 1 = (m - 1) + 1 by omega, List.replicate_succ']
        simp
      rw [e]
    | true =>
      obtain ⟨a, ha, h⟩ := ih 1 (by omega)
      refine ⟨m :: a, ?_, ?_⟩
      · intro x hx
        simp only [List.mem_cons] at hx
        rcases hx with rfl | hx
        · exact hm
        · exact ha x hx
      · simp only [compWord]
        rw [h]
        simp

theorem exists_compWord (ω : List Bool) (h : ω[0]? = some true) :
    ∃ a : List ℕ, (∀ x ∈ a, 0 < x) ∧ compWord a = ω := by
  cases ω with
  | nil => simp at h
  | cons b r =>
    simp at h
    subst h
    obtain ⟨a, ha, hc⟩ := exists_compWord_aux r 1 (by omega)
    exact ⟨a, ha, by simpa using hc⟩

/-! ### Rotation invariance and double counting -/

lemma Delta_rotate_n (ω : List Bool) (n : ℕ) : Delta (ω.rotate n) = Delta ω := by
  simp only [Delta, List.length_rotate, ones, (List.rotate_perm ω n).count_eq]

/-- For `d ∣ Δ_ω`, the condition `d ∣ β` is invariant under every rotation. -/
lemma dvd_beta_rotate (d : ℤ) (ω : List Bool) (hd : d ∣ Delta ω) :
    ∀ n : ℕ, d ∣ beta (ω.rotate n) ↔ d ∣ beta ω := by
  intro n
  induction n with
  | zero => simp
  | succ n ih =>
    rw [← List.rotate_rotate]
    rcases hω : ω.rotate n with _ | ⟨b, w⟩
    · rw [hω] at ih
      simpa using ih
    · rw [hω] at ih
      have hdΔ : d ∣ Delta (b :: w) := by rw [← hω, Delta_rotate_n]; exact hd
      rw [show (b :: w).rotate 1 = w ++ [b] by simp, ← rotation_dvd_iff d b w hdΔ]
      exact ih

lemma ones_eq_card (ω : List Bool) :
    ones ω = ((range ω.length).filter (fun j => ω[j]? = some true)).card := by
  induction ω with
  | nil => simp [ones]
  | cons b w ih =>
    rw [ones_cons, ih, Finset.card_filter, Finset.card_filter, List.length_cons,
      Finset.sum_range_succ']
    simp only [List.getElem?_cons_succ, List.getElem?_cons_zero, Option.some.injEq]
    cases b <;> simp [add_comm]

/-- **Double counting.** For `d ∣ 2^L − 3^k`, with `R = {ω ∈ Ω_{L,k} : d ∣ β_ω}`:
  `L · #{ω ∈ R : ω_0 = 1} = k · #R`. -/
theorem double_count (d : ℤ) (L k : ℕ) (hd : d ∣ (2 : ℤ) ^ L - 3 ^ k) :
    L * ((words L k).filter (fun ω => d ∣ beta ω ∧ ω[0]? = some true)).card =
      k * ((words L k).filter (fun ω => d ∣ beta ω)).card := by
  set R := (words L k).filter (fun ω => d ∣ beta ω) with hR
  have hmemR : ∀ ω, ω ∈ R ↔ ω.length = L ∧ ones ω = k ∧ d ∣ beta ω := by
    intro ω; simp [hR, mem_words, and_assoc]
  have hrotR : ∀ ω ∈ R, ∀ n, ω.rotate n ∈ R := by
    intro ω hω n
    obtain ⟨hL, hk, hβ⟩ := (hmemR ω).1 hω
    have hΔ : d ∣ Delta ω := by simpa [Delta, hL, hk] using hd
    refine (hmemR _).2 ⟨by simp [hL], ?_, (dvd_beta_rotate d ω hΔ n).2 hβ⟩
    simp only [ones, (List.rotate_perm ω n).count_eq]
    exact hk
  -- each position carries the same number of ones
  have hpos : ∀ j ∈ range L,
      (R.filter (fun ω => ω[j]? = some true)).card = (R.filter (fun ω => ω[0]? = some true)).card := by
    intro j hj
    have hjL : j < L := Finset.mem_range.1 hj
    symm
    refine Finset.card_bij (fun ω _ => ω.rotate (L - j)) ?_ ?_ ?_
    · intro ω hω
      rw [Finset.mem_filter] at hω ⊢
      obtain ⟨hωR, h0⟩ := hω
      refine ⟨hrotR ω hωR _, ?_⟩
      have hL : ω.length = L := ((hmemR ω).1 hωR).1
      rw [List.getElem?_rotate (by omega), hL, show (j + (L - j)) % L = 0 by
        rw [show j + (L - j) = L by omega, Nat.mod_self]]
      exact h0
    · intro ω₁ _ ω₂ _ h
      exact (List.rotate_eq_rotate).1 h
    · intro ω hω
      rw [Finset.mem_filter] at hω
      obtain ⟨hωR, hj'⟩ := hω
      have hL : ω.length = L := ((hmemR ω).1 hωR).1
      refine ⟨ω.rotate j, ?_, ?_⟩
      · rw [Finset.mem_filter]
        refine ⟨hrotR ω hωR _, ?_⟩
        rw [List.getElem?_rotate (by omega), hL, Nat.zero_add, Nat.mod_eq_of_lt hjL]
        exact hj'
      · rw [List.rotate_rotate, show j + (L - j) = L by omega, ← hL, List.rotate_length]
  calc L * (words L k |>.filter (fun ω => d ∣ beta ω ∧ ω[0]? = some true)).card
      = ∑ j ∈ range L, (R.filter (fun ω => ω[0]? = some true)).card := by
        rw [Finset.sum_const, Finset.card_range, smul_eq_mul, hR, Finset.filter_filter]
    _ = ∑ j ∈ range L, (R.filter (fun ω => ω[j]? = some true)).card :=
        Finset.sum_congr rfl (fun j hj => (hpos j hj).symm)
    _ = ∑ ω ∈ R, ((range L).filter (fun j => ω[j]? = some true)).card := by
        simp only [Finset.card_filter]
        exact Finset.sum_comm
    _ = ∑ ω ∈ R, k := by
        refine Finset.sum_congr rfl (fun ω hω => ?_)
        obtain ⟨hL, hk, _⟩ := (hmemR ω).1 hω
        rw [← hL, ← ones_eq_card, hk]
    _ = k * R.card := by rw [Finset.sum_const, smul_eq_mul, mul_comm]

/-! ### Corollary 4: compositions -/

/-- Compositions of `L` with `k` parts whose Syracuse numerator is divisible by `d`. -/
noncomputable def Acomp (d L k : ℕ) : ℕ :=
  ((univ : Finset (Composition L)).filter (fun c => c.length = k ∧ (d : ℤ) ∣ Csyr c.blocks)).card

/-- Compositions of `L` with `k` parts. -/
noncomputable def Ncomp (L k : ℕ) : ℕ :=
  ((univ : Finset (Composition L)).filter (fun c => c.length = k)).card

/-- The composition side equals the words starting with `1`. -/
lemma Acomp_eq (d L k : ℕ) (hk : 1 ≤ k) :
    Acomp d L k = ((words L k).filter (fun ω => (d : ℤ) ∣ beta ω ∧ ω[0]? = some true)).card := by
  unfold Acomp
  refine Finset.card_bij (fun c _ => compWord c.blocks) ?_ ?_ ?_
  · intro c hc
    rw [Finset.mem_filter] at hc ⊢
    obtain ⟨-, hlen, hdvd⟩ := hc
    have hpos : ∀ x ∈ c.blocks, 0 < x := fun x hx => c.blocks_pos hx
    refine ⟨mem_words.2 ⟨?_, ?_⟩, ?_, ?_⟩
    · rw [length_compWord _ hpos, c.blocks_sum]
    · rw [ones_compWord]; exact hlen
    · rw [beta_compWord _ hpos]; exact hdvd
    · have hne : c.blocks ≠ [] := by
        intro h
        have : c.length = 0 := by simp [Composition.length, h]
        omega
      obtain ⟨x, xs, hx⟩ := List.exists_cons_of_ne_nil hne
      rw [hx]
      simp [compWord]
  · intro c₁ _ c₂ _ h
    exact Composition.ext (compWord_injective _ _ (fun x hx => c₁.blocks_pos hx)
      (fun x hx => c₂.blocks_pos hx) h)
  · intro ω hω
    rw [Finset.mem_filter] at hω
    obtain ⟨hw, hdvd, h0⟩ := hω
    obtain ⟨hL, hk'⟩ := mem_words.1 hw
    obtain ⟨a, ha, hc⟩ := exists_compWord ω h0
    refine ⟨⟨a, fun hx => ha _ hx, ?_⟩, ?_, ?_⟩
    · rw [← length_compWord a ha, hc, hL]
    · rw [Finset.mem_filter]
      refine ⟨Finset.mem_univ _, ?_, ?_⟩
      · show a.length = k
        rw [← ones_compWord, hc, hk']
      · show (d : ℤ) ∣ Csyr a
        rw [← beta_compWord a ha, hc]; exact hdvd
    · exact hc

/-- **Transfer identity.** For `d ∣ 2^L − 3^k` and `k ≥ 1`: `L · #{a : d ∣ C(a)} = k · A_d(L,k)`. -/
theorem transfer (d L k : ℕ) (hk : 1 ≤ k) (hd : (d : ℤ) ∣ 2 ^ L - 3 ^ k) :
    L * Acomp d L k = k * Ad d L k := by
  rw [Acomp_eq d L k hk, Ad]
  exact double_count (d : ℤ) L k hd

/-- The number of compositions: `L · N_comp(L,k) = k · binom(L,k)`, i.e. `N_comp = binom(L-1,k-1)`. -/
theorem Ncomp_mul (L k : ℕ) (hk : 1 ≤ k) : L * Ncomp L k = k * Nat.choose L k := by
  have h := transfer 1 L k hk (by simp)
  have hA : Acomp 1 L k = Ncomp L k := by
    unfold Acomp Ncomp
    congr 1
    ext c
    simp
  have hAd : Ad 1 L k = Nat.choose L k := by
    unfold Ad
    rw [Finset.filter_true_of_mem (fun ω _ => by simp), card_words]
  rw [hA, hAd] at h
  exact h

/-- **Corollary 4 (Theorem 1 for Syracuse compositions).** -/
theorem equidistribution_comp {d : ℕ} [NeZero d] (h6 : Nat.Coprime 6 d) (a b : ℝ) (ha : 0 < a)
    (hab : a < b) (hb : b < 1) :
    ∃ κ : ℝ, 0 ≤ κ ∧ κ < 1 ∧ ∀ L k : ℕ, a ≤ (k : ℝ) / L → (k : ℝ) / L ≤ b →
      (d : ℤ) ∣ 2 ^ L - 3 ^ k →
      |(Acomp d L k : ℝ) - (Ncomp L k : ℝ) / d| ≤ (L + 1) * κ ^ L * Ncomp L k := by
  obtain ⟨κ, hκ0, hκ1, hκ⟩ := equidistribution h6 a b ha hab hb
  refine ⟨κ, hκ0, hκ1, fun L k hla hlb hd => ?_⟩
  have hLpos : (0 : ℝ) < L := by
    rcases Nat.eq_zero_or_pos L with hL | hL
    · subst hL; simp at hla; linarith
    · exact_mod_cast hL
  have hkpos : 1 ≤ k := by
    rcases Nat.eq_zero_or_pos k with hk | hk
    · subst hk; simp at hla; linarith
    · exact hk
  have hT : (L : ℝ) * Acomp d L k = k * Ad d L k := by exact_mod_cast transfer d L k hkpos hd
  have hN : (L : ℝ) * Ncomp L k = k * Nat.choose L k := by exact_mod_cast Ncomp_mul L k hkpos
  have hmain := hκ L k hla hlb hd
  have hk0 : (0 : ℝ) ≤ k := by positivity
  have e1 : (L : ℝ) * ((Acomp d L k : ℝ) - (Ncomp L k : ℝ) / d) =
      k * ((Ad d L k : ℝ) - (Nat.choose L k : ℝ) / d) := by
    rw [mul_sub, mul_sub, hT, ← mul_div_assoc, ← mul_div_assoc, hN]
  have key : (L : ℝ) * |(Acomp d L k : ℝ) - (Ncomp L k : ℝ) / d| =
      k * |(Ad d L k : ℝ) - (Nat.choose L k : ℝ) / d| := by
    calc (L : ℝ) * |(Acomp d L k : ℝ) - (Ncomp L k : ℝ) / d|
        = |(L : ℝ) * ((Acomp d L k : ℝ) - (Ncomp L k : ℝ) / d)| := by
          rw [abs_mul, abs_of_pos hLpos]
      _ = |(k : ℝ) * ((Ad d L k : ℝ) - (Nat.choose L k : ℝ) / d)| := by rw [e1]
      _ = k * |(Ad d L k : ℝ) - (Nat.choose L k : ℝ) / d| := by rw [abs_mul, abs_of_nonneg hk0]
  have hbound : (L : ℝ) * |(Acomp d L k : ℝ) - (Ncomp L k : ℝ) / d| ≤
      (L : ℝ) * ((L + 1) * κ ^ L * Ncomp L k) := by
    rw [key]
    calc (k : ℝ) * |(Ad d L k : ℝ) - (Nat.choose L k : ℝ) / d|
        ≤ k * ((L + 1) * κ ^ L * Nat.choose L k) := mul_le_mul_of_nonneg_left hmain hk0
      _ = (L + 1) * κ ^ L * (k * Nat.choose L k) := by ring
      _ = (L + 1) * κ ^ L * (L * Ncomp L k) := by rw [hN]
      _ = (L : ℝ) * ((L + 1) * κ ^ L * Ncomp L k) := by ring
  exact le_of_mul_le_mul_left hbound hLpos

end Collatz
