# Paper ↔ Lean: Zuordnung für rStation-Paper 245 (`paper/rstation-245-v1.md` und `-v2.md`; die Aussagen sind in beiden Versionen gleich)

**Umgebung:** Lean 4.37.0-rc1, Mathlib `v4.37.0-rc1` (Commit `31ce06ea…`), Modulsystem. Repository-Wurzel = Lake-Projekt. Prüfen:

```
lake exe cache get
lake build
lake env lean CollatzLean/AxiomReport.lean
```

Erwartet: Build ohne Fehler; 34 Einträge, jeweils nur `[propext, Classical.choice, Quot.sound]` (die CI prüft das bei jedem Push).

| Paper v2 | Lean (Namespace `Collatz`) | Umfang / Abweichung |
|---|---|---|
| Theorem 1, alle Wörter | `equidistribution` (Equidistribution.lean) | vollständig; `∃ κ` vor `∀ L k`; Hypothese `Nat.Coprime 6 d` statt `d ≥ 5` (d = 1 trivial zusätzlich erlaubt) |
| Theorem 1, primitiv | `equidistribution_prim` (Primitive.lean) | vollständig; Zählung über `Aprim`, `Nprim` |
| Rückkehrformel (§2) | `return_formula`, `return_formula_words` | Fixpunkt-Zählform, nicht Matrixspur |
| Lemma 2 | `trace_lattice_count`, `card_fixed_of_not_dvd` (TraceLattice.lean) | Zählform; für jede Primzahl `p` teilerfremd zu 2 (auch `p = 3`); Spurform auf V nicht formalisiert |
| Korollar 3 | – | nicht formalisiert |
| Korollar 4(1) ohne Primitivitätsaussage: `C(a)`, geschlossene Form, `C(a) = β_{ω(a)}`, Bijektion | `Csyr`, `Csyr_eq_sum`, `compWord`, `beta_compWord`, `compWord_injective`, `exists_compWord` (Transfer.lean) | vollständig; Kompositionen = Mathlibs `Composition L`, gefiltert nach Blockzahl `k`; die Primitivitätsaussage ist nicht formalisiert |
| Korollar 4(2), alle Wörter | `dvd_beta_rotate`, `double_count`, `transfer`, `Ncomp_mul` | Produktidentitäten vollständig; `double_count` nur mit `d ∣ Δ`, `transfer` und `Ncomp_mul` mit `k ≥ 1`, jeweils ohne `ggT(d,6)=1`. Quotientenform und `N_comp = binom(L-1,k-1)` folgen elementar (Division durch `L ≥ 1`), keine eigenen Deklarationen |
| Korollar 4(2), primitiv | – | nicht formalisiert (Primitivität unter `ω` und Rotation, primitive Produkt- und Quotientenform) |
| Korollar 4(3), alle Wörter | `equidistribution_comp` | vollständig, mit demselben κ wie Theorem 1; Hypothesen wie `equidistribution` (`Nat.Coprime 6 d`, `NeZero d`, `0 < a < b < 1`) |
| Korollar 4(3), primitiv | – | nicht formalisiert |
| Beispiel 5 | – | rechnergestützt (exakte Ganzzahlen, Intervallarithmetik), `supplement/scripts/` |
| Rotation (§2) | `rotation`, `rotation_dvd_iff`, `gcd_rotation` | ganzzahlige Fassung |
| Periodische Wörter (§2) | `gcd_power`, `beta_mul_Delta_power` | entsprechend |
| Zyklusgleichung, positive Zyklen (§1) | `cycle_equation`, `positive_cycle_iff` | ganzzahlig; positiv genau für `k ≥ 1`, `Δ > 0` |
| Lagarias-Korrespondenz (§6) | `rational_forward`, `rational_converse` | entsprechend |

Nicht formalisiert ist außerdem die Gitterindex-Aussage `[ℤ² : K_d] = |⟨2,3⟩|`; das Paper v2 behauptet sie nicht.

Diese Zuordnung ist durch KI-Reviews geprüft (ChatGPT, Claude), nicht durch einen unabhängigen menschlichen Experten. Lean bestätigt nur die rechte Spalte.

---

