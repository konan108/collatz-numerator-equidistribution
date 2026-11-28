# Mathematischer Review – rstation-equidist-v1

- Datum: 2026-11-28
- Reviewer: ChatGPT (AI review, kein menschliches Peer Review)
- Prüfstand: Commit 3a99ba6
- Gegenstand: paper/rstation-equidist-v1.md, CollatzLean/, docs/LEAN_STATEMENTS.md
- Urteil: Minor Revision hinsichtlich der Hauptresultate; weitere Korrekturen der Kontextaussagen vor Einreichung.
- Modus: statischer Statement- und Beweisaudit; kein eigener Lean-Build, keine Reproduktion von Example 4, keine erschöpfende Neuheitsprüfung.

## 1. Mathematische Hauptresultate

### Theorem 1 – alle Wörter: korrekt

Für A(x)=x/2 und B(x)=(3x+1)/2 modulo d mit gcd(d,6)=1 sind die Pullback-Operatoren unitär. Ein Eigenwert von M_z=U_0+zU_1 auf dem mittelwertfreien Raum V mit Betrag 1+|z| (z≠0) würde Gleichheit in der Dreiecksungleichung erzwingen und somit eine gemeinsame Eigenfunktion beider Operatoren liefern. Diese erfüllt f∘B∘A=f∘A∘B. Weil B(A(x))−A(B(x))=1/4 und A∘B bijektiv ist, ist f unter Translation um 1/4 invariant. Diese Translation erzeugt die additive Gruppe Z/dZ. Also ist f konstant, im Widerspruch zu f∈V\{0}.

Die Stetigkeit des Spektralradius auf dem kompakten Kreisring a/(1−a)≤|z|≤b/(1−b) liefert ein einheitliches κ<1 für festes d,a,b. Spurabschätzung (mit algebraischen Vielfachheiten), Cauchy-Abschätzung und die Tatsache, dass k ein Modus von Bin(L,k/L) ist, liefern den behaupteten Fehler (L+1)κ^L binom(L,k). Der Faktor (d−1)/d≤1 kann weggelassen werden.

### Theorem 1 – primitive Wörter: korrekt, Darstellung ergänzen

