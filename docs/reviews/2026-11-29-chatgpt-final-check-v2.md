# Abnahmeprüfung – rstation-equidist-v2

- Datum der Prüfung: 28.11.2026 (Europe/Berlin); Dateiname gemäß Auftrag.
- Reviewer: ChatGPT (KI, kein menschliches Peer Review).
- Repository: konan108/collatz-numerator-equidistribution
- Fester Prüfstand: 65d00e3a68f91bdc45681e3c35e7192437625863
- Vorheriger Prüfstand: 4870b8b; Cross-Review: 161d0e2.
- Diff: https://github.com/konan108/collatz-numerator-equidistribution/compare/4870b8b...65d00e3
- **Gesamturteil: FINAL_ACCEPT_WITH_EDITORIAL_NOTES**

Das Paper ist einreichungsreif. Alle sieben XR-Befunde sind sachgerecht umgesetzt. Die beiden nachstehenden redaktionellen Hinweise blockieren die Einreichung nicht. Kein neuer substantieller mathematischer Fehler und keine falsche Lean-Zuordnung im beauftragten Prüfbereich festgestellt.

## 1. Abnahme der Befunde

| ID | Priorität | Urteil | Fundstelle und Begründung |
|---|---|---|---|
| XR-01 | P1 | ACCEPTED_WITH_NOTE | §7, Papers 216/218: primitive nichtkonstante Wörter, positiver Nenner, M≥s(h)+1, Unit-Rotation-Codings mit höchstens k Intervallen und n≥2k+1, (I5) und Ziffernschranke korrekt berücksichtigt. Allgemeine Mismatch-Ungleichung und asymptotische Rate getrennt. Redaktioneller Hinweis E1 unten. |
| XR-02 | P1 | ACCEPTED | §3, Corollary 4(2),(3), §4 Part 3: primitive Produktidentitäten gelten auch für leere Mengen. Quotienten nur bei Nprim>0; k=L≥2 korrekt als leer benannt. Keine Division durch Nprim im Fehlerbeweis. |
| XR-03 | P2 | ACCEPTED | §1, §5, §9 und docs/LEAN_STATEMENTS.md: genaue Trennung von formalisierten Produktidentitäten, Fehlerabschätzung, abgeleiteten Quotienten-/Binomialformen und nicht formalisierten primitiven Teilen. Signaturen stimmen. |
| XR-04 | P2 | ACCEPTED_WITH_NOTE | §4, primitiver Beweis: Summe über m≥2 mit m|gcd(L,k), ganzzahlige Parameter L/m,k/m. Kleine Längen explizit positiv. Absorption korrekt. Redaktioneller Hinweis E2 unten. |
| XR-05 | P2 | ACCEPTED | Abstract: p≥5, primitive Normalisierung Nprim und eigene Konstante κ', normierte Spektralradien bei r=γ/(1−γ) korrekt genannt. |
| XR-06 | P2 | ACCEPTED | §6: hypothetische uniforme Konstante liefert relative Asymptotik unter d(L)(L+1)κ^L→0. Keine Behauptung der Existenz oder einer ausreichenden exponentiellen Größe von κ. |
| XR-07 | P3 | ACCEPTED | §4, Scope of the argument: Transfer gilt für unter Multiplikation mit 2 und 3 invariante Restmengen; GCD-Klassen sind korrektes Beispiel. Kein neuer Gleichverteilungsclaim. |

Fünf ACCEPTED, zwei ACCEPTED_WITH_NOTE, null NOT_ACCEPTED. Sämtliche XR-Befunde geschlossen.

### Redaktionelle Hinweise (nicht blockierend)

