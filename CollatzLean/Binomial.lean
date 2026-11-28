module

/-
  Collatz v19.5 -- Lean formalisation, stage 4a (auxiliary).
  The largest term of the binomial expansion of L^L = (k + (L-k))^L sits at j = k:
  L^L ≤ (L+1) · C(L,k) · k^k · (L-k)^(L-k).
  Also: the number of words of length L with k ones is C(L,k).
-/
public import Mathlib.Data.Nat.Choose.Sum
public import CollatzLean.ReturnFormula

@[expose] public section

namespace Collatz

/-- term j of the expansion of `(k + (L-k))^L` -/
def bterm (L k j : ℕ) : ℕ := Nat.choose L j * k ^ j * (L - k) ^ (L - j)

lemma bterm_succ_mul (L k j : ℕ) (hj : j < L) :
    bterm L k (j + 1) * ((j + 1) * (L - k)) = bterm L k j * ((L - j) * k) := by
  unfold bterm
  have h1 : Nat.choose L (j + 1) * (j + 1) = Nat.choose L j * (L - j) := Nat.choose_succ_right_eq L j
  have h2 : L - j = (L - (j + 1)) + 1 := by omega
  rw [h2, pow_succ, pow_succ]
  calc Nat.choose L (j + 1) * (k ^ j * k) * (L - k) ^ (L - (j + 1)) * ((j + 1) * (L - k))
      = (Nat.choose L (j + 1) * (j + 1)) * k ^ j * (L - k) ^ (L - (j + 1)) * (L - k) * k := by ring
    _ = (Nat.choose L j * (L - (j + 1) + 1)) * k ^ j * (L - k) ^ (L - (j + 1)) * (L - k) * k := by
        rw [h1, h2]
    _ = _ := by ring

/-- Increasing up to `k`. -/
lemma bterm_le_succ (L k j : ℕ) (hk : k ≤ L) (hj : j + 1 ≤ k) : bterm L k j ≤ bterm L k (j + 1) := by
  rcases Nat.eq_zero_or_pos (bterm L k j) with h0 | hpos
  · rw [h0]; exact Nat.zero_le _
  have hjL : j < L := by omega
  have key := bterm_succ_mul L k j hjL
  -- (L - j) * k ≥ (j+1) * (L-k)
  have hineq : (j + 1) * (L - k) ≤ (L - j) * k := by
    have h1 : j ≤ L := by omega
    zify [hk, h1]
    have : (0:ℤ) ≤ (L:ℤ) * ((k:ℤ) - j - 1) := mul_nonneg (by positivity) (by omega)
    nlinarith
  by_contra hlt
  replace hlt := not_le.mp hlt
  have : bterm L k (j + 1) * ((j + 1) * (L - k)) < bterm L k j * ((L - j) * k) := by
    rcases Nat.eq_zero_or_pos ((j + 1) * (L - k)) with hz | hz
    · rw [hz, mul_zero]
      apply Nat.mul_pos hpos
      have : 0 < L - j := by omega
      have : 0 < k := by omega
      positivity
    · calc bterm L k (j + 1) * ((j + 1) * (L - k)) < bterm L k j * ((j + 1) * (L - k)) :=
            Nat.mul_lt_mul_of_pos_right hlt hz
        _ ≤ bterm L k j * ((L - j) * k) := Nat.mul_le_mul_left _ hineq
  omega

/-- Decreasing from `k` on. -/
lemma bterm_succ_le (L k j : ℕ) (hk : k ≤ L) (hj : k ≤ j) (hjL : j < L) :
    bterm L k (j + 1) ≤ bterm L k j := by
  have key := bterm_succ_mul L k j hjL
  have hineq : (L - j) * k ≤ (j + 1) * (L - k) := by
    zify [hk, hjL.le]
    nlinarith
  rcases Nat.eq_zero_or_pos ((j + 1) * (L - k)) with hz | hz
  · -- then L = k, and bterm L k (j+1) contains (L-k)^(L-j-1) with L-j-1 ≥ 0; use key
    have hLk : L - k = 0 := by
      rcases Nat.mul_eq_zero.mp hz with h | h <;> omega
    unfold bterm
    rw [hLk, zero_pow (by omega)]; simp
  · by_contra hlt; replace hlt := not_le.mp hlt
    have : bterm L k j * ((L - j) * k) < bterm L k (j + 1) * ((j + 1) * (L - k)) :=
      calc bterm L k j * ((L - j) * k) ≤ bterm L k j * ((j + 1) * (L - k)) := Nat.mul_le_mul_left _ hineq
        _ < bterm L k (j + 1) * ((j + 1) * (L - k)) := Nat.mul_lt_mul_of_pos_right hlt hz
    omega

lemma bterm_le_mode (L k : ℕ) (hk : k ≤ L) : ∀ j ≤ L, bterm L k j ≤ bterm L k k := by
  -- below k
  have below : ∀ i, i ≤ k → bterm L k (k - i) ≤ bterm L k k := by
    intro i
    induction i with
    | zero => intro _; simp
    | succ i ih =>
      intro hi
      have h1 := bterm_le_succ L k (k - (i + 1)) hk (by omega)
      have : k - (i + 1) + 1 = k - i := by omega
      rw [this] at h1
      exact h1.trans (ih (by omega))
  have above : ∀ i, k + i ≤ L → bterm L k (k + i) ≤ bterm L k k := by
    intro i
    induction i with
    | zero => intro _; simp
    | succ i ih =>
      intro hi
      have h1 := bterm_succ_le L k (k + i) hk (by omega) (by omega)
      rw [show k + (i + 1) = k + i + 1 by ring]
      exact h1.trans (ih (by omega))
  intro j hj
  rcases le_or_gt j k with h | h
  · have := below (k - j) (by omega); rwa [show k - (k - j) = j by omega] at this
  · have := above (j - k) (by omega); rwa [show k + (j - k) = j by omega] at this

