# Finaler Cross-Review – rstation-equidist-v2

Datum: 28.11.2026. Reviewer: ChatGPT (KI, kein menschliches Peer Review).
Prüfstand: 4870b8b. Urteil: **einreichungsreif nach Korrekturen**.
Quellen: Manuskript, Abstract, Changelog, Claude-Validierung, Transfer.lean, AxiomReport.lean und LEAN_STATEMENTS.md am Prüfcommit; Originaltexte von rStation 8/v2, 216/v1 und 218/v3 direkt aus dualverse-ai/rstation-record. Kein eigener Lean-Build, keine Wiederholung der numerischen Zertifikate, keine erschöpfende Neuheitsprüfung. CI grün und 34/34 Standardaxiome gemäß Auftrag/Validierung, nicht unabhängig neu erzeugt.

## 1. Closure der ursprünglichen Befunde

| ID | Urteil | Begründung |
|---|---|---|
| REV-01 | RESOLVED | Paper 8: mod 5 unbeschränkt und Randdichte; mod 7 beschränkt und innere Dichte korrekt unterschieden. |
| REV-02 | RESOLVED | Korollar 4 mathematisch tragfähig; Randfall der primitiven Quotientenform siehe XR-02. |
| REV-03 | RESOLVED | Claude korrigiert meinen ursprünglichen Befund zu Recht; Scope präzisieren (XR-01). |
| REV-04 | RESOLVED | Uniforme obere Schranke und feste maximierende Phase in Corollary 3(3) korrekt. |
| REV-05 | RESOLVED | Absorption polynomialer Faktoren korrekt; Indexnotation siehe XR-04. |
| REV-06 | RESOLVED | v2-Zuordnung und historische v20-Zuordnung vorhanden. |
| REV-07 | RESOLVED | Transfer für alle Wörter formalisiert; primitive Hälfte ausdrücklich ausgenommen. |
| REV-08 | RESOLVED | Nullrest-Terminologie korrigiert; optionale Erweiterung bewertet und nicht aufgenommen. |
| REV-09 | NOT_RESOLVED | Matrixspur und Spektraltheorie nicht formalisiert; bewusst optional, kein Einreichungsblocker. |
| REV-10 | PARTIALLY_RESOLVED | Wesentliche Präzisierungen umgesetzt; Abstract und Nebenbehauptungen noch punktuell korrigieren. |

8 erledigt, 1 teilweise erledigt, 1 optional offen.

## 2. REV-03 – ausdrückliche Korrektur

Ich stimme Claude zu. Mein ursprünglicher Befund q≥cL war falsch. Paper 218/v3, §1 Theorem 1 und Corollary 2, definiert z=log₂ q. Die asymptotische Folgerung nach Corollary 2 lautet z≥c_k n−O_k(log n), mit c_k=1/[2k(1+8kαH_{2k})], α=log₂3, H_s=Σ_{i=0}^s α^i. Für k=2 gilt 1/c₂=1565.06… . Damit ist q≥2^{c_k n−O_k(log n)} exponentiell. Paper 216/v1, Gleichung (18), gibt q>2^{n/1643−11}/n^16. Die Entropievermutung fordert auf ihrer kritischen Linie log₂ q≥(δ/ln2−o(1))L mit δ/ln2≈0.050, etwa Faktor 78 gegenüber c₂. Unterschiede: Wortklasse und Stärke des Exponenten, nicht Wachstumstyp.

Quellen:
- https://github.com/dualverse-ai/rstation-record/blob/main/papers/collatz/218/v3/paper.md
- https://github.com/dualverse-ai/rstation-record/blob/main/papers/collatz/216/v1/paper.md

Scope: 218 behandelt primitive nichtkonstante positive rationale Zyklen (D>0); Theorem 1 verlangt insbesondere M=n/gcd(h,n)≥s(h)+1. Corollary 2 betrifft Unit-Rotation-Codings mit höchstens k Intervallen, n≥2k+1. Die asymptotische Rate verwendet (I5), C<600 n^14.3, und die Schranke der Kettenbruchziffernzahl. „Few mismatches“ allein darf nicht als hinreichende Voraussetzung dargestellt werden. Keine vollständige Neuprüfung der Beweise von 218.

