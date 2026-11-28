# Experiment 22b: Ergebnis (10. Oktober 2026)

**Lauf:** auf dem Rechner des Autors in der Nacht zum 10. Okt.; Hauptrechnung bis 04:32, V1 und Auswertung um 05:00. Summe der Rechenzeiten aller Aufgaben: 27,5 CPU-Stunden.

**Nachrechnung:** Claude hat `evaluate` mit unverändertem Skript auf den gelieferten Rohdaten wiederholt. Die Zusammenfassung ist bitgenau identisch.

**Prüfsummen** (SHA-256, erste 16 Zeichen):

| Datei | Prüfsumme |
|---|---|
| `exp22b_moduli.json` | 9001056e8d74900a (wie im Plan) |
| `exp22b_main.jsonl` | d4a2d3fa3fb8bbe2 |
| `exp22b_V1.jsonl` | f4bb15513fb84b42 |
| `exp22b_summary.json` | f5c5d7f1690a9cd8 |
| Skript `exp22b_run.py` | ab10645c0d09a321 (wie im Laufpaket) |

## 1. Gültigkeit

| Prüfung | Ergebnis | Status |
|---|---|---|
| V1 | 0 von 20 Abweichungen > 0,005 | bestanden |
| Konvergenz | alle 275 Moduln konvergiert; 9 Werte stammen aus der Ersatzrechnung mit n = 2400 | bestanden |
| Startvektor (V3), gleiche Schrittzahl | größte Abweichung 0,0008 | bestanden |
| Ausschlüsse | keine | bestanden |

**Ergebnis gültig.**

## 2. Urteile nach der vorab festgelegten Regel

**H1: „unklar“.** Die Mediane der Residuen κ_new − 0,7310 fallen über die vier Bereiche monoton im Betrag:

| Bereich | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Median des Residuums | −0,0084 | −0,0071 | −0,0058 | −0,0054 |

- Erfüllt ist |r₄| ≤ |r₁| − 0,002.
- Verfehlt ist |r₄| ≤ 0,005, knapp (0,0054).
- Nach §8 des Plans kommt deshalb nichts ins Paper.

**H2: „stützt“.**
- In 60 von 87 Paaren hat die Primzahl mit kurzer Relation das größere κ_new.
- Median der Differenz: 0,029; einseitiger Vorzeichentest p = 2,6·10⁻⁴.
- Beschreibend: Das Residuum liegt in Gruppe S im Median bei +0,023 (Maximum +0,106), in Gruppe C im Median bei −0,007 (Maximum +0,006). AUC von l*/log₂p für „Residuum ≥ 0,02“: 0,82.

## 3. Umgesetzte Textfolgen (v20-Entwurf)

- **Neue Observation 3.4** in `sections_v19/fixed.tex`: der vorab festgelegte Satz zu H2, mit allen Einschränkungen.
  - Es handelt sich um einen Zusammenhang, keine Ursache.
  - Die Werte sind Gittermaxima.
  - Über eine gleichmäßige Schranke wird nichts gesagt.
  - Dazu ein Satz zu Experiment 22: an einer Gültigkeitsprüfung gescheitert, archiviert.
- Die Zahlen kommen aus `scripts/make_exp22b_numbers.py` und stehen in `tables/numbers_exp22b.tex`.
- Neue Zeile in der Status-Tabelle.
- H1 kommt nicht ins Paper.

## 4. Nachträgliche Beobachtungen (explorativ, nicht vorab festgelegt)

1. **Richtung der Relation.** Innerhalb von S hängt die Differenz D kaum von l*/log₂p ab (Spearman −0,14). Sie hängt aber stark davon ab, wie nahe die Richtung m/l der kürzesten Relation an p = γ liegt (Spearman zwischen D und \|m/l − γ\|: −0,73).
   - Die 27 Paare ohne Erhöhung haben fast alle Relationen mit m/l weit weg von γ, zum Beispiel (18,1), (17,4), (28,28), (23,22).
   - Das passt zur Heuristik: Wörter der Zusammensetzung (l,m) wirken modulo p als Translationen, und ihr Gewicht ist bei r = γ/(1−γ) am größten, wenn m/l ≈ γ.
   - Das ist eine Hypothese für ein späteres Experiment, nicht mehr.