## Historisch: Zuordnung zum Elternmanuskript v20 (Nummerierung v20, Stand 18. Okt. 2026)

In der folgenden Tabelle bedeuten `lean/` die Repository-Wurzel und `Axioms.lean` die Datei `CollatzLean/AxiomReport.lean`.

### Lean-Formalisierung: Paper-Aussagen und Lean-Aussagen im Vergleich (Stand 18. Okt. 2026, mit Stufe 4a und Stufe 5)

**Umgebung:** Lean 4.37.0-rc1, Mathlib `v4.37.0-rc1` (Commit `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`; bis Commit 3ab9a66: Lean 4.35.0-rc4, Mathlib `95142c9c…`) (siehe `lake-manifest.json`).

**Nachprüfen** (im Lake-Projektordner `lean/` des Archivs; `lean/CollatzLean/` enthält nur die mathematischen Module):

```
lake exe cache get
lake build
lake env lean Axioms.lean
```

Erwartete Ergebnisse:
- `lake build` meldet „Build completed successfully“.
- Die Dateien enthalten kein `sorry`.
- Jede unten genannte Aussage hängt nur von den Standardaxiomen `propext`, `Classical.choice`, `Quot.sound` ab (Ausgabe von `Axioms.lean`).

Die linke Spalte gibt das Paper (v20) wieder, die rechte die Lean-Aussage in Klartext. **Abweichungen** sind fett markiert. Diese Gegenüberstellung muss ein Mensch oder eine zweite Instanz prüfen. Lean bestätigt nur die rechte Spalte.

### Grundbegriffe

| Paper | Lean (`CycleEquation.lean`, `RationalCycles.lean`, `Primitive.lean`) |
|---|---|
| T(x) = x/2 (gerade), (3x+1)/2 (ungerade); im Paper auf ℤ und auf den 2-adischen Zahlen ℤ₂ | `T : ℤ → ℤ`, gleiche Definition. **Nur auf ℤ**, der 2-adische Teil ist nicht formalisiert |
| T_q(y) = y/2, (3y+q)/2 | `Tq q : ℤ → ℤ`; `Tq 1 = T` ist bewiesen (`Tq_one`) |
| Paritätswort ω ∈ {0,1}^L, k = Zahl der Einsen | `List Bool`, `ones ω` = Zahl der `true` |
| Definition 2.1: β_ω = Σ_i 3^{k−1−i} 2^{σ_i} | `beta` ist rekursiv definiert. `beta_eq_sum` beweist, dass sie gleich Σ_j ω_j · 3^{(Einsen nach j)} · 2^j ist, also gleich der Summenformel des Papers |
| Δ = 2^L − 3^k | `Delta ω = 2^{|ω|} − 3^{ones ω}` |
| Definition 2.5: primitiv = keine Wiederholung u^m mit m > 1 | `Primitive ω := ¬∃ u m, 1 < m ∧ ω = u^m` |
| minimale Periode eines Zyklus | `Function.minimalPeriod` aus Mathlib |
| N^prim_{L,k}, A^prim_d(L,k) (Theorem 3.2) | `Nprim L k` = #{ω ∈ Ω_{L,k} : ω primitiv}, `Aprim d L k` = #{ω ∈ Ω_{L,k} : ω primitiv, d \| β_ω} |
| A_p(L,k) (Abschnitt 3.1) | #{ω ∈ Ω_{L,k} : p \| β_ω}, in Lean für alle (L,k) definiert, im Paper nur auf Λ_p benutzt |

### Aussagen