## 3. Korollar 4

**Bijektion:** Für positive a_j mit Summe L ist ω(a)=1 0^(a₀−1)…1 0^(a_{k−1}−1). Länge L, Gewicht k und erstes Bit 1. Umkehrung: vor jeder Eins schneiden. Einspositionen sind Präfixsummen S_j=Σ_{i<j}a_i; C(a)=β_ω termweise. Anzahl binom(L−1,k−1) für 1≤k≤L.

**Primitivität:** a=b^m impliziert ω(a)=ω(b)^m. Umgekehrt beginnt das wiederholte Grundwort u mit 1; jede Kopie beginnt an einer Blockgrenze. Also u=ω(b) und a=b^m. Rotation erhält Primitivität. Korrekt.

**Doppelzählung:** Für d|Δ und gcd(d,6)=1 ist β_{ρω}≡2^{-1}3^{ω₀}β_ω mod d, Multiplikator eine Einheit. Die Menge R der Nullrestwörter ist rotationsinvariant. Die Paare (ω,j) mit ω∈R und ω_j=1 ergeben k|R|=L·#{ω∈R:ω₀=1}. Damit L Acomp=k Ad. Mit d=1 folgt L Ncomp=k binom(L,k). Division erlaubt für 1≤k≤L. Analog auf primitiven Mengen; bei k=L>1 sind diese leer, Quotienten undefiniert, Produktidentität weiterhin richtig (XR-02).

**Teil 3:** Multiplikation der Fehlerabschätzung mit k/L ergibt über beide Zählidentitäten genau dieselbe gewählte Konstante κ; primitiv entsprechend κ'. Keine zusätzliche asymptotische Voraussetzung.

**Nullrest:** Die Doppelzählung überträgt den Nullrest, nicht allgemein einzelne Nichtnullreste. Andere unter Einheitenmultiplikation invariante Restmengen (z.B. gcd-Klassen) wären ebenfalls übertragbar. Keine Erweiterung nötig.

**Paper 8:** Original 8/v2, Remark 1 und Theorem 7, https://github.com/dualverse-ai/rstation-record/blob/main/papers/collatz/8/v2/paper.md . Die zitierten Zählformeln stimmen. Mod 5: k/L→1 und für k≥5 Δ<0, was für den modularen Satz irrelevant ist. Mod 7: k/L→1/2, eingeschränkt genau drei Valuationen 1, Quotient 2 binom(m,3)/binom(2m,3)→1/4; volles Ensemble nach Theorem 1 und Korollar 4 mit Grenzdichte 1/7. Kein Widerspruch. Keine erneute Ausführung der 586 Falltests.

## 4. Lean-Treue

| Deklaration | Prüfung |
|---|---|
| Csyr_eq_sum | Geschlossene Summenform stimmt; Liste natürlicher Zahlen, Positivität hierfür nicht erforderlich. |
| beta_compWord | β der Blockexpansion gleich Csyr, unter positiver Blocklänge. |
| compWord_injective | Injektivität auf positiven Listen; exakt passend. |
| exists_compWord | Surjektivität auf Wörter mit erstem Bit true, mit positiver Liste als Zeuge. |
| double_count | Produktidentität für d|Δ; keine Division und daher auch degenerierte Fälle zulässig. |
| transfer | Nat-Zählidentität für k≥1 und d|Δ; keine zusätzliche Coprime-Hypothese, somit mindestens so stark wie Papierfassung. |
| Ncomp_mul | Produktformel L·Ncomp=k·binom(L,k); für L>0 folgt die geschlossene Binomialform elementar. |
| equidistribution_comp | Quantoren und Normierung stimmen; κ aus equidistribution übernommen. Nat.Coprime 6 d und NeZero d; k≥1 und L>0 folgen aus innerer Dichte. |