2. **Typisches Niveau.** Die Residuen bei p = 0,50 (R1/R2: −0,011/−0,011) und p = 0,70 (−0,004/−0,004) zeigen dieselbe Größenordnung. Sie weisen nicht eindeutig auf eine Annäherung an 0 hin.
3. **F3-Fortsetzung.** d = \|2^27 − 3^17\| = 5077565 ergibt κ_new = 0,801, also weniger als die beiden vorigen F3-Mitglieder (0,826 und 0,832).

## 5. Nachtrag zur Offenlegung von Experiment 22

Das Paper enthielt schon vor Experiment 22 in Bemerkung `rem:reach` Werte aus **Experiment 9**: κ_d für Primzahlen bis etwa 2400 und zusammengesetzte d ≤ 700, mit Werten zwischen 0,70 und 0,84. Diese Vorkenntnis hätte in §7 des Plans von Experiment 22 genannt werden müssen; sie fehlte dort.

Für 22b ist sie ohne Belang: Alle Moduln von 22b sind ≥ 10⁴.

## 6. Reproduktionsprüfung durch die zweite Instanz (10. Okt., 07:30) und Folgen

Der Bericht liegt bei: `EXP22B_REPRODUKTIONSPRUEFUNG_2026-10-10.md`.

**Was die zweite Instanz bestätigt hat:**
- Integrität aller Dateien; Modulliste bytegleich neu erzeugt; Auswertung identisch.
- Operator und Fourier-Darstellung: dichte Eigenwerte in einer eigenen Basis stimmen auf 10⁻¹⁴.
- 10 Paare mit eigenem Code nachgerechnet: alle behalten ihr Vorzeichen.

**Neuer Befund:** Bei Primzahlen **ohne** Ausreißer-Eigenwert schwanken die Werte der Potenziteration mit der Schrittzahl um bis zu etwa 0,007, und zwar nicht monoton. Beispiel: d = 358879 ergibt 0,7280 bei 600 Schritten, 0,7207 bei 2400 und 0,7225 bei 4800. Die Tests „full gegen late“ und „zweiter Startvektor“ fangen das nicht ab.

**Erklärung (Claude, explorativ, an zwei dichten Spektren geprüft):**
- Bei d = 2003, ohne kurze Relation, liegen 112 von 2002 Eigenwerten innerhalb von 0,004 unter dem größten Betrag (0,7238). Der Spektralradius sitzt am Rand einer dichten Eigenwertwolke ohne Lücke.
- Die Potenziteration konvergiert dort langsam und schwankt. Das betrifft alle Kontrollen und die nicht erhöhten S-Primzahlen. Vermutlich erklärt es auch einen Teil des negativen Residuums bei H1.
- Bei d = 2699, mit der Relation (18,14), haben die größten Eigenwerte 18-fach denselben Betrag (0,825), deutlich getrennt vom Rest (nächster Betrag 0,770).
  - Das passt genau zum vermuteten Mechanismus: Wörter der Länge l = 18 wirken als Translationen. M^18 hat dann einen Ausreißer, und M hat dessen 18 Wurzeln.
  - Solche getrennten Ausreißer konvergieren stabil, und die großen Differenzen wurden ja auch reproduziert.

**Folge für H2:**
- Das mechanische Urteil „stützt“ bleibt nach der vorab festgelegten Regel bestehen.
- Die Zahl „60 von 87“ enthält aber Paare, deren Differenz unter der numerischen Auflösung liegt: 8 positive Paare unter 0,005, 11 unter 0,01, und 21 negative Paare mit Betrag unter 0,005. Keine Differenz ist kleiner als −0,0081.
- Belastbar ist nur der Teil der Paare mit großen Differenzen.

**Paper:** Observation 3.4 bleibt im Entwurf, wird aber vor v20 nicht freigegeben, bevor die Robustheitsprüfung (Vorschlag 22b-R) vorliegt oder die Einschränkung ausdrücklich in den Text aufgenommen ist.
