# Nullmodell-Projekt – Festlegung vor Beginn (8. Oktober 2026)

Dieses Dokument wird vor jeder Implementierung und Rechnung festgelegt. Änderungen danach werden mit Datum und Grund unten angehängt; die ursprüngliche Fassung bleibt stehen.

## 1. Frage

Reicht die Kongruenz modulo q allein – bei sonst möglichst zufälliger Abbildung –, um die Bahnstatistik von T_q zu reproduzieren, nämlich die Größe von ρ/√q und sein Wachstum zwischen q ≈ 10^4 und q ≈ 10^7?

## 2. Ausgangslage

- Exp. 18/19: In vier Familien mit **paarweiser** Vertauschung (Partner im Abstand 2s, s = q bzw. s ≠ 0 mod q) gehen langer Zyklus-Überschuss und Wachstum mit der Kongruenz. Die Aussage gilt nur für diese spezielle, schwache Randomisierung (jeder Punkt hat genau zwei mögliche Bilder).
- Ziel hier: die Randomisierung schrittweise **verstärken**, bei unveränderter Kongruenzeigenschaft, und prüfen, ob der Befund stabil bleibt.

## 3. Modelle

Gerade y: y ↦ y/2 in allen Modellen. Ungerade y: das Bild ist T_q(y) + 3s·j mit einer ganzen Zahl j, wobei