| Paper | Lean-Name | Lean-Aussage (Klartext) | Abweichung |
|---|---|---|---|
| Lemma 2.2 | `affine_iterate` | Für alle x ∈ ℤ und L: 2^L · T^L(x) = 3^k x + β_ω, mit ω = die ersten L Paritäten von x | keine |
| Lemma 2.2 für T_q | `affine_iterate_q` | 2^L · T_q^L(y) = 3^k y + q β_ω (q ungerade) | im Paper nur im Beweis von Prop. 5.1 benutzt |
| Lemma 2.4 | `rotation` | 2 β_{ρ(ω)} = 3^{ω₀} β_ω + ω₀ Δ_ω | keine (die Aussage T(x_ω) = x_{ρ(ω)} ist 2-adisch und nicht formalisiert; sie ist dieselbe Identität nach Division durch Δ) |
| Lemma 2.4, Folgerung | `rotation_dvd_iff` (`TraceLattice.lean`) | Für jedes d ∈ ℤ mit d \| Δ_ω: d \| β_ω ⟺ d \| β_{ρ(ω)}, mit ρ(b :: ω) = ω ++ [b] | keine. **Wie im Paper ohne die Voraussetzung „d prim zu 6“**: d ist automatisch ungerade, und für ω₀ = 1 ist 3 ∤ Δ (Hilfslemmata `Delta_coprime_two`, `Delta_coprime_three`) |
| Lemma 2.4, letzter Teil | `gcd_rotation` | ggT(β_{ρ(ω)}, Δ_{ρ(ω)}) = ggT(β_ω, Δ_ω) | keine; „konstant auf Rotationsklassen“ folgt durch Iteration |
| Theorem 2.3 | `cycle_equation` | Für nichtleeres ω und n ∈ ℤ: (T^L(n) = n und die ersten L Paritäten von n sind ω) ⟺ Δ_ω · n = β_ω | **Nur die ganzzahlige Fassung.** Die 2-adische Eindeutigkeit von x_ω ist nicht formalisiert. Positivität: siehe Korollar 2.7 |
| Theorem 2.3 für T_q | `cycle_equation_q` | dasselbe mit Δ_ω y = q β_ω, q ungerade | – |
| Lemma 2.6, x_ω = x_{ω'} | `beta_mul_Delta_power` | Für ω = u^m: β_ω · Δ_u = β_u · Δ_ω | die rationale Gleichheit β_ω/Δ_ω = β_u/Δ_u in ganzzahliger Form (Δ_u ≠ 0 nach `Delta_ne_zero`) |
| Lemma 2.6 | `gcd_power` (`TraceLattice.lean`) | Für nichtleeres u und ω = u^m: Δ_u \| Δ_ω und ggT(β_ω, Δ_ω) = \|Δ_ω/Δ_u\| · ggT(β_u, Δ_u) | keine (das Paper setzt stillschweigend L' ≥ 1 voraus, Lean ausdrücklich u ≠ [])|
| Korollar 2.7 | `corollary_2_7` | Für nichtleeres ω mit k ≥ 1 und Δ > 0: Es gibt ein positives n mit T^L(n) = n, Paritätswort ω und minimaler Periode L ⟺ ω ist primitiv und Δ \| β_ω | **Die Lean-Fassung ist pro Wort ω formuliert, das Paper sagt „für ein ω ∈ Ω^prim“.** Das ist äquivalent, weil das Paritätswort eines Zyklus ein solches ω ist |
| (Teil von 2.7) | `positive_cycle_iff` | dasselbe ohne Minimalität | – |
| (Teil von 2.7 / Prop. 5.1) | `minimalPeriod_eq_iff_primitive` | Für einen T_q-periodischen Punkt y mit T_q^L(y) = y und Paritätswort ω: minimale Periode = L ⟺ ω primitiv | – |
| Proposition 3.1 | `return_formula_words` | Für ungerades d mit d \| 2^L − 3^k: Σ_{ω ∈ Ω_{L,k}} #{x ∈ ℤ/dℤ : F_ω(x) = x} = d · A_d(L,k), mit F_ω = Komposition von A(x) = x/2 und B(x) = (3x+1)/2 entlang ω | **Das Paper schreibt die linke Seite als [z^k] Tr(P₀ + zP₁)^L.** Dass diese Spur die Zahl der Fixpunkte zählt (Spur eines Produkts von Permutationsmatrizen), ist Standard und **nicht formalisiert** |
| (allgemeiner) | `return_formula` | dieselbe Identität für jede endliche Wortmenge S mit d \| Δ_ω für alle ω ∈ S, also auch für die primitiven Wörter | – |
| Proposition 5.1, vorwärts | `rational_forward` | ω nichtleer, primitiv, k ≥ 1, Δ > 0; g = ggT(β, Δ), q = Δ/g, y₀ = β/g. Dann gilt: q ungerade, 3 ∤ q, q > 0, ggT(y₀, q) = 1, y₀ > 0, T_q^L(y₀) = y₀, Paritätswort ω, minimale Periode L, und alle Bahnpunkte sind positiv und teilerfremd zu q | keine |
| Proposition 5.1, rückwärts | `rational_converse` | q ungerade und positiv, y₀ > 0, ggT(y₀, q) = 1, minimale Periode L ≥ 1 unter T_q, ω = Paritätswort. Dann: ω primitiv, Δ > 0, q \| Δ, ggT(β, Δ) = Δ/q | **Lean braucht nur „q ungerade“; das Paper setzt „q prim zu 6“ voraus.** Die Lean-Aussage ist also etwas allgemeiner |
| Theorem 3.2, erste Aussage | `equidistribution` (`Equidistribution.lean`) | d prim zu 6, 0 < a < b < 1. Es gibt κ mit 0 ≤ κ < 1, sodass für alle L, k mit a ≤ k/L ≤ b und d \| 2^L − 3^k gilt: \|A_d(L,k) − C(L,k)/d\| ≤ (L+1) κ^L C(L,k). Dabei ist A_d(L,k) = #{ω ∈ Ω_{L,k} : d \| β_ω} (`Ad`) | **Der Beweis weicht vom Text ab** (Normschranke für M_z² auf den Funktionen mit Summe null + Kompaktheit statt Spektralradius; Einheitswurzeln statt Cauchy-Integral; Binomialschranke elementar). Die Kernidee ist dieselbe: B∘A und A∘B unterscheiden sich um die Verschiebung 1/4. **Lean braucht d ≥ 5 nicht** (für d = 1 ist die Aussage trivial), ist also etwas allgemeiner. κ hängt in Lean wie im Paper nur von d, a, b ab (∃ κ vor ∀ L k). Formal steht zusätzlich die Typklassen-Annahme `[NeZero d]`; sie folgt aus „d prim zu 6“ (ggT(6,0) = 6) und schränkt nichts ein |
| Theorem 3.2, zweite Aussage (primitive Folgen) | `equidistribution_prim` (`Primitive.lean`) | Gleiche Voraussetzungen wie `equidistribution`. Es gibt κ' mit 0 ≤ κ' < 1, sodass für alle L, k mit a ≤ k/L ≤ b und d \| 2^L − 3^k gilt: \|A^prim_d(L,k) − N^prim_{L,k}/d\| ≤ (L+1) κ'^L N^prim_{L,k} | **Der Beweis weicht vom Text ab:** statt der Entropiefunktion h die elementare Schranke C(L/m, k/m)² ≤ (L+1)·C(L,k) für jeden Wiederholungsexponenten m ≥ 2 (`rep_sq_le`, aus C(e,j)^m k^k (L−k)^{L−k} ≤ L^L), also P ≤ L·√((L+1)C(L,k)) (`Pcount_real_le`), und C(L,k) ≥ c^L/(L+1) mit c = (1/b)^a > 1 (`choose_lower`, `growth`). Die Zerlegung A_d = A^prim_d + A^per_d mit 0 ≤ A^per_d ≤ P und die Fallunterscheidung am Ende entsprechen dem Text. Wie bei der ersten Aussage **ohne d ≥ 5** |
| Lemma 3.3 (Zählform) | `trace_lattice_count` (`TraceLattice.lean`) | p Primzahl, p ungerade (`Nat.Coprime 2 p`). Für alle L, k: Σ_{ω ∈ Ω_{L,k}} #{x ∈ ℤ/pℤ : F_ω(x) = x} = p · A_p(L,k), wenn p \| 2^L − 3^k, und = C(L,k) sonst | **Wie bei Proposition 3.1 ist die Gleichsetzung der linken Seite mit [z^k] Tr(P₀ + zP₁)^L nicht formalisiert**, ebenso die äquivalente Form Tr(M_z^L\|_V) = Σ_{k:(L,k)∈Λ_p} z^k E_p(L,k), die durch Abzug der konstanten Funktionen folgt. Lean braucht nur p ≠ 2 statt p ≥ 5 |
| Lemma 3.3, Kern des Beweises | `card_fixed_of_not_dvd` | p prim, ungerade; p ∤ Δ_ω ⟹ F_ω hat genau einen Fixpunkt in ℤ/pℤ | keine |
| (Hilfsaussage) | `pow_self_le_binom` | L^L ≤ (L+1) · C(L,k) · k^k · (L−k)^{L−k} für k ≤ L | im Paper ohne eigene Nummer benutzt |
| (Hilfsaussage) | `card_words` | #Ω_{L,k} = C(L,k) | – |
| (Hilfsaussage) | `norm_MzMz_lt` | Für z ≠ 0 und f ≠ 0 mit Summe null: ‖M_z² f‖ < (1+\|z\|)² ‖f‖, **mit der ℓ²-Norm auf `EuclideanSpace ℂ (ZMod d)`** (in der Supremumsnorm gilt die strikte Ungleichung nicht immer) | Ersatz für „kein Eigenwert auf \|λ\| = 1+r“ |
| (Hilfsaussage) | `coeff_extract` | Koeffizientenextraktion: Σ_{j<L+1} G(rζ^j) ζ^{j(L+1−k)} = (L+1) r^k Σ_{ω∈Ω_{L,k}} c_ω, ζ = e^{2πi/(L+1)} | – |

### Nicht formalisiert

- **Definition 2.1, Gitterteil:** die Definition von K_d als Kern des Homomorphismus ℤ² → (ℤ/dℤ)^×, (L,k) ↦ 2^L 3^{−k}, die Untergruppen- und Indexaussage [ℤ² : K_d] = \|⟨2,3⟩\| und die Definition von Λ_d als Teil im Kegel. In Lean wird unmittelbar die äquivalente Teilbarkeitsbedingung d \| 2^L − 3^k für nichtnegative L, k verwendet.
- **Theorem 2.3, 2-adischer Teil** (x_ω ∈ ℤ₂ ist die eindeutige 2-adische Zahl mit Paritätsvektor ω^∞) und die 2-adische Lesart T(x_ω) = x_{ρ(ω)} in Lemma 2.4.
- **Definition 2.5, Zusatz:** dass die Rotationsklassen primitiver Wörter genau L Elemente haben (Standard, im Text nicht als Satz geführt).
- **Proposition 2.8** (Baker–Wüstholz, zitiert) und die Folgerungen in **Definition 2.9** (stützen sich auf Baker und die Rechnung von Barina).
- **Korollar 3.4** (i)–(iii) und **Beispiel 3.5** (Spektraltheorie, Cauchy–Hadamard, Intervallarithmetik).
- **Korollar 4.3** (bedingter Ausschluss), **Korollar 5.2** (3x+q-Form der Vermutung) und **Lemma 5.4** (Fenster; beruht auf Belagas Satz, der selbst nicht formalisiert ist).
- **Bemerkungen, Vermutungen, Heuristik und alle Rechenergebnisse.**

### Was die Formalisierung gezeigt hat

- **Kein Fehler** in den formalisierten Aussagen.
- **Korollar 2.7:** Die Einschränkung auf k ≥ 1, Δ > 0 und positive Zyklen, die nach dem Prüfbericht vom 9. Okt. ergänzt wurde, ist auch in Lean nötig. Die Lean-Fassung hat genau diese Voraussetzungen.
- **Proposition 5.1, Umkehrung:** Sie braucht nur, dass q ungerade ist.
- **Theorem 3.2, erste Aussage:** gilt ohne die Voraussetzung d ≥ 5. Die Voraussetzung a < b (im Paper „0 < a < b < 1“) wird in Lean nur benutzt, um a < 1 zu erhalten.
- **Theorem 3.2, zweite Aussage:** ebenfalls ohne d ≥ 5; der Beweis kommt ohne die Entropiefunktion aus.
- **Lemma 2.4:** Die Folgerung braucht keine Teilerfremdheit zu 6; die Lean-Fassung hat, wie der Text, nur d \| Δ.
- **Lemma 3.3 (Zählform):** gilt für jede ungerade Primzahl, also auch p = 3. Das betrifft nur die Zählform; eine Spurform auf V für p = 3 ist damit nicht formalisiert.