- **E1 (XR-01):** In §7, General inequality, verwendet Paper 218/v3 tatsächlich den Kettenbruch von a'/M mit a'=(h/gcd(h,n))^{-1} modulo M. Die verkürzte Beschreibung im Manuskript könnte das Inverse explizit benennen. Die Voraussetzungen und die tatsächlich angegebene asymptotische Rate sind richtig; keine konkrete Formel für die allgemeine Ungleichung wird mit einer falsch definierten Variablen wiedergegeben.
- **E2 (XR-04):** Im abschließenden Maximum für κ' steht noch der Index L<L₁. Der unmittelbar vorangehende Satz legt 1≤L<L₁ fest, sodass die beabsichtigte Bedeutung klar ist. Eine Wiederholung der unteren Indexgrenze wäre rein redaktionell.

Beide Hinweise können ohne weitere Review-Runde stehen bleiben.

## 2. Prüfung auf neu entstandene mathematische Fehler und Inkonsistenzen

### Primitive Transferidentität

Die Produktform L·Acomp_prim=k·Ad_prim und L·Ncomp_prim=k·Nprim erlaubt die Multiplikation der Hauptsatzschranke mit k/L ohne Division durch eine möglicherweise verschwindende Anzahl primitiver Wörter. Für 1≤k<L existiert mit 1^k0^(L−k) ein primitives Wort (genau ein zyklischer Übergang 0→1); bei k=L=1 ist das einzige Wort primitiv. Bei k=L≥2 sind beide primitiven Mengen leer. Die neuen Aussagen sind korrekt.

### Primitive Fehlerabschätzung

Jede Wiederholung hat m|gcd(L,k). Die Summe über diese Wiederholungsexponenten ist eine gültige obere Schranke, selbst bei Mehrfachzählungen. Die Entropieabschätzung ergibt denselben Exponentialterm. Die polynomialen Faktoren werden wie zuvor durch eine strikt größere Kontraktionskonstante absorbiert. E2 ist ausschließlich eine Notationspräzisierung.

### Hypothetische uniforme Konstante

Division der absoluten Fehlerabschätzung durch N/d liefert den relativen Fehler höchstens d(L+1)κ^L. Die neue hinreichende Bedingung ist richtig. Entlang der kritischen Linie wächst binom(L,k) exponentiell mit Rate h(γ)ln 2; die genannte Bedingung −ln κ≥h(γ)ln 2 ist als notwendige exponentielle Rate für die betreffende Abschätzung, nicht als hinreichende Aussage bei Gleichheit, zu lesen. Das Manuskript macht keinen Existenzclaim.

### Restmengen

Da der Modulus zu 6 teilerfremd ist und d|Δ, wirkt Rotation auf β modulo d durch Multiplikation mit 2^{-1} oder 3·2^{-1}. Auf einer endlichen Restmenge impliziert Invarianz unter den Einheiten 2 und 3 auch Invarianz unter ihren Inversen. Damit ist die Doppelzählung anwendbar. Kein Claim über einzelne Nichtnullreste oder deren Gleichverteilung.

### Abstract, Querverweise und Dokumentation

- Abstract und Haupttext stimmen in den korrigierten mathematischen Aussagen überein.
- Theorem 1, Lemma 2, Corollary 3, Corollary 4 und Example 5 konsistent referenziert. Im Manuskript kein Vorkommen von „Example 4“.
- CHANGELOG-v2.md, Einträge 17–23, stimmt mit den sieben Korrekturen überein. Eintrag 16 dokumentiert die ergänzte Literatursuche; diese wird hier auftragsgemäß nicht nochmals durchgeführt.
- Die Closure-Dokumentation stimmt hinsichtlich der XR-Maßnahmen mit dem Manuskript überein.
- Keine neu entstandene materielle Inkonsistenz im geprüften Bereich.

## 3. Abgleich §5 mit den Lean-Signaturen

Am festen Prüfstand wurden die Signaturen in CollatzLean/Transfer.lean sowie die Definitionen von Acomp/Ncomp direkt geprüft.

