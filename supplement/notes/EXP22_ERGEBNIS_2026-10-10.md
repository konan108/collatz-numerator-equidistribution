# Experiment 22: Ergebnis (10. Oktober 2026)

**Lauf:** auf dem Rechner des Autors, 9. Okt. 2026, etwa 17:10–20:45 Uhr. Die Auswertung (`evaluate`) wurde am 10. Okt. nachgeholt, weil scipy fehlte; an den Rohdaten änderte das nichts.

**Nachrechnung:** Claude hat die Auswertung mit unverändertem Skript auf den gelieferten Rohdaten wiederholt. Die Zusammenfassung ist bitgenau identisch.

Prüfsummen (SHA-256, erste 16 Zeichen):

| Datei | Prüfsumme |
|---|---|
| stageA | 3c9300b00d01e024 |
| stageB | 7957ae92ec2004cc |
| families | a5ccf8e5ddd0873a |
| V1 | d630e8b6b15d0a94 |
| V3 | 03e33e0e7dba4677 |
| angles | 55bc215df04b6fc9 |
| norms | 68681059f01f66da |

## 1. Ergebnis nach der vorab festgelegten Regel

**Gesamturteil: „nicht interpretierbar“.**

| Prüfung | Ergebnis | Status |
|---|---|---|
| V1 | 0 Abweichungen > 0,005 | bestanden |
| V2 | alle 3396 d konvergiert; 124 Ersatzrechnungen mit n = 1200 | bestanden |
| V3 | größte Abweichung 0,0060 bei d = 2219 (p = 0,62 und p = γ) | **nicht bestanden** |

Die Einstufung je p ist unabhängig von der Gültigkeit für beide p „unklar“. Grund: Die Maxima der Dyadenbereiche steigen streng (p = γ: 0,803, 0,826, 0,833, 0,841), und K_large = 0,841 bei d = 8609 liegt knapp über K_small = 0,836. „Spricht dagegen“ trifft nicht zu.

**Folge nach §8 des Plans:** Experiment 22 kommt nicht ins Paper.

## 2. Ursache des V3-Fehlschlags (nachträglich ermittelt)

- Bei d = 2219 stammte der Hauptwert aus der Ersatzrechnung mit n = 1200 (Regel V2).
- Die V3-Kontrolle lief aber mit n = 300. Bei d = 2219 ist n = 300 bekanntermaßen nicht konvergiert; genau deshalb gab es die Ersatzrechnung.
- Mit n = 1200 stimmen beide Startvektoren bis auf 0,0001 überein (0,7135 und 0,7135 bzw. 0,7174 und 0,7174).

Der Fehlschlag ist also ein Fehler in der Umsetzung von V3 durch Claude: Die Kontrolle hätte dieselbe Schrittzahl wie der geprüfte Wert verwenden müssen. Er ist keine numerische Instabilität.

Das mechanische Urteil bleibt trotzdem bestehen. Selbst mit korrigiertem V3 wäre das Urteil „unklar“ gewesen; ein „stützt“ war in keinem Fall möglich.

## 3. Beobachtungen nach dem Lauf (explorativ, nicht vorab festgelegt, nicht belastbar)

*Fassung vom 10. Okt., 00:45. Präzisiert nach der Nachprüfung durch die zweite Instanz; die erste Fassung war an mehreren Stellen zu stark formuliert.*

1. **Typisches Niveau.** Bei p = γ liegt κ_new für die meisten d nahe 0,72–0,73.
   - Mediane der Primzahlen je Dekade: 0,7221 (10³), 0,7235 (10⁴), 0,7254 (10⁵), 0,7273 (10⁶).
   - Vergleichswert ist der Spektralradius einer Summe zweier „zufälliger“ Permutationen, √(1+r²)/(1+r) = 0,7309. Für p = 0,5 / 0,62 / 0,70 ergibt er 0,707 / 0,727 / 0,762; die Mediane über d > 2000 sind 0,695 / 0,719 / 0,757.
   - Dass sich die typischen Werte diesem Vergleichswert nähern, ist eine **Forschungshypothese**, kein Befund.
