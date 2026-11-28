# Prüfung v20-rc4: Lean Stufe 5 und Abstract

Datum: 18. Oktober 2026. Grundlage: `collatz_v20rc4.zip` und `PRUEFAUFTRAG_v20rc4_2026-10-18.md`. Prüfung durch Codex; keine Begutachtung durch einen unabhängigen menschlichen Experten.

## Ergebnis

**Die neuen Lean-Aussagen entsprechen den angegebenen Paper-Aussagen im dokumentierten Umfang. Der tatsächliche Build und der Axiomtest sind bestanden. Die vorgeschlagene Abstract-Formulierung ist freigegeben.**

Es wurde kein mathematischer Fehler in den hier geprüften neuen Aussagen gefunden. Vor der Veröffentlichung empfehle ich eine Ergänzung der Liste nicht formalisierter Inhalte und kleinere redaktionelle Präzisierungen. Sie betreffen nicht die Gültigkeit der Formalisierung von Theorem 3.2.

## 1. Tatsächlich ausgeführte technische Prüfung

| Prüfung | Ergebnis |
|---|---|
| Archivintegrität | Alle 222 Einträge von `MANIFEST.sha256` stimmen; nach dem Build erneut geprüft |
| Lean | Offizielle Linux-Toolchain 4.35.0-rc4, Commit `c29b6dda4f7c20e3eeaa717c4e565663c5cfa364` |
| Mathlib | Festgelegter Commit `95142c9c4fdb4ff9632553901cfc82d5c84a8ad4` |
| `lake exe cache get` | Exit 0; 9013 offizielle Cache-Dateien geladen und entpackt |
| `lake build` | Exit 0; `Build completed successfully (2497 jobs).` |
| `lake env lean Axioms.lean` | Exit 0; genau 25 Axiomausgaben |
| Axiomabhängigkeiten | Jede der 25 Ausgaben enthält genau `[propext, Classical.choice, Quot.sound]` |
| Beweislücken | Kein `sorryAx` in der Axiomausgabe; kein `sorry` oder `admit` in den mathematischen Projektmodulen |
| Zusätzliche Vertrauensannahmen im Projekt | Keine eigenen `axiom`-Deklarationen, kein `native_decide`, kein `unsafe` in den mathematischen Projektmodulen gefunden |

Der Build erzeugt 43 Warnungen zu Imports, veralteten Namen und Stilfragen, aber keine Fehler und keine Warnung über Beweislücken. Ein warnungsfreier Build wurde nicht verlangt und wird hier nicht behauptet. Mathlib wurde aus dem offiziellen Cache verwendet; die Projektmodule wurden aus den gelieferten Quellen gebaut.

**Umgebungsbesonderheit:** In dieser Ausführungsumgebung funktioniert `/proc/self/exe`, während `/proc/<eigene PID>/exe` wegen der PID-Namensräume scheitert. Eine lokale `LD_PRELOAD`-Hilfe setzt ausschließlich den zweiten Selbstverweis auf den ersten um. Sie verändert weder Lean-Binärdateien noch Kernel, Mathlib oder Projektquellen. Damit konnte die offizielle Toolchain regulär gestartet werden.

## 2. Aussagen-Treue