| Deklaration | Tatsächliche Aussage / Hypothesen | Bewertung der neuen Dokumentation |
|---|---|---|
| Csyr_eq_sum | Summenform für List ℕ, ohne Positivitätsannahme | korrekt |
| beta_compWord | beta(compWord a)=Csyr a bei positiven Listeneinträgen | korrekt |
| compWord_injective | Injektivität für zwei Listen positiver Blocklängen | korrekt |
| exists_compWord | Existenz einer positiven Liste für Wörter mit erstem Bit true | korrekt |
| dvd_beta_rotate | d∣Delta ω ⇒ Teilbarkeit invariant unter beliebiger Rotation | korrekt |
| double_count | d : ℤ, L,k : ℕ; allein d∣2^L−3^k; Produktidentität | korrekt |
| transfer | d,L,k : ℕ, k≥1 und ganzzahlige Teilbarkeit; L·Acomp=k·Ad | korrekt |
| Ncomp_mul | k≥1; L·Ncomp=k·Nat.choose L k | korrekt |
| equidistribution_comp | d : ℕ, NeZero d, Nat.Coprime 6 d, 0<a<b<1; ∃κ vor ∀L k, reelle Fehlerabschätzung mit Ncomp | korrekt |

Acomp und Ncomp zählen Mathlibs Composition L gefiltert nach c.length=k; Acomp zusätzlich nach ganzzahliger Teilbarkeit von Csyr c.blocks. Es sind geordnete positive Kompositionen, keine ungeordneten Partitionen. Die im Manuskript genannten Produktidentitäten entsprechen exakt den Signaturen. Für die gedruckten Parameter 1≤k≤L folgen die geschlossene Binomialform und die Quotientenform durch elementare Rechnung; es werden keine eigenen Lean-Deklarationen dafür behauptet. Die primitiven Transferteile sind ausdrücklich nicht formalisiert. Die Lean-Konstante wird aus dem bereits formalisierten Hauptsatz übernommen, nicht mit dessen gedruckter spektraler Konstante identifiziert.

Zusatzkontrolle: 24 in §5 genannte Collatz-Deklarationen extrahiert und mit AxiomReport.lean abgeglichen. Alle 24 stehen im Report; dieser enthält 34 #print axioms-Anweisungen. Der GitHub-Vergleich zwischen 4870b8b und dem Prüfstand weist keine Änderung an Lean-Quelltexten oder Toolchain aus.

## 4. Verifikationsgrenzen

Gelesen bzw. im Änderungsumfang abgeglichen: Manuskript und Abstract, Changelog-Einträge 16–23, Claude-Closure, LEAN_STATEMENTS.md, verification/2026-11-29_0015.json, Transfer.lean und AxiomReport.lean. Der Commitvergleich wurde über GitHub abgerufen.

Der Verifikationsrecord nennt CI-Run 46195656843 auf 3aee0ea, 34/34 Standardaxiome und erfolgreichen check_axioms.py. Der lokale Build wurde laut Record nicht wiederholt. Dieser Review bestätigt die Quelltextzuordnung und den unveränderten Lean-Code gegenüber dem Vorprüfstand, führt aber keinen eigenen Kernel-Build oder erneuten Axiom-Lauf aus. Die CI-Angaben werden als dokumentierte Verifikationsbefunde übernommen, nicht als selbst reproduzierte Ergebnisse.

Keine erneute Gesamtbegutachtung, keine neuen numerischen Experimente, keine umfassende Neuheitsprüfung, keine zusätzlichen Formalisierungen. Die Beurteilung von Paper 218 baut auf dem im vorangegangenen Cross-Review direkt gelesenen Originaltext v3 auf.

## 5. Zukünftige Forschung

Keine neuen Aufgaben im Rahmen dieser Abnahme. Die bereits getrennt dokumentierten optionalen Forschungsfragen bleiben außerhalb des Release-Scopes.

## 6. Abschluss

**FINAL_ACCEPT_WITH_EDITORIAL_NOTES**

Die Einreichung kann auf dem geprüften Stand erfolgen. Kein weiterer Korrekturzyklus erforderlich. Die beiden redaktionellen Hinweise E1 und E2 sind keine Einreichungsbedingungen. Paper und Lean-Code werden durch diesen Review nicht verändert.