2. **Kurze gemeinsame Relationen.** Für jedes d aus Stufe A sei l_min die kleinste Länge l ≤ 60, für die es ein m ≤ l mit 2^l ≡ 3^m (mod d) gibt.
   - Bei den 25 größten κ_new (p = γ) ist l_min ≤ 32 in 24 Fällen; im 25. Fall ist l_min = 36. In ganz Stufe A gilt l_min ≤ 32 nur für 808 von 3332 d (24 %).
   - Gruppiert nach l_min/log₂d fallen Median, 90-%-Quantil und Maximum von κ_new mit wachsendem Verhältnis:

     | l_min/log₂d | Anzahl | Median | 90 %-Quantil | Maximum |
     |---|---|---|---|---|
     | < 1,5 | 208 | 0,733 | 0,773 | 0,836 |
     | 1,5–2 | 219 | 0,729 | 0,764 | 0,841 |
     | 2–3 | 430 | 0,726 | 0,750 | 0,810 |
     | 3–5 | 821 | 0,723 | 0,737 | 0,765 |
     | ≥ 5 (oder keine Relation bis 60) | 1654 | 0,722 | 0,730 | 0,754 |

   - Das ist eine beschreibende Gruppierung mit einer nachträglich gewählten Vergleichsgröße. Ein Zusammenhang ist nicht geprüft.
3. **Familie F3** (d = \|2^a − 3^b\|), vollständig bei p = γ:

   | d | 5 | 13 | 17 | 139 | 295 | 1631 | 3299 | 6487 | 7153 | 46075 | 502829 | 588665 | 2428309 |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|---|
   | κ_new | 0,836 | 0,770 | 0,699 | 0,745 | 0,742 | 0,748 | 0,774 | 0,791 | 0,765 | 0,794 | 0,810 | 0,826 | 0,832 |

   - Die Folge steigt ab d = 17 insgesamt an, aber nicht monoton (Rückgänge bei 295 und 7153).
   - Das größte Mitglied (0,832) liegt unter dem Wert bei d = 5 (0,836).
   - F1 und F2 bleiben bei etwa 0,72.
4. **Einordnung.** Die Daten zeigen keine Annäherung der Maxima an 1. Eine gleichmäßige Schranke bleibt ebenso offen wie ihr Scheitern. Vertretbar ist nur diese Aussage: **Kurze gemeinsame Relationen 2^l ≡ 3^m (mod d) sind ein vielversprechender Kandidat zur Erklärung erhöhter Spektralradien und sollten gezielt untersucht werden.**

Diese Beobachtungen sind nach dem Lauf entstanden. Sie dürfen nur Anlass für ein neues, vorab festgelegtes Experiment sein, nicht dessen Ergebnis.

**V3-Diagnose (nachträglich).** In `data/exp22_V3_diagnosis.json` stehen beide Startvektoren bei d = 2219 mit n = 300 und mit n = 1200.

| | n = 300 | n = 1200 |
|---|---|---|
| p = 0,62 | 0,70808 / 0,70776 | 0,71349 / 0,71352 |
| p = γ | 0,71158 / 0,71132 | 0,71737 / 0,71741 |

Mit n = 1200 stimmen beide Startvektoren also bis auf 0,0001 überein. Bei n = 300 ist der Unterschied zwischen dem vollen und dem späten Fenster (0,005–0,006) der Grund, warum für dieses d die Ersatzrechnung lief.

## 4. Abgleich mit der Nachprüfung durch die zweite Instanz (10. Okt.)