Für Wiederholungsexponent m≥2 muss m sowohl L als auch k teilen; das Grundwort hat Länge L/m und k/m Einsen. Daher P≤L·2^{h(k/L)L/2}, während N≥2^{h(k/L)L}/(L+1). Mit h_0=min(h(a),h(b))>0 folgt P/N≤L(L+1)2^{−h_0 L/2}. Für große L gilt N≤2N_prim. Wähle zunächst κ' strikt zwischen max(κ,2^{−h_0/2}) und 1, sodass die polynomialen Vorfaktoren für große L absorbiert werden. Für endlich viele kleine L kann κ' weiter erhöht werden: |A_prim−N_prim/d|≤N_prim und (L+1)(κ')^L≥1 für κ' hinreichend nahe 1. N_prim=0 ist trivial. Kein materieller Beweisfehler.

### Lemma 2: korrekt

Über F_p hat x↦ax+b genau einen Fixpunkt für a≠1; für a=1 entweder p (b=0) oder null. Der Wortmultiplikator ist 2^{−L}3^k. Die Koeffizienten außerhalb Λ_p sind daher binom(L,k); auf Λ_p sind sie p A_p(L,k). Die Spur auf Konstanten ist (1+z)^L. Die Differenz ergibt exakt die behauptete Relationengitter-Spur. Bei unterschiedlichen Matrixkonventionen ist Wortumkehr eine Bijektion der Grundgesamtheit.

### Corollary 3: korrekt, Teil 3 präzisieren

1. Für X endlichdimensional: Die erzeugende Funktion der Spuren ist die Summe m_j λ_j w/(1−λ_j w) über verschiedene von null verschiedene Eigenwerte. Ein Pol bei w=1/λ_j kann nicht durch andere Summanden aufgehoben werden. Cauchy–Hadamard liefert den Spektralradius. Der nilpotente Fall ist separat trivial.
2. |Tr X^L|≤(p−1)ρ(X)^L liefert die Untergrenze.
3. Für r>0 setze T_L(θ)=Tr(M_{r exp(iθ)}^L|_V). Fourier-Koeffizientenabschätzung liefert max|T_L|≤S_L(r)≤(L+1)max|T_L|. Für alle θ gilt |T_L(θ)|≤(p−1)B_p(r)^L, also limsup S_L(r)^{1/L}≤B_p(r). Wähle aufgrund der Stetigkeit ein festes maximierendes θ*. Dann liefert Teil 1 die umgekehrte Ungleichung über |T_L(θ*)|. Keine unbegründete Vertauschung von Maximum und limsup erforderlich.

## 2. Lean-Statement-Audit

Alle nachstehenden 15 Deklarationen wurden am Prüfcommit im Quelltext gefunden; die Aussagen entsprechen der Tabelle, mit den genannten Einschränkungen.

| Paper | Deklaration(en) im Namespace Collatz | Status |
|---|---|---|
| Theorem 1 | equidistribution | vollständig |
| Theorem 1, primitiv | equidistribution_prim | vollständig |
| Return formula | return_formula, return_formula_words | Fixpunktzählform, nicht Matrixspur |
| Lemma 2 | trace_lattice_count, card_fixed_of_not_dvd | Fixpunktzählform, nicht Matrixspur |
| Rotation | rotation, rotation_dvd_iff, gcd_rotation | entsprechend |
| Periodische Wörter | gcd_power, beta_mul_Delta_power | entsprechend |
| Zyklusgleichung | cycle_equation, positive_cycle_iff | ganzzahlige Fassung; positive Zyklen mit k≥1, Δ>0 |
| Lagarias | rational_forward, rational_converse | entsprechend |

Die beiden equidistribution-Deklarationen quantifizieren ∃κ vor ∀L k; der Fehler ist reell und die Teilbarkeit ganzzahlig. Lean verlangt gcd(6,d)=1 (und NeZero d), nicht d≥5; die zusätzliche Allgemeinheit d=1 ist unproblematisch. Die primitive Variante verwendet Aprim und Nprim. Die Zählform von Lemma 2 verlangt eine ungerade Primzahl, also auch p=3. Die Spurform und Corollary 3 sind nicht formalisiert. Die 25 #print axioms-Anweisungen existieren; ihre tatsächliche Ausgabe wurde in diesem Audit nicht neu erzeugt. Die Dokumentation verweist noch auf die Nummerierung des v20-Elternpapers. Den Verweis auf eine Gitterindexaussage anpassen, sofern diese im aktuellen Text nicht mehr behauptet wird.

## 3. Abgrenzung zu rStation Paper 8

Quelle: https://rstation.ai/problems/collatz/papers/8 (v2, 21.10.2026), insbesondere §1.1, Remark 1, Theorem 7 und §7. Die Quelle wurde für die Ablage des Reviews erneut abgerufen. Die Aussagen des anderen Papers werden hier als veröffentlichte Claims verglichen, nicht als vollständig unabhängig verifizierte Beweise.

Paper 8 betrachtet vor allem eingeschränkte Valuationswörter mit Alphabet {1,2}, liefert exakte Residuen-DP und charakterisiert Nichtgleichverteilung in bestimmten Familien. Es enthält auch Resultate für unbeschränkte Kompositionen. Theorem 1 dieses Papers beweist dagegen eine exponentielle Nullresthäufigkeit für die volle Wortmenge bei festem Modulus und innerer Dichte. Die folgenden Unterschiede sind wesentlich.

### 3.1 Exakte Transferidentität (empfohlenes neues Korollar)

Für positive Kompositionen a=(a_0,…,a_{k−1}) von S=L ist

    ω(a)=1 0^(a_0−1) … 1 0^(a_{k−1}−1)

eine Bijektion auf die Paritätswörter mit ω_0=1, und C(a)=β_ω exakt, da die Einspositionen die kumulierten Valuationssummen sind. Die Anzahl der Kompositionen ist binom(L−1,k−1).

Für d|Δ und 1≤k≤L sei R die Menge aller Wörter der Länge L und Gewicht k mit d|β. Rotation erhält R. Doppelzählung der Paare (ω,j) mit ω∈R und ω_j=1 ergibt

    L·#{ω∈R : ω_0=1}=k·|R|.

Damit gilt exakt

    N_d^unres(0;k,L)/binom(L−1,k−1) = A_d(L,k)/binom(L,k).

Das gilt analog bei Beschränkung auf primitive Wörter bzw. primitive Kompositionen (sofern der Nenner positiv ist). Die Bijektion erhält Primitivität: eine Wiederholung von Valuationsblöcken ist eine Wiederholung von Paritätsblöcken; umgekehrt beginnt jedes wiederholte Grundwort eines mit 1 beginnenden Paritätsworts mit 1 und endet an einer Valuationsblockgrenze.

Wichtig: Die Rotationsinvarianz betrifft die Nullrestbedingung, nicht einzelne beliebige Nichtnullrestklassen. Kein Transfer aller Residuenhäufigkeiten allein aus dieser Doppelzählung.

### 3.2 Modulo 5: unbeschränkte Randfamilie

Paper 8 behauptet für ungerades k≥3 N_5^unres(0;k,k+2)=0. Hier ist 5|2^{k+2}−3^k und k/L=k/(k+2)→1. Dieser Fall ist keine bloße Alphabetrestriktion; er belegt die Notwendigkeit einer Einschränkung gegenüber der oberen Dichtegrenze.

### 3.3 Modulo 7: Randfamilie im eingeschränkten Alphabet, nicht im Paritätsraum

Paper 8 gibt N_7(0;2m,4m−3)=2 binom(m,3) auf dem {1,2}-Alphabet an (für hinreichend große m). Es gilt 7|2^{4m−3}−3^{2m}. Die eingeschränkte Grundgesamtheit hat genau drei Valuationen 1 und sonst Valuationen 2, also binom(2m,3) Wörter. Der Quotient tendiert zu 1/4. Zugleich k/L→1/2. Auf der vollen Wortmenge bzw. unbeschränkten Kompositionen ergibt Theorem 1 dagegen 1/7. Kein Widerspruch; die Grundgesamtheiten unterscheiden sich. Nicht behaupten, diese Familie liege am Rand der Shortcut-Paritätsdichte.

### 3.4 Vorschlag für englischen Ersatzabsatz

Paper 8 (v2, Remark 1 and Theorem 7) studies modular Syracuse numerator counts, primarily for the restricted valuation alphabet {1,2}, and also establishes results for unrestricted compositions. A positive composition of S=L maps bijectively to a shortcut parity word starting with 1, with the same numerator. By rotation invariance of the zero-residue condition and double counting, the zero-residue proportions among unrestricted compositions and among all shortcut parity words coincide whenever d divides the cycle denominator. Consequently, Theorem 1 applies to the unrestricted composition ensemble at fixed moduli and interior densities.

The unrestricted modulo-5 family S=k+2 for odd k has k/S tending to 1, outside the interior-density hypothesis. In contrast, the restricted modulo-7 family (k,S)=(2m,4m−3) has k/S tending to 1/2; its limiting zero-residue proportion 1/4 concerns the restricted ensemble only. Theorem 1 gives limiting proportion 1/7 on the unrestricted ensemble. Thus the results are compatible and complementary.

## 4. Weitere Befunde

- Abschnitt 7, Papers 216/218: Eine lineare Untergrenze q≥cL ist kein Spezialfall der in Abschnitt 6 formulierten exponentiellen Nennerwachstumsvermutung q≥exp(δL−o(L)). Die Formulierung entsprechend abschwächen. Die Originalresultate von 216/218 wurden hier nicht erneut vollständig auditiert.
- Terminologie: Theorem 1 beweist explizit nur den Nullrestanteil. Der Titel und die Aussagen sollten das klar machen oder ein separates Theorem für alle Residuen beweisen. Als möglicher Ansatz: zusätzliche Translation um −t·2^{−L} in der Spurformel, anschließend Normkontraktion auf V (wie bereits in Lean für M_z² vorhanden). Die Eigenwertschranke für Tr(M_z^L) allein reicht nicht für Tr(Q M_z^L). Erweiterung ist optional und noch nicht formalisiert.
- Einleitung: ganzzahlige Zyklen von positiven ganzzahligen Zyklen unterscheiden; letztere benötigen bei nichtleerem Wort k≥1 und Δ>0. Bei 2-adischer Aussage nichtleere Wörter voraussetzen.
- Corollary 3(3): r>0 explizit nennen.
- Abschnitt 6: zusätzlich prüfen, ob die verwendete Abschätzung log Δ= L log 2+O(log L) entlang k=floor(L log_3 2) durch ein ausdrücklich zitiertes Resultat zu linearen Formen in Logarithmen abgesichert ist; das ist nicht allein aus der Abrundung ableitbar. Dieser ergänzende Hinweis ist kein vollständig ausgeführter Audit von Abschnitt 6.

## 5. Änderungsauftrag

| ID | Priorität | Aufgabe / Abnahmekriterium |
|---|---|---|
| REV-01 | P1 | Paper-8-Abgrenzung ersetzen; Modulo-5 und Modulo-7 sauber auseinanderhalten, Quellenversion nennen. |
| REV-02 | P1 | Transferidentität zu unbeschränkten Kompositionen mit Bijektion und Doppelzählungsbeweis aufnehmen. |
| REV-03 | P1 | Aussage zu Papers 216/218 korrigieren; keine Gleichsetzung linearer und exponentieller Schranken. |
| REV-04 | P1 | Corollary 3(3) mit uniformer oberer und fester maximierender unterer Schranke beweisen. |
| REV-05 | P2 | Absorption polynomialer Faktoren und kleiner L im primitiven Beweis explizit machen. |
| REV-06 | P2 | LEAN_STATEMENTS.md auf aktuelle Nummerierung und Scope abstimmen; alte Zuordnung ggf. erhalten. |
| REV-07 | P2 | Transferidentität in Lean formalisieren, sofern ohne unverhältnismäßigen Aufwand; Status transparent dokumentieren. |
| REV-08 | P3 | Vollständige Residuen-Gleichverteilung untersuchen; keine ungeprüften Claims ergänzen. |
| REV-09 | P3 | Matrixspuridentität und Corollary 3 formalisieren, nicht als Einreichungsblocker. |
| REV-10 | P2 | Terminologie, r>0 und ganzzahlige/positive Zyklen präzisieren; Abschnitt 6 separat auf korrekte Voraussetzungen prüfen. |

P1: vor Einreichung; P2: empfohlene Qualitätssicherung; P3: optional.

## 6. Gesamturteil und Grenzen

Die drei zentralen mathematischen Resultate sind nach statischem Audit tragfähig. Der wesentliche Mehrwert ist der unbedingte Festmodul-Satz, dessen formale Repräsentation und die exakte Relationengitter-Spur. Die Transferidentität stärkt den Anschluss an Paper 8. Kein Beweis der Collatz-Vermutung, keine uniformen Aussagen für wachsende Moduli, keine bestätigte weltweite Priorität.

Vor Veröffentlichung sind die P1-Punkte zu bearbeiten. Dieser Review ist AI-generiert und unabhängig kritisch nachzuprüfen. Insbesondere wurden keine numerischen Zertifikate reproduziert, kein Lean-Kernel-Lauf durchgeführt und keine vollständige Literaturrecherche oder vollständige Prüfung aller Nebenbehauptungen vorgenommen. Änderungen am Paper oder Lean-Code sind nicht Teil dieses Review-Commits.