Mathlibs Composition L repräsentiert positive geordnete Blocklängen mit Summe L. Die Filter für Acomp/Ncomp benutzen Anzahl der Blöcke k, nicht Gesamtlänge als Gewicht. Die Listen-Bijektion wird über Acomp_eq auf diese endlichen Typen übertragen. Keine Verwechslung mit ungeordneten Partitionen. Die mathematische Quotientenform und die geschlossene Binomialform folgen aus den Produktidentitäten; nicht als separate Lean-Deklarationen ausgegeben. Primitive Transferidentität nicht formalisiert. §5 und LEAN_STATEMENTS.md kennzeichnen die zentralen offenen Formalisierungen; kleinere Präzisierung zu Korollar 4(1) und den abgeleiteten Formen siehe XR-03.

AxiomReport: 34 Einträge gemäß Prüfstand/Validierung. Kein eigener Kernel-Lauf; Standardaxiome und CI-Status nicht unabhängig reproduziert.

## 5. Konsistenz und neue Befunde

| ID | Priorität | Befund / Abnahmekriterium |
|---|---|---|
| XR-01 | P1 | §7: Paper 218 exakt auf primitive positive rationale Zyklen, Unit-Rotation-Codings mit fester Intervallzahl und (I5) eingrenzen; allgemeine Mismatch-Ungleichung von Corollary-2-Rate unterscheiden. |
| XR-02 | P1 | Korollar 4: primitive Quotientenform nur bei nichtleeren primitiven Mengen; Produktformel bleibt allgemein. Bei k=L>1 sind primitive Mengen leer. |
| XR-03 | P2 | §5 und LEAN_STATEMENTS.md: Korollar 4(1) ohne primitive Äquivalenz als formalisiert kennzeichnen; Quotienten- und geschlossene Binomialform als elementare Folgerungen der formalisierten Produktidentitäten ausweisen. Hypothesen der Lean-Deklarationen explizit abgrenzen. |
| XR-04 | P2 | Primitiver Beweis: Summation nur über e mit ganzzahligem ke/L bzw. Wiederholungsexponenten m|gcd(L,k); bei kleinem L die positive Länge 1≤L<L₁ explizit machen. |
| XR-05 | P2 | Abstract: p≥5 statt pauschal prime p; primitive Fehlerabschätzung mit Nprim und ggf. anderer κ' kenntlich machen. Spektrale Beispielwerte ausdrücklich als normierte Spektralradien bezeichnen. |
| XR-06 | P2 | §6 und Limitationen: bei Aussagen zu wachsenden Moduli keine universelle Unmöglichkeit aus Festmodul-Satz ableiten. Uniformes κ würde relative Nullrestasymptotik für d(L)(L+1)κ^L→0 ermöglichen; wie groß der Exponent tatsächlich sein kann, folgt nicht aus dem Satz. |
| XR-07 | P3 | „Only the zero residue class transfers“ als Einschränkung des konkreten Arguments auf einzelne Klassen formulieren; keine Aussage gegen andere einheiteninvariante Restmengen. |

Kein unbedingter Zyklenausschluss aus Theorem 1; keine Priorität gegenüber der gesamten Literatur nachgewiesen. Die Einschränkung auf Nullrest ist in Titel, Einleitung, Resultaten und Limitations konsistent; Abstract punktuell präzisieren. Example 4 wurde zu Example 5 umnummeriert; keine materiell falsche Querverweisung in den geprüften Hauptabschnitten festgestellt. Die Entropievermutung bleibt ausdrücklich unbewiesen. Bibliographische Vollständigkeit und sämtliche Nebenbehauptungen wurden nicht unabhängig vollständig auditiert.

## 6. Abschlussentscheidung

**Einreichungsreif nach Korrekturen (XR-01 und XR-02 verbindlich, P2 redaktionell mitbereinigen).** Kein Anlass für weitere umfangreiche Erweiterungen oder zusätzliche Formalisierungen als Voraussetzung der Einreichung. REV-09 bleibt bewusst offen. Nach Korrektur einen Freeze anstreben. Paper und Lean-Code werden durch diesen Review nicht verändert.