- s = q („Kongruenz erhalten"; das Bild ist ≡ T_q(y) mod 3q, also ≡ 3y/2 mod q und gleiche Restklasse mod 3),
- s = q+1 bzw. q+2, je nachdem, welches nicht durch 3 teilbar ist („Kongruenz gebrochen"; gleiche Restklasse mod 3, gleiche Größenverteilung der Verschiebung).

Die Zahl j wird auf zwei Arten gewählt, mit einem Breitenparameter J ≥ 1:

- **unabhängig** („nicht injektiv"): j gleichverteilt in {−J, …, J}, für jedes y einmal fest gewürfelt; Bilder ≤ 0 werden durch j = 0 ersetzt.
- **Permutation** („injektiv"): Die ungeraden Zahlen werden in Gruppen y, y+2s, y+4s, … zerlegt; innerhalb von Blöcken aus 2J+1 aufeinanderfolgenden Gruppenmitgliedern werden die Bilder durch eine zufällige, fest gewürfelte Permutation vertauscht. Jeder Punkt erhält damit ein Bild aus einem Fenster der Breite etwa ±J·3s, und der ungerade Zweig bleibt injektiv.

Daraus vier Modelle je J:

| Modell | Kongruenz | ungerader Zweig |
|---|---|---|
| A | erhalten | unabhängig (nicht injektiv) |
| B | gebrochen | Permutation (injektiv) |
| C | erhalten | Permutation (injektiv) |
| D | gebrochen | unabhängig (nicht injektiv) |

Breiten: **J ∈ {1, 4, 16}**. J = 1 entspricht ungefähr den Familien aus Exp. 18/19; größeres J heißt stärkere Randomisierung bei gleicher Struktur.

Kontrollen: J = 0 muss T_q exakt reproduzieren (alle Modelle); Modell D mit J = 16 sollte nahe bei der voll verwürfelten Abbildung aus Exp. 16/19 liegen (ρ/√q ≈ 3,5–3,8); ein Abweichen wird berichtet, nicht korrigiert.

## 4. Messung

- Größen je q: mittlere μ, λ, ρ über 20 000 Startwerte (alle, falls q ≤ 80 000), wie Exp. 19; C-Programm, 128 Bit, Überlauf- und Schrittzähler.
- Bereiche: q ≈ 1,1·10^4, 1,7·10^5, 2,7·10^6, 1,1·10^7 (vier der sechs Bereiche aus Exp. 19), je 100 **neue** Primzahlen (keine aus Exp. 16–19), neue Seeds.
- Vergleichswert T_q: aus denselben Primzahlen mitgerechnet.
- Unsicherheit: Standardfehler über die Primzahlen; Vergleich mit T_q gepaart (gleiches q).

## 5. Vorab festgelegte Auswertung

Für jedes Modell M und jedes J:

- **Größe:** Verhältnis R_M = (Mittel ρ/√q unter M) / (Mittel ρ/√q unter T_q) in jedem Bereich, mit gepaartem Standardfehler.
- **Wachstum:** G_M = (ρ/√q im größten Bereich) − (ρ/√q im kleinsten Bereich), verglichen mit G_T für T_q.

Kriterien:

- M **reproduziert T_q**, wenn in allen vier Bereichen |R_M − 1| ≤ 0,15 und G_M ≥ 0,5·G_T.
- M **reproduziert T_q nicht**, wenn in mindestens zwei Bereichen R_M < 0,7 oder G_M ≤ 0,25·G_T.
- Alles dazwischen: **unklar**.

## 6. Folgen für den Text (vorab festgelegt)

| Ergebnis | Änderung im Paper |
|---|---|
| A und C reproduzieren T_q für alle J, B und D nicht | Ergänzung: „In the null models of Experiment 21, which keep only the congruence and are otherwise random, the orbit statistics of T_q are reproduced; models that break the congruence are not." Abstract: „suggest" bleibt. |
| Nur C reproduziert (A nicht) | Ergänzung: Kongruenz und Injektivität sind gemeinsam nötig; Zuordnung im Text entsprechend umformulieren. |
| Effekt verschwindet mit wachsendem J auch bei A und C | Abschwächung: Der Befund aus Exp. 18/19 hängt an der schwachen Randomisierung; Remark 5.13 und Abstract-Satz werden zurückgenommen bzw. auf „in weakly perturbed maps" eingeschränkt. |
| unklar | keine Änderung der Aussagen; Exp. 21 wird nur als ergänzende Beobachtung berichtet. |

## 7. Budget und Abbruch

- Höchstens drei Arbeitssitzungen (Implementierung, Prüfung, Auswertung) und ein Hauptlauf beim Autor von höchstens etwa zwei Stunden.
- Vor dem Hauptlauf: Selbsttest (J = 0 ≡ T_q; Injektivität der Permutationsmodelle auf Stichproben geprüft; Kongruenz in A und C an jedem gefundenen Zyklus geprüft: 2^L ≡ 3^k mod q).
- Abbruch ohne Ergebnis, wenn Implementierung oder Selbsttest nach der zweiten Sitzung nicht sauber sind; dann bleibt der Text unverändert.

## 8. Nicht Ziel

Keine Herleitung, keine Vergrößerung des Zensus, keine weiteren Modellvarianten außerhalb dieser Festlegung.

## Änderungsprotokoll

### Änderung 1 – 8. Oktober 2026 (vor jeder Implementierung und Rechnung)

**Grund:** Review `REVIEW_V19_FREEZE_NULLMODELL_2026-10-08.md` (Autor, 8. Okt. 2026). In der ursprünglichen Definition unterscheiden sich die unabhängige Variante und die Permutation nicht nur in der Injektivität. Sie haben auch verschiedene Verschiebungsverteilungen. Ursache ist die Rücksetzregel: bei J = 16 bleibt für Startwerte y < q das Bild mit Wahrscheinlichkeit 17/33 bzw. 1/33 unverändert. Ein Unterschied A/C oder B/D wäre damit nicht der Injektivität zuzuordnen. Außerdem waren Frage und Textfolgen zu weit gefasst, und die Kriterien berücksichtigten weder Unsicherheit noch Überschätzung.

Die Abschnitte 1, 3, 5, 6 und 7 werden wie folgt **ersetzt bzw. ergänzt**. Abschnitt 2, das Budget (§7, erster Punkt) und §8 bleiben, ebenso vier Modelle, J ∈ {1, 4, 16} und vier q-Bereiche.

#### zu §1 – Frage (ersetzt)

> Bleibt der beobachtete Zusammenhang zwischen Kongruenzerhalt und Bahnstatistik bei stärkerer Blockrandomisierung bestehen, wenn die Einpunkt-Verteilungen innerhalb jeder Injektivitäts-Gegenüberstellung identisch sind?

Alle Modelle behalten die Halbierung gerader Zahlen, die Restklasse der ungeraden Bilder modulo 3, den affinen Grundverlauf und eine blockweise begrenzte Verschiebung. Das Experiment ist daher ein **Robustheitstest innerhalb dieser Familien**. Es prüft nicht, ob „Kongruenz allein genügt“. Die Formulierung „otherwise random“ entfällt.

#### zu §3 – Modelle (ersetzt)

Gerade y ↦ y/2 in allen Modellen. Der Parameter s ist wie in Exp. 18/19 gewählt: s = q (Kongruenz erhalten), sonst s = q+1 oder q+2, je nachdem, welches nicht durch 3 teilbar ist (Kongruenz gebrochen).

**Blöcke** (für jedes s und J, dieselben für beide Auswahlarten):
- a = y mod 2s (für ungerades y automatisch ungerade, 0 < a < 2s), n = ⌊y/2s⌋, also y = a + 2sn;
- m = 2J+1, Blocknummer b = ⌊n/m⌋, Position i = n mod m;
- Quellen im Block: u_t = a + 2s(bm+t), t = 0, …, m−1; Kandidatenbilder z_t = T_q(u_t) = (3u_t+q)/2.

**Auswahl:**
- **unabhängig (A, D):** t = H(y) mod m, mit einem festen Hash H von (y, Seed). Das Bild ist z_t.
- **Permutation (C, B):** Für jeden Block wird eine feste, gleichverteilte Permutation π gezogen (Fisher–Yates, initialisiert mit einem Hash von (u_0, Seed)). Das Bild ist z_{π(i)}.

Damit hat jeder Quellpunkt in beiden Varianten exakt dieselbe Bildverteilung, nämlich gleichverteilt auf {z_0, …, z_{m−1}}. Die Varianten unterscheiden sich nur in den Abhängigkeiten zwischen den Quellen und in der Injektivität. Alle Bilder sind positiv; die **Rücksetzregel entfällt**. Durch 3 teilbare Quellen liegen ebenfalls in den Blöcken. Der ungerade Zweig der Permutationsvariante ist global injektiv, weil T_q auf ungeraden Zahlen injektiv ist und nur innerhalb disjunkter Blöcke umgeordnet wird.

- Für s = q gilt z_t ≡ T_q(y) (mod 3q), also 2F(y) ≡ 3y (mod q).
- Für beide s bleibt die Restklasse modulo 3 erhalten.
- Die Verschiebung z_t − T_q(y) = 3s(t−i) liegt zwischen −2J·3s und 2J·3s; bei J = 16 gibt es 33 Kandidaten und eine maximale Verschiebung von 32·3s. Die Angabe „±J·3s“ in §3 war ungenau.
- J = 0 ist T_q. J = 1 ist eine Dreierblock-Randomisierung, **kein** Nachbau der Paarfamilien aus Exp. 18/19.

Die Modelltabelle (A–D) bleibt.

**Kontrolle „D bei J = 16 ≈ 3,5–3,8“ entfällt als Prüfbedingung.** D hat eine andere Störungsgröße als die randomisierte Abbildung aus Exp. 16/19. Der Wert wird nur beschreibend berichtet.

**Zusatz (beschreibend, kein Kriterium):** Für q ≡ 1 (mod 6) ist s = q+1 gerade, für q ≡ 5 (mod 6) ist s = q+2 ungerade; die Verschiebung 3s ändert also nur im zweiten Fall die Parität des Bildes. Eine nachträgliche Aufteilung von Exp. 19 nach q mod 6 zeigt bei den gebrochenen Familien keinen erkennbaren Unterschied. Beispiel F01: 6,9–7,5 gegen 6,8–7,5 je Bereich. Diese Prüfung kam nach Vorliegen der Daten und ist daher nur beschreibend. In Exp. 21 wird die Aufteilung nach q mod 6 für B und D ebenfalls nur beschreibend berichtet.

#### zu §4 – Messung (präzisiert)

- **Bereiche:** nominal 10 000, 160 000, 2 560 000, 10 240 000. Je 100 Primzahlen: jede 5. Primzahl ab 1,13·Bereich, ohne alle Primzahlen aus Exp. 16–19.
- **Startwerte:** ungerade y < q mit 3 ∤ y, höchstens 20 000, ausgewählt durch denselben Hash wie in Exp. 19 (hängt nur von q ab). Damit sind die Startwerte für alle Modelle, alle J und T_q **identisch**.
- **Seeds:** Haupt-Seed 2110081 (vorab festgelegt, nicht in Exp. 16–19 verwendet). Der Seed je (Modell, J, q) wird daraus durch einen Hash abgeleitet. Primzahlen, Seeds und Konfiguration werden vor dem Hauptlauf in `data/exp21_config.json` gespeichert.
- **Determinismus:** Die Abbildung ist fest. Gleiches y, q, Modell, J und Seed ergibt unabhängig von Besuchsreihenfolge, Prozesszahl und Neustart dasselbe Bild. Ein Permutations-Cache darf nur Laufzeit sparen und das Ergebnis nicht ändern.
- **Läufe:** 400 q × 13 Abbildungen (12 Modell/J-Paare und T_q) = 5200 Läufe.
- **Schrittlimit:** 10^8 Schritte je Bahn; Überlaufgrenze 2^120.

#### zu §5 – Auswertung (ersetzt)

Bezeichnungen:
- X = ρ/√q je q.
- Bereichsmittel sind arithmetische Mittel über die Primzahlen.
- R_M(Bereich) = Mittel X unter M / Mittel X unter T_q. R ist der Quotient der Mittel, nicht das Mittel der Quotienten.
- G = Mittel X im größten Bereich − Mittel X im kleinsten Bereich. Es ist eine Endpunktdifferenz und bestätigt kein Wachstumsgesetz.

**Unsicherheit:** 2000 Bootstrap-Stichproben, innerhalb jedes Bereichs über die q gezogen. Für ein gezogenes q werden alle Modelle, J und T_q gemeinsam übernommen (gepaart). Startwerte sind keine unabhängigen Einheiten. Angegeben werden 95-%-Perzentil-Intervalle.

**Primäre Einstufung je Modell/J:**
- **reproduziert T_q:** Alle vier R-Intervalle liegen vollständig in [0,85; 1,15], und die Untergrenze des Intervalls von G_M − 0,5·G_T ist ≥ 0.
- **reproduziert T_q nicht:** In mindestens zwei Bereichen liegt das R-Intervall vollständig unter 0,70 oder vollständig über 1,30, oder die Obergrenze des Intervalls von G_M − 0,25·G_T ist ≤ 0.
- **unklar:** alle übrigen Fälle.
- **Voraussetzung G_T:** Schließt das Intervall von G_T die 0 ein, gilt das Wachstumskriterium als unklar. Dann wird kein Wachstumsanteil interpretiert, und „reproduziert“ ist ausgeschlossen. „Nicht reproduziert“ über das Größenkriterium bleibt möglich.

Die Schwellen 15 % und „halbes Wachstum“ sind praktische, vorab gewählte Margen, keine hergeleiteten Grenzen. **Kalibrierung mit Altdaten (Exp. 19, nicht Exp. 21):**
- F11/T_q in den vier Bereichen 1,214; 1,179; 1,063; 1,050, mit 83 % des Endpunktwachstums. F11 würde die 15-%-Marge verfehlen, obwohl ein klarer Kongruenz-Effekt besteht.
- F10/T_q: 1,023; 0,927; 0,989; 0,974, mit 91 % des Endpunktwachstums.

Die Marge wird trotzdem **nicht** erweitert. „Reproduziert“ bedeutet strenge Größenübereinstimmung, nicht bloß einen Kongruenz-Effekt.

**Sekundär, vorab festgelegt (Kongruenz-Kontrast):** gepaarte Differenzen K_inj = X_C − X_B und K_mer = X_A − X_D je Bereich und J, mit Bootstrap-Intervallen.
- Der Kontrast heißt **erhalten**, wenn bei einem J die Intervalle in allen vier Bereichen > 0 sind.
- Er heißt **verschwunden**, wenn in mindestens zwei Bereichen das Intervall 0 enthält oder < 0 ist.
- Sonst ist er **unklar**.

Das ist keine Ersatz-Einstufung für „reproduziert T_q“. Es misst direkt den Zusammenhang aus der Frage in §1.

Berichtet werden alle 12 Modell/J-Ergebnisse vollständig, mit Punktschätzern und Intervallen, sowie D bei J = 16 im Vergleich zur randomisierten Abbildung (beschreibend). Die Regel arbeitet mit punktweisen Intervallen und garantiert keine familienweite Fehlerrate. Es werden keine Signifikanzbehauptungen gemacht.

#### zu §6 – Folgen für den Text (ersetzt)

**Allgemein:**
- Bei unklaren oder nicht auswertbaren Ergebnissen gibt es keine bestätigende Formulierung.
- Exp. 18/19 bleiben in jedem Fall für ihre Familien gültig.
- Der Abstract-Satz wird nur in den unten genannten Fällen geändert.

| Ergebnisbild | Text |
|---|---|
| A und C reproduzieren T_q für alle J; B und D reproduzieren nicht für alle J | Ergänzung in §5.4: „Within the tested block-randomised families, models preserving the congruence modulo q met the predefined agreement criteria, whereas the corresponding models breaking it did not. This supports the robustness of the association within these families; it does not establish that congruence alone determines the orbit statistics." Abstract unverändert. |
| Wie oben, aber nur für einen Teil der J (z. B. J = 1, 4), bei größerem J unklar oder nicht reproduziert | Gleicher Satz, eingeschränkt auf die betroffenen J; dazu: „at the strongest tested perturbation (J = …) the criteria were not met.“ |
| Nur C reproduziert (A nicht, B und D nicht) | „In the tested families only the model that preserves both the congruence and injectivity met the predefined criteria.“ Keine Aussage über allgemeine Notwendigkeit. |
| Nur A reproduziert (C nicht) | Entsprechend für „congruence-preserving, non-injective“. Keine Aussage über eine Rolle der Injektivität. |
| Ein Modell mit gebrochener Kongruenz (B oder D) reproduziert T_q für mindestens ein J | Die Kongruenz-Zuordnung ist in diesen Familien nicht robust. Der Abstract-Satz („… suggest a role of the congruence structure“) wird auf „in weakly perturbed families (Exp. 18/19)“ eingeschränkt, und das Ergebnis wird berichtet. |
| Kein Modell reproduziert T_q, Kongruenz-Kontrast bei allen J erhalten | „None of the block-randomised models met the strict agreement criteria; within each injectivity comparison, the congruence-preserving model nevertheless had larger ρ/√q in all ranges.“ Abstract unverändert. |
| Kongruenz-Kontrast bei größerem J verschwunden | Die übergreifende Interpretation (Remark zu Exp. 18/19 und Abstract-Satz) wird auf schwache Störungen begrenzt: „the association was not observed under stronger block randomisation (J = …)“. Exp. 18/19 bleiben gültig. |
| alles unklar | Keine Änderung der Aussagen; Exp. 21 erscheint als ergänzende Beobachtung mit allen Zahlen. |
| ein Modell/J nicht auswertbar (siehe §7) | Wird als nicht auswertbar gemeldet und erhält keine bestätigende Einstufung. Die übrigen Zeilen gelten für die auswertbaren Modelle/J. |
| Kombinationen, die keine Zeile genau trifft | Es gilt jeweils die vorsichtigste zutreffende Zeile. Bestätigende Sätze nur für Modelle/J, die selbst „reproduziert“ erreichen. |

#### zu §7 – Prüfungen und Abbruch (ergänzt)

**Selbsttest vor dem Hauptlauf** (im Programm eingebaut; alle Punkte müssen bestanden sein):
1. J = 0 reproduziert T_q für alle vier Modelle exakt (Bild für Bild und Mittelwerte).
2. Punktweise in A und C: für jedes besuchte ungerade y gilt 2F(y) ≡ 3y (mod q). Das wird **im Hauptlauf bei jedem Schritt mitgezählt**; jeder Verstoß macht den Lauf nicht auswertbar.
3. In B und D gilt 2F(y) ≢ 3y (mod q), sobald das Bild vom T_q-Bild abweicht (Stichprobe).
4. In allen Modellen ist F(y) ≡ T_q(y) (mod 3) und F(y) > 0.
5. Jede Blockpermutation ist bijektiv (Stichprobe). Auf vollständigen Blöcken ist die Bildmenge der Permutationsvariante gleich der Kandidatenmenge, und jedes Bild der unabhängigen Variante liegt in der Kandidatenmenge.
6. Der ungerade Zweig in B und C ist auf vollständigen Blöcken injektiv.
7. Determinismus: Bilder sind gleich bei vorwärts und rückwärts besuchter Reihenfolge und bei geleertem Cache.
8. Gleichverteilung der Auswahl: Für einen festen Punkt ist t über viele Seeds in beiden Varianten annähernd gleichverteilt (χ²-Stichprobe, nur als Plausibilität).

**Nicht auswertbar:** Überläufe (> 2^120), Schrittlimit-Abbrüche und Kongruenzverstöße in A/C werden je Lauf getrennt gezählt. Tritt eines davon bei irgendeinem q eines Modell/J auf, wird dieses Modell/J als **nicht auswertbar** gemeldet. Es gibt keine stillschweigende Mittelung über die erfolgreichen Bahnen und keine ungeplante Nachrechnung.

**Laufzeitpilot:**
- Je Bereich 2 Primzahlen (nicht aus der Hauptauswahl), alle vier Modelle bei J = 16 und T_q.
- Der Pilot dient nur der Zeit- und Speicherabschätzung; seine Ergebnisse werden nicht für Auswahl oder Schwellen verwendet.
- Liegt die Hochrechnung über etwa 2 Stunden auf 6 Kernen, wird vor dem Hauptlauf abgebrochen oder S als datierte Änderung festgelegt (gleich für alle Modelle). Primzahlen, Modelle, J und Kriterien bleiben dabei unverändert.

**Abbruch:** wie §7; zusätzlich Abbruch, wenn der Selbsttest nicht vollständig besteht.

### Änderung 2 – 8. Oktober 2026 (nach Implementierung, vor Pilot und Hauptlauf)

**Grund:** Ein Laufzeittest der fertigen Implementierung auf dem Arbeitsrechner von Claude (2 Kerne) ergab eine Hochrechnung von etwa 43 Stunden für S = 20 000 auf 2 Kernen, verwendet wurden dabei die Pilot-Primzahlen. Mit 6 Kernen wären das grob 14 Stunden, je nach Rechner auch weniger. Das Zwei-Stunden-Budget ist damit mit S = 20 000 nicht zu halten. Die Permutationsmodelle B und C kosten pro ungeradem Schritt etwa zehnmal so viel wie T_q, und ihre Bahnen sind länger.

**Festlegung von S (ersetzt „höchstens 20 000“ in §4):**
- S ist der größte Wert aus {20 000, 10 000, 5 000, 2 000, 1 000}, dessen Pilot-Hochrechnung auf dem Rechner des Autors (6 Prozesse) höchstens **1,5 Stunden** beträgt. Das sind 2 Stunden abzüglich 25 % Reserve für die Streuung zwischen den q.
- Die Hochrechnung verwendet für alle J die Laufzeit bei J = 16 und skaliert linear mit der Zahl der Startwerte.
- Passt kein Wert, wird Exp. 21 abgebrochen; der Text bleibt dann unverändert.
- Der Pilot (`exp21_nullmodel.py pilot 6`) schreibt S einmalig in `data/exp21_config.json`. Der Wert wird hier mit Datum nachgetragen.
- Der Pilot verwendet S = 1000 und eigene Primzahlen; seine Ergebnisse gehen in keine Auswertung ein.

**Implementierung:** Der Permutations-Cache wurde entfernt, weil er keinen Zeitgewinn brachte. Jede Blockpermutation wird bei jedem Aufruf neu und deterministisch aus (u_0, Seed) erzeugt. Damit ist die Unabhängigkeit von der Besuchsreihenfolge konstruktiv gesichert. Der eingebaute Selbsttest (`nullmodel test`, Punkte 1–8 aus Änderung 1) ist bestanden. Eine absichtlich eingebaute Fehlauswahl (t aus m+1 statt m Werten) erkennt er ebenso wie eine verfälschte Kongruenz.

**Offenlegung:** Zum Funktionstest der Auswertungskette lief das Skript einmal auf Claudes Rechner mit stark verkleinerten Einstellungen. Das waren die ersten 6 der 100 Hauptprimzahlen je Bereich, S = 40 und 200 Bootstrap-Stichproben. Primzahlen und Seeds waren dieselben wie im Hauptlauf. Diese Zahlen sind wegen S = 40 und n = 6 nicht aussagekräftig und gehen in nichts ein. Sie führten zu keiner Änderung an Modellen, Kriterien, Schwellen oder Primzahlauswahl; alle diese Festlegungen standen vorher in Änderung 1. Die Testdateien liegen nicht im Projekt.

| Datum | S (vom Pilot festgelegt) | Pilot-Hochrechnung | Rechner |
|---|---|---|---|
| *(nachzutragen)* | | | |

### Änderung 3 – 8. Oktober 2026 (vor Pilot und Hauptlauf)

**Grund:** Review `REVIEW_V19_1_EXP21_2026-10-08.md` (Autor, 8. Okt. 2026). Es hat drei Fehler der Sicherungen gefunden und mit Gegenversuchen reproduziert:
- Fehler eines T_q-Laufs sperrten die Einstufungen nicht.
- Die Wertgrenze wurde nicht bei jedem Schritt geprüft.
- Beim Fortsetzen und Auswerten wurden Zeilen nicht streng geprüft.

Außerdem leitete die sekundäre Regel „verschwunden“ aus bloßer Unschärfe einen Befund ab. Die Hauptauswahl der Primzahlen, die Modelle, J, die Bereiche und die Schwellen der primären Einstufung bleiben unverändert.

**Sekundärer Kontrast (ersetzt die Kategorien aus Änderung 1):**
- **erhalten:** In allen vier Bereichen liegt das Intervall vollständig über 0.
- **umgekehrt:** In mindestens zwei Bereichen liegt das Intervall vollständig unter 0.
- **unklar:** alle übrigen Fälle, auch Intervalle, die 0 enthalten.

Die Kategorie „verschwunden“ entfällt. Eine Äquivalenzmarge ist nicht vorab begründet, und aus mangelnder Präzision wird kein Verschwinden abgeleitet.

Textfolgen (ersetzen die Zeile „Kongruenz-Kontrast bei größerem J verschwunden“ aus Änderung 1):

| Ergebnis | Text |
|---|---|
| Kontrast bei einem J „umgekehrt“ | Die übergreifende Interpretation (Remark zu Exp. 18/19, Abstract-Satz) wird auf die schwächeren Störungen begrenzt: „under block randomisation with J = … the congruence-preserving models had smaller ρ/√q than the breaking ones“. Exp. 18/19 bleiben gültig. |
| Kontrast bei einem J „unklar“ | Nur beschreibend: „at J = … the contrast was not resolved (intervals include 0)“. Keine Abschwächung oder Bestätigung der bisherigen Aussagen. |

**Sperren der Auswertung:**
- Hat ein T_q-Lauf irgendeines q einen Fehler (Überlauf, Schrittlimit, Kongruenzverstoß), sind **alle** primären Einstufungen „nicht auswertbar (Referenz T_q ungültig)“.
- Ein Kontrast wird nur ausgewertet, wenn beide beteiligten Modell/J-Kombinationen fehlerfrei sind; sonst ist er „nicht auswertbar“.
- Mittelwerte aus erfolgreichen Teilbahnen erscheinen nur beschreibend und mit Fehlerangabe.

**G_T:**
- „Reproduziert“ setzt ein vollständig positives Intervall von G_T voraus.
- Liegt das Intervall ganz unter 0 oder enthält es 0, ist das Wachstumskriterium unklar, und die Ausgabe nennt den Fall richtig („negative“ bzw. „contains 0“). „Nicht reproduziert“ ist dann nur über das Größenkriterium möglich.

**Wertgrenze und Schrittlimit:**
- Jeder Eingangs- und jeder Ausgangswert der Abbildung wird geprüft, unabhängig von der Parität.
- Ein Wert **≥ 2^120** ist Überlauf. Das ersetzt das „>“ in §4 von Änderung 1.
- 10^8 begrenzt **alle** Abbildungsaufrufe einer Bahn, Brent-Suche und μ-Durchlauf zusammen.
- Der Selbsttest enthält jetzt Grenzfälle (Punkt 9) und prüft, dass die J=0-Kontrollläufe fehlerfrei sind.
- *Zu Exp. 19 (`orbits.c`):* Dort fehlte die Prüfung gerader Werte und der Ausgangswerte ebenfalls. Ein unbemerkter Zahlbereichsüberlauf ist trotzdem ausgeschlossen: Ein ungerader Wert ≥ 2^120 wird immer erkannt, und ein Wert unter 2^120 ergibt höchstens etwa 1,5·2^120, also weit unter 2^128. Gemeldet wurden 0 Überläufe. Die Exp.-19-Daten sind davon nicht betroffen.

**Datenintegrität:**
- `data/exp21_config.json` speichert die SHA-256 von `c/nullmodel.c`, `scripts/exp21_nullmodel.py` und der Exp.-19-Eingabedatei. Der Pilot trägt zusätzlich die Prüfsumme des kompilierten Programms ein.
- Pilot, Hauptlauf und Auswertung brechen ab, wenn Quelle, Skript oder (ab dem Hauptlauf) Programm abweichen.
- Seeds werden aus der gespeicherten Konfiguration gelesen und gegen die Seed-Regel geprüft.
- Vor dem Fortsetzen und vor der Auswertung gilt: genau eine Zeile je geplantem Schlüssel (Modell, J, q) mit passendem Seed und S. Ungeplante Zeilen, Duplikate und abweichende Seeds oder S stoppen das Programm; nichts wird überschrieben oder stillschweigend übersprungen.
- Das C-Programm gibt zusätzlich die Zahl und eine Prüfsumme der gewählten Startwerte aus. Je q müssen alle 13 Abbildungen dieselben Startwerte haben. Die Zahl wird geprüft: alle Starts, wenn S ≥ Gesamtzahl; sonst Abweichung von S höchstens 8 Standardabweichungen.

**Pilot:** Hat ein Pilotlauf einen Fehler, wird S nicht festgelegt, und der Hauptlauf bleibt gesperrt. Der Pilot wird nicht wiederholt, sobald S feststeht.

**Präzisierungen:**
- S ist die **Zielzahl** der Startwerte je q. Die hashbasierte Auswahl wie in Exp. 19 behält jeden Start mit Wahrscheinlichkeit S/Gesamtzahl; die tatsächliche Zahl schwankt, z. B. 2005 bei S = 2000.
- Die Zufallsentscheidungen der Implementierung sind **pseudozufällig**: 64-Bit-Hashes, Modulo- und Multiply-shift-Reduktion ohne Rejection Sampling. Sie sind nicht exakt gleichverteilt, und ein Seed-Raum von 2^64 erreicht nicht alle 33! Permutationen. Die exakte Gleichheit der Einpunktverteilungen aus Änderung 1 gilt für das ideale Modell; die Implementierung nähert es an. Der χ²-Test ist eine Plausibilitätskontrolle, kein Nachweis.
- Die Bootstrap-Intervalle beziehen sich auf das Neuziehen der gewählten Primzahlen mit ihren festen Seeds. Es werden keine unabhängigen Seeds je q wiederholt; über das Zufallsensemble der Modelle wird nichts allgemein ausgesagt.
- Die Hochrechnung aus zwei Pilot-q je Bereich ist eine Budgetschätzung, keine Garantie.
- **Tatsächliche q-Spannen der Hauptauswahl** (unverändert, jede 5. neue Primzahl): 11 933–17 467; 180 811–186 763; 2 892 811–2 900 147; 11 571 221–11 579 317. Im kleinsten Bereich ist die relative Breite beträchtlich; die Auswertung gibt die Spannen aus. Die Endpunkte im Handoff vom 8. Okt. waren falsch: Sie stammten aus dem verkleinerten Funktionstest mit 6 Primzahlen je Bereich.

**Gezielte Fehlertests (vor dem Pilot ausgeführt, nur mit synthetischen Daten oder absichtlich veränderten Programmen):**
- Synthetischer Ergebnissatz mit Überlauf in allen T-Läufen: alle 12 Einstufungen „not evaluable (reference T_q invalid)“.
- Kongruenzverstöße in C4: C4 und K_inj J=4 „not evaluable“.
- Duplikat, ungeplante Zeile, falscher Seed und abweichende Startwerte: jeweils Abbruch mit Meldung.
- Veränderte C-Quelle: Abbruch.
- Programm mit Schrittlimit 2000: Selbsttest schlägt fehl; im Pilot erscheinen Fehler, und S wird nicht festgelegt.
- Grenzfall q = 11351, y = 2^120 − 1 (Gegenversuch aus dem Review): wird als Überlauf erkannt.

Ein Pilot mit echten Daten lief auf Claudes Rechner nur, um die Laufzeit zu schätzen (2 Kerne; kein S festgelegt, weil keine Kandidatenzahl in 1,5 h passt). Seine Ergebnisse wurden nicht betrachtet; der Pilot auf dem Rechner des Autors ist maßgeblich.

### Änderung 4 – 8. Oktober 2026 (vor Pilot und Hauptlauf)

**Grund:** Nachprüfung von v19.2 (Autor, 8. Okt. 2026, 15:33). Scheitern sämtliche T_q-Bahnen eines Bereichs, ist dessen Mittelwert 0. Die Auswertung bildete trotzdem die Quotienten und brach mit `ZeroDivisionError` ab, bevor „nicht auswertbar“ ausgegeben wurde. Der Fall wurde synthetisch reproduziert. Dazu kommen zwei Dokumentationspunkte.

**Auswertung:**
- Die Gültigkeit wird jetzt **vor** allen Quotienten- und Bootstrap-Rechnungen festgestellt.
- Quotienten R und Wachstumskontraste werden nur berechnet, wenn T_q und das jeweilige Modell/J fehlerfrei sind. Kongruenzkontraste werden nur berechnet, wenn beide beteiligten Modell/J fehlerfrei sind.
- Andernfalls lautet die Ausgabe „no ratios computed / not computed – not evaluable“.
- Synthetisch geprüft:
  - Alle T-Bahnen im kleinsten Bereich gescheitert: kein Absturz, alle primären Einstufungen „not evaluable (reference T_q invalid)“.
  - Alle B16-Bahnen im kleinsten Bereich gescheitert: B16 und K_inj J=16 „not evaluable“, der Rest wird ausgewertet.
  - Die früheren Fehlerfälle verhalten sich unverändert.

**Ausführungsumgebung und Worker (ersetzt „Rechner des Autors, 6 Prozesse“ in Änderung 2):**
- Pilot und Hauptlauf laufen in **derselben** Umgebung, die der Autor für den Lauf bestimmt, mit **8 Workern**.
- Das Budget von 1,5 h (Wandzeit) gilt für diese Umgebung und 8 Worker.
- Der Pilot speichert Workerzahl, Plattform, Prozessor, CPU-Zahl und Python-Version in `data/exp21_config.json`.
- Der Hauptlauf bricht ab, wenn die Workerzahl, die Plattform oder die CPU-Zahl abweichen.
- Ein Hauptlauf in einer anderen Umgebung wäre eine neue, vorab zu datierende Änderung.
- Prüfsummen und Fortsetzbarkeit bleiben wie in Änderung 3. Ein abgebrochener Lauf in derselben Umgebung wird mit demselben Befehl fortgesetzt.

**Textvorlage für „unklar“ (ersetzt die Zeile „Kontrast bei einem J ‚unklar‘“ aus Änderung 3):**
- „Unklar“ entsteht, wenn Intervalle 0 enthalten, aber auch, wenn die Vorzeichen zwischen den Bereichen wechseln, ohne dass „umgekehrt“ erreicht wird.
- Text: „at J = … the contrast was classified as unclear by the predefined rule (Table …); its sign was not consistent across the four ranges or not resolved.“
- Dazu wird das Muster der vier Intervalle beschrieben, z. B. „positive in ranges 1–2, intervals including 0 in ranges 3–4“. Bisherige Aussagen werden weder abgeschwächt noch bestätigt.

Primzahlen, Seeds, Modelle, J, Bereiche und alle Schwellen bleiben unverändert.

### Ausführung und Ergebnis – 9. Oktober 2026 (nach dem Hauptlauf; keine Änderung der Festlegungen)

Dieser Eintrag stützt sich nur auf die archivierten Ausgaben in `data/exp21_logs/` und auf `data/exp21_config.json`.

**Ausführung:**
- **Umgebung:** Code-Ausführungsumgebung von ChatGPT (Linux, x86_64, 9 sichtbare CPUs, Quote 8 CPU-Einheiten), 8 Worker.
- **Pilot:** 8. Okt. 2026, 22:49. Alle 40 Läufe fehlerfrei. S = 2000 nach der Regel aus Änderung 2, Hochrechnung 1,24 h.
- **Hauptlauf:** Er brach nach 2520 gespeicherten Läufen (2513 s) ab. Am 9. Okt. wurde er mit demselben Befehl in einer Umgebung fortgesetzt, die die Prüfungen aus Änderung 3/4 bestand (gleiche Quellen- und Programmprüfsummen, Plattform, CPU-Zahl, Workerzahl). Dabei liefen nur die 2680 fehlenden Läufe (274 s).
- **Zeilen:** Die ersten 2520 Zeilen der Ergebnisdatei sind identisch mit dem Zwischenstand vom 8. Okt.
- **Vollständigkeit:** 5200 Zeilen, alle geplant und eindeutig. 0 Überläufe, 0 Schrittlimit-Abbrüche, 0 Kongruenzverstöße. Tatsächliche Startwertzahl je q: 1869–2137, je q gleich für alle 13 Abbildungen.

**Unabhängige Nachprüfung (Claude, 9. Okt.):**
- `summary` mit eigener Kopie des Skripts: Ausgabe und JSON byte-gleich.
- 12 zufällig gewählte Läufe aus allen Bereichen neu gerechnet: identisch, einschließlich Startwert-Prüfsumme.
- Der Selbsttest liefert in beiden Umgebungen dieselbe Ausgabe.

**Primäre Einstufung:**
- *reproduziert:* A1
- *unklar:* A4, C1
- *reproduziert nicht:* A16, C4, C16, B1, B4, B16, D1, D4, D16

G_T = 7,93 [6,25; 9,73] ist positiv.

**Sekundärer Kontrast:**
- *erhalten:* K_mer bei J = 1 und J = 4, K_inj bei J = 1
- *unklar:* K_inj bei J = 4 und 16, K_mer bei J = 16 (positiv in den beiden großen Bereichen, Intervalle mit 0 in den beiden kleinen)
- *umgekehrt:* keiner

**Textfolgen nach §6 (Änderungen 1, 3, 4):**
- Es greift die Zeile „Nur A reproduziert (C nicht)“, beschränkt auf J = 1. Bestätigend formuliert wird nur für A1; über die Rolle der Injektivität wird keine Aussage gemacht.
- Kein Modell mit gebrochener Kongruenz reproduziert, daher bleibt der Abstract unverändert.
- Für die unklaren Kontraste gilt die Vorlage aus Änderung 4, mit Beschreibung des Musters.
- Zusätzlich wird G aller zwölf Modelle beschreibend berichtet. G ist eine vorab festgelegte Größe; daraus wird keine weitere Einstufung abgeleitet.

**Umsetzung im Manuskript (v19.4):** Observation 5.12, Tabelle 7, ein Satz in der Einleitung, Anpassung von Remark 5.13 und eine Zeile in der Status-Tabelle.