/-- **Binomial bound.** `L^L ≤ (L+1) · C(L,k) · k^k · (L-k)^(L-k)` for `k ≤ L`. -/
theorem pow_self_le_binom (L k : ℕ) (hk : k ≤ L) :
    L ^ L ≤ (L + 1) * (Nat.choose L k * k ^ k * (L - k) ^ (L - k)) := by
  have hsum : L ^ L = ∑ j ∈ Finset.range (L + 1), bterm L k j := by
    have := add_pow k (L - k) L
    rw [show k + (L - k) = L by omega] at this
    rw [this]
    apply Finset.sum_congr rfl
    intro j _
    unfold bterm; simp only [Nat.cast_id]; ring
  rw [hsum]
  calc ∑ j ∈ Finset.range (L + 1), bterm L k j ≤ ∑ _j ∈ Finset.range (L + 1), bterm L k k :=
        Finset.sum_le_sum (fun j hj => bterm_le_mode L k hk j (by simp at hj; omega))
    _ = (L + 1) * bterm L k k := by simp
    _ = _ := by unfold bterm; ring

/-! ### Number of words -/

/-- All words of length `L`. -/
def allWords (L : ℕ) : Finset (List Bool) := (Finset.univ : Finset (Fin L → Bool)).image List.ofFn

lemma mem_allWords {L : ℕ} {ω : List Bool} : ω ∈ allWords L ↔ ω.length = L := by
  unfold allWords
  simp only [Finset.mem_image, Finset.mem_univ, true_and]
  constructor
  · rintro ⟨f, rfl⟩; exact List.length_ofFn
  · intro hL
    refine ⟨fun i => ω.get (i.cast hL.symm), ?_⟩
    subst hL; exact List.ofFn_get ω

lemma words_eq_filter (L k : ℕ) : words L k = (allWords L).filter (fun ω => ones ω = k) := by
  ext ω; simp [mem_words, mem_allWords]

lemma allWords_succ (L : ℕ) :
    allWords (L + 1) = ((Finset.univ : Finset Bool) ×ˢ allWords L).image (fun p => p.1 :: p.2) := by
  ext ω
  simp only [mem_allWords, Finset.mem_image, Finset.mem_product, Finset.mem_univ, true_and, Prod.exists]
  constructor
  · intro h
    cases ω with
    | nil => simp at h
    | cons b ω => exact ⟨b, ω, by simpa using h, rfl⟩
  · rintro ⟨b, ω', h, rfl⟩; simp [h]

lemma card_words (L k : ℕ) : (words L k).card = Nat.choose L k := by
  induction L generalizing k with
  | zero =>
    rw [words_eq_filter]
    cases k with
    | zero => decide
    | succ k =>
      simp [allWords, ones]
  | succ L ih =>
    have hsplit : words (L + 1) k =
        (words L k).image (fun ω => false :: ω) ∪
          (if k = 0 then ∅ else (words L (k - 1)).image (fun ω => true :: ω)) := by
      ext ω
      simp only [mem_words, Finset.mem_union, Finset.mem_image]
      constructor
      · rintro ⟨hL, hk⟩
        cases ω with
        | nil => simp at hL
        | cons b ω =>
          cases b
          · left; exact ⟨ω, ⟨by simpa using hL, by simpa [ones_cons] using hk⟩, rfl⟩
          · right
            have hk' : ones ω + 1 = k := by simpa [ones_cons, add_comm] using hk
            rw [ite_eq_right (show ¬ (k = 0) by omega)]
            exact Finset.mem_image.mpr ⟨ω, mem_words.mpr ⟨by simpa using hL, by omega⟩, rfl⟩
      · rintro (⟨ω', ⟨hL, hk⟩, rfl⟩ | h)
        · exact ⟨by simp [hL], by simp [ones_cons, hk]⟩
        · split_ifs at h with hk0
          · simp at h
          · obtain ⟨ω', hω', rfl⟩ := Finset.mem_image.mp h
            obtain ⟨hL, hk⟩ := mem_words.mp hω'
            exact ⟨by simp [hL], by simp [ones_cons, hk]; omega⟩
    rw [hsplit, Finset.card_union_of_disjoint]
    · rw [Finset.card_image_of_injective _ (fun a b h => by simpa using h), ih]
      cases k with
      | zero => simp
      | succ k =>
        rw [ite_eq_right (show ¬ (k + 1 = 0) by omega), Finset.card_image_of_injective _ (fun a b h => by simpa using h), ih,
          Nat.choose_succ_succ]
        simp [add_comm]
    · rw [Finset.disjoint_left]
      intro ω h1 h2
      obtain ⟨_, _, rfl⟩ := Finset.mem_image.mp h1
      split_ifs at h2
      · simp at h2
      · obtain ⟨_, _, h⟩ := Finset.mem_image.mp h2; simp at h

end Collatz