Die zweite Instanz hat die Kennzahlen aus den Rohdaten nachgerechnet:
- V3: 0,005739 bei p = 0,62 und 0,006045 bei p = γ, beide bei d = 2219.
- K_small und K_large: 0,8326 / 0,8374 bei p = 0,62 und 0,8359 / 0,8413 bei p = γ, die großen Werte bei d = 8609.
- Gesamturteil: „nicht interpretierbar“; ohne den V3-Fehler „unklar“.

Das stimmt mit dieser Auswertung überein.

Zu ihren offenen Punkten:

1. **Erweitertes Winkelgitter und V1 bei d > 300 nur für p = γ.** Beides steht in Fassung 2 des Plans (§2 und §3). Sie wurde vor dem Hauptlauf im Laufpaket `exp22_run.zip` ausgeliefert. Die zweite Instanz hatte offenbar nur Fassung 1 vorliegen.
2. **Plan und Skripte fehlten in ihrem Paket.** Der Autor hatte nur `data/` weitergegeben. Die Fassungen, nach denen gerechnet wurde:

| Datei im Laufpaket | SHA-256 (erste 16 Zeichen) |
|---|---|
| `EXP22_PLAN_2026-10-09.md` (Fassung 2) | 989da54796d7a848 |
| `scripts/exp22_run.py` | 3f68c23ac9649cf7 |
| `scripts/exp22_kappa.py` | 0ebfc64f7e0bde78 |

Die Skripte sind identisch mit denen im Archivordner `scripts/`.

## 5. Abschluss und Anforderungen an ein mögliches Folgeexperiment 22b (Stand 10. Okt., 00:45)

**Abschluss.** Die zweite Instanz stimmt zu: Das Urteil ist „nicht interpretierbar“, nichts kommt ins Paper. Die ergänzten Daten stützen die V3-Diagnose (Vergleich unterschiedlicher Iterationszahlen). Die Hypothesen bleiben offen.

**Vergleichswert.** √(1+r²)/(1+r) mit r = p/(1−p) ist dasselbe wie √(p² + (1−p)²); bei p = γ ergibt das 0,73095. Der Wert ist eine Heuristik, kein hergeleiteter Grenzwert.

**Hypothesen für 22b:**
- **H1:** Typische Spektralradien nähern sich mit wachsendem d dem Vergleichswert. „Typisch“ muss vorab definiert werden (z. B. Median der Primmoduln je Größenbereich). Eine „Annäherung“ braucht eine vorab festgelegte Trendprüfung.
- **H2:** Kurze gemeinsame Relationen 2^l ≡ 3^m (mod d) mit 1 ≤ m ≤ l hängen mit erhöhten Spektralradien zusammen. Fälle mit m = 0 (kleine Ordnung von 2) werden getrennt betrachtet. Geprüft werden zunächst Zusammenhang und Vorhersagekraft, keine Ursache.
  - Hinweis: Die l_min-Auswertung in §3 hat m = 0 noch mitgezählt; das wird in 22b getrennt.

**Anforderungen an 22b:**
1. Die Daten von Experiment 22 dienen nur zur Entwicklung der Hypothesen. Bestätigt wird an bisher nicht berechneten Moduln.
2. Stichprobe, Vergleichsgrößen, Ausreißerschwelle und Entscheidungsregeln werden vorab festgelegt.
3. Für H2 werden die Größe von d und die einzelnen Ordnungen von 2 und 3 als alternative Erklärungen berücksichtigt.
4. Festgelegt werden auch Winkelauflösung, Konvergenzkontrollen und Startvektorvergleich. Verglichene Werte werden mit identischen Iterationszahlen berechnet.
5. Plan, Skripte, Rohdaten und nachträgliche Diagnosen werden gemeinsam archiviert.

**Folgen für das Paper:** Nur bei erfolgreicher Bestätigung kommt eine klar begrenzte numerische Observation hinein. Aussagen über einen Grenzwert, eine Ursache oder eine gleichmäßige Schranke brauchen mehr Evidenz oder einen Beweis.