| Paper und Lean | Urteil und relevante Grenzen |
|---|---|
| Theorem 3.2, primitive Variante: `equidistribution_prim` | Entspricht der Aussage. `∃ κ` steht vor `∀ L k`; κ hängt damit nur von d, a, b ab. Rechts steht tatsächlich `Nprim`, nicht die Zahl aller Wörter. |
| Definitionen `Nprim`, `Aprim`, `Primitive` | Zählen Wörter der Länge L mit k Einsen; `Aprim` verlangt zusätzlich d ∣ β. `Primitive` schließt Wiederholungen mit Exponent größer als 1 aus. Es werden keine Rotationsklassen gezählt. |
| Voraussetzungen von `equidistribution_prim` | Reelle Division k/L und ganzzahlige Teilbarkeit von 2^L−3^k sind korrekt. `[NeZero d]` folgt bereits aus `Nat.Coprime 6 d`. Das entfallende d ≥ 5 erlaubt zusätzlich d = 1; dort ist die Aussage trivial. Es entsteht keine Einschränkung gegenüber dem Paper. |
| Lemma 3.3: `trace_lattice_count` | Die Fixpunkt-Zählform stimmt: auf der Teilbarkeitsmenge p·A, außerhalb davon C(L,k). Die Voraussetzung ist eine ungerade Primzahl. |
| Kern von Lemma 3.3: `card_fixed_of_not_dvd` | Beweist genau einen Fixpunkt, wenn p ∤ Δ. Über dem Körper ist dann die entsprechende lineare Gleichung eindeutig lösbar. |
| Lemma 2.4: `rotation_dvd_iff` | Entspricht dem Text ohne zusätzliche Voraussetzung „d prim zu 6“. Die einzige Teilbarkeitsannahme ist d ∣ Δ. |
| Lemma 2.4: `gcd_rotation` | Beweist die Gleichheit des ggT nach einem zyklischen Shift. Durch endliche Iteration folgt die Konstanz auf jeder Rotationsklasse. Eine gesonderte Lean-Aussage über die gesamte Rotationsklasse ist dafür mathematisch nicht nötig. |
| Lemma 2.6: `gcd_power` und `beta_mul_Delta_power` | Beweisen Δ_u ∣ Δ_(u^m), die ganzzahlige Kreuzproduktform der rationalen Gleichheit und die ggT-Skalierung mit dem Absolutbetrag des Quotienten. Die explizite Voraussetzung u ≠ [] entspricht der positiven Grundwortlänge. Lean erlaubt zusätzlich m = 0 oder 1; das schwächt die Paper-Aussage nicht. |

Die Randfälle erzeugen keine inhaltsleere Formalisierung: Aus 0 < a ≤ k/L ≤ b < 1 folgen L > 0 und 0 < k < L. Falls `Nprim = 0`, sind auch die gezählten primitiven Treffer null.

Der primitive Beweis verwendet eine andere, gültige Abschätzung als das Paper: Nichtprimitive Wörter sind Wiederholungen; die Zahl der möglichen Grundwörter wird über eine elementare Binomialschranke kontrolliert. Daraus folgt exponentielle Kleinheit ihres Anteils, anschließend die Übertragung der bereits bewiesenen Gleichverteilung und die Behandlung endlich vieler kleiner L. Die Gegenüberstellung in `LEAN_STATEMENTS.md` beschreibt diesen Unterschied zutreffend.

**Wichtige Grenze bei Lemma 3.3:** Nur die Zählform gilt in Lean auch für p = 3. Daraus folgt keine formalisierte Erweiterung der Spurform auf dem Raum V auf p = 3. Die Gleichsetzung von Fixpunktzählung und Matrixspur sowie der Abzug des konstanten Unterraums bleiben unformalisiert. Die Status-Tabelle grenzt dies mit „fixed-point counting forms, not the trace forms“ richtig ab.

## 3. Dokumentation: konkrete Korrekturen

### Ergänzung der nicht formalisierten Inhalte

Die Listen in `lean/LEAN_STATEMENTS.md` und im Ergebnis von Stufe 5 in `LEAN_PLAN_2026-10-09.md` sind noch nicht vollständig. Es fehlt die Gitterstruktur aus Definition 2.1:

> Definition 2.1, Gitterteil: Die Definition von K_d als Kern des Homomorphismus ℤ² → (ℤ/dℤ)×, die Untergruppen- und Indexaussage [ℤ² : K_d] = |⟨2,3⟩| sowie die Definition von Λ_d als dessen Teil im Kegel sind nicht formalisiert. In Lean wird unmittelbar die äquivalente Teilbarkeitsbedingung für nichtnegative L und k verwendet.

Diese Ergänzung verhindert, dass die Benutzung der Teilbarkeitsbedingung mit einer Formalisierung der Gittertheorie verwechselt wird. Die aktuelle Status-Tabelle behauptet bereits keine pauschale Formalisierung von ganz Abschnitt 2; sie ist daher in diesem Punkt korrekt.

Die übrigen genannten Grenzen bleiben bestehen: der 2-adische Teil, die Größe primitiver Rotationsklassen, Baker und die daraus abgeleiteten Bedingungen, Korollar 3.4, die Zertifikate sowie die weiteren nicht formalisierten Korollare, das Belaga-Fenster, Bemerkungen, Vermutungen und Experimente.

### Zwei kleine redaktionelle Bereinigungen

1. Am Ende von `LEAN_STATEMENTS.md` steht der Hinweis zur Verwendung von a < b im Absatz über Lemma 3.3. Dieses Lemma hat keine Parameter a, b. Den Hinweis zu Theorem 3.2 verschieben. Beim Absatz zu Lemma 3.3 ausdrücklich „Zählform“ schreiben.
2. Im Kopfkommentar von `TraceLattice.lean` steht noch die stärkere Einschränkung „prime to 6“ zur Rotationsfolgerung. Sie aus dem Kommentar entfernen; die bewiesene Endfassung braucht sie nicht.

### Bemerkung 3.6 zu κ(d,a,b)

Die Beschreibung als Maximum von Spektralradien expliziter Matrizen über einem kompakten Ringbereich ist für die im Papierbeweis gewählte Konstante richtig. Numerische Approximation ist bei numerisch gegebenen a, b möglich. Ein endliches Winkelgitter allein liefert aber noch keinen zertifizierten Wert dieses Maximums.

Die Aussagen „no explicit bound … is known“ und „what is unknown is its dependence on d“ reichen als globale Literaturbehauptungen weiter als der hier geführte Nachweis. Präziser wäre:

> For each fixed d, the spectral constant used in Step 2 is the maximum of the normalised spectral radii of explicit (d−1)-dimensional matrices over a compact annulus and can be approximated numerically. No quantitative estimate for its dependence on d is established here; in particular, no bound separated from 1 uniformly in d is proved.

Damit wird auch klar, dass die spektral definierte Konstante aus dem Papierbeweis nicht mit der in Lean über Normschranken konstruierten Konstante identifiziert wird. Beide liefern die geforderte Existenz einer Konstanten kleiner als 1.

## 4. Abstract: freigegeben

Die vorgeschlagene Formulierung ist nach dem erfolgreichen Build, Axiomtest und Aussagenabgleich sachlich gerechtfertigt:

> We present a proof, formalised in Lean but not checked by an independent human expert, that for every fixed d≥5 prime to 6, …

Die Freigabe bezieht sich auf beide Aussagen von Theorem 3.2. Der formalisierte Beweis darf vom gedruckten Beweis abweichen; genau das wird in Einleitung, Status-Tabelle und Begleitdokument offengelegt. Die Formulierung behauptet keine Formalisierung des gesamten Papers. Die verbleibenden Dokumentationskorrekturen ändern diese Freigabe nicht.

Das Abstract wurde im Rahmen dieser Prüfung nicht verändert; geprüft und freigegeben wurde der vorgeschlagene Wortlaut.

## 5. Weitere Kontrollen und Reichweite

- `scripts/verify_certificates.py` wurde erfolgreich ausgeführt: Alle sieben angegebenen Tabellenuntergrenzen werden aus den gespeicherten ganzen Zahlen mit exakter rationaler Auswertung bestätigt. Dies prüft die Auswertung der gespeicherten Zählwerte, nicht deren erneute Erzeugung durch vollständige Enumeration.
- Das Paper wurde mit drei erfolgreichen LaTeX-Läufen neu gebaut: 22 Seiten; im letzten LaTeX-Lauf keine entsprechenden Layout- oder Referenzwarnungen. Die geänderte Status-Tabelle auf Seite 4 wurde gerendert und visuell geprüft; keine abgeschnittenen Zeilen oder Überläufe gefunden.
- Eine neue Vollberechnung der Experimente und eine neue vollständige Literaturprüfung waren nicht Gegenstand dieses Auftrags.
- Ein Vergleichsarchiv rc3 lag hier nicht vor. Deshalb wird die behauptete Bytegleichheit von `data/`, `scripts/` und `tables/` gegenüber rc3 nicht als unabhängig bestätigt ausgegeben. Der rc4-interne Manifesttest ist vollständig bestanden.

## 6. Prüfnachweis

SHA-256 des geprüften Archivs:

`79aee65a0fa464c67a457e7afd1d5765892126c24f21d77050abcf37d93ed2b4`

SHA-256 der neuen mathematischen Module:

- `Primitive.lean`: `40cd267a676e839d882d7cbae7da914804c455659edcf2f6f3f0b7601f1dadcd`
- `TraceLattice.lean`: `c2920e7a5f4fb7fa2b6cfdada65cdf5288abd0d447304afdc6a0bd0633458660`

Lokale technische Protokolle liegen im geprüften Arbeitsverzeichnis unter `audit/lean/build.log`, `audit/lean/axioms.log` und `lean/audit/lean/cache_get.log`. Sämtliche manifestierten Quellen sind nach der Prüfung unverändert.
