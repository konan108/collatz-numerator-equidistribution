# Unabhängiger C-Zensus: Ergebnis und Prüfung

Stand: 8. Oktober 2026. Bereich: 20 000 ≤ q ≤ 59 999, gcd(q, 6) = 1. Betrachtet werden primitive positive Zyklen von T_q(y) = y/2 für gerade y und (3y+q)/2 für ungerade y, also gcd(minimum, q) = 1.

## Ergebnis

Der vollständige Lauf ist erfolgreich abgeschlossen. Beide Vergleichskriterien stimmen für jedes q exakt mit der Vereinigungsmenge aus Experiment 8 und Experiment 12 überein: Minimum, Gesamtlänge L und Zahl k der ungeraden Glieder.

| Größe | Ergebnis |
| --- | ---: |
| Zulässige q, alle vorhanden und genau einmal ausgegeben | 13 333 |
| Erfasste Zyklen insgesamt | 109 857 |
| Zyklen mit L ≤ 1000 | 101 942 |
| Zusätzlich erfasste Zyklen mit L > 1000 | 7 915 |
| Überläufe | 0 |
| Unentschiedene Starts | 0 |
| q mit Abweichung im Vergleich L ≤ 1000 | 0 |
| q mit Abweichung im Vergleich minimum ≤ min(W, 300)·q | 0 |
| Durchsuchte zulässige Startwerte | 7 451 746 364 |
| Laufzeit einschließlich Fortschrittsabfrage | ca. 3,5 Minuten |
| Summierte CPU-Zeit der C-Prozesse | 754,73 Sekunden |

Die Vollständigkeitsbestätigung bezieht sich auf primitive Zyklen mit L ≤ 1000 in diesem q-Bereich. Die längeren Zyklen sind zusätzliche Funde; für L > 1000 folgt daraus keine globale Vollständigkeit. Der zweite Vergleich bestätigt alle Zyklen im gemeinsamen Minimum-Fenster unabhängig von ihrer Länge.

## Durchgeführte Prüfungen

1. GCC-Kompilierung mit -O2 -Wall -Wextra und -lm, ohne Warnungen. C-Quellcode und Vergleichsskript sind bytegleich mit dem hochgeladenen Paket.
2. Original-Selbsttest: 133 zulässige q im Bereich 1–400, 445 Zyklen mit L ≤ 1000. Alle drei Fehlerzähler sind null.
3. Original-Vergleichsskript auf dem vollständigen Hauptlauf: beide Mengenvergleiche stimmen, alle Sicherheitszähler null.
4. Unabhängige Datenprüfung: genau die erwarteten 13 333 q, keine doppelten Q-Zeilen oder Zyklusdatensätze, C-Zeilenanzahl passend zum jeweiligen Q-Zähler.
5. Unabhängige Berechnung von W(q) für alle q. Modulare Potenzen wurden über Rekurrenzen aufgebaut; die Bedingung 2^L > 3^k und die Ordnung von L/k wurden exakt mit Ganzzahlen bzw. rationalen Zahlen geprüft. Die Maxima wurden mit 65 Dezimalstellen berechnet. Alle ausgegebenen W stimmen innerhalb der Rundung auf drei Nachkommastellen überein. Das größte W ist etwa 99 881,572235, bei q = 38 089 und 39 947.
6. Unabhängige Zählung aller zulässigen Startwerte per Inklusion–Exklusion über die Primteiler von 6q. Alle 13 333 ausgegebenen Startwertzähler stimmen exakt.
7. Beide Mengenvergleiche erneut unabhängig durchgeführt, beim Fenstervergleich mit den höher aufgelösten W statt den auf drei Stellen gerundeten Ausgaben. Keine Abweichung.
8. Jeder der 109 857 erfassten Zyklen wurde mit unbeschränkten Python-Ganzzahlen einmal vollständig umlaufen: Rückkehr, tatsächliches Minimum, L, k, Primitivität und q | (2^L − 3^k) stimmen. Insgesamt 34 125 701 Zyklusschritte. Größter dabei auftretender Wert: 2 769 684 285 598, deutlich unter der gemeldeten Überlaufgrenze.

## Sieben Zyklen außerhalb des alten Fensters

Diese sieben Zyklen haben Minimum > 300q. Sie stimmen ebenfalls mit Experiment 12 überein; es sind bestätigte Nachsuchfunde, keine neuen Abweichungen.

| q | Minimum | L | k |
| --- | ---: | ---: | ---: |
| 30809 | 11748839 | 149 | 94 |
| 30809 | 13051751 | 149 | 94 |
| 30809 | 14212775 | 149 | 94 |
| 30809 | 14339747 | 149 | 94 |
| 30809 | 15440935 | 149 | 94 |
| 30809 | 19434575 | 149 | 94 |
| 30809 | 21619279 | 149 | 94 |

## Änderung am Steuerskript

Das ursprüngliche Skript verteilt q über q % WORKERS. Bei sechs Prozessen und gcd(q,6)=1 arbeiten damit nur die Prozesse für die Restklassen 1 und 5. Für diesen Lauf wurde ausschließlich die Verteilung im Steuerskript geändert: sechs Prozesse für die Restklassen 1, 5, 7, 11, 13 und 17 modulo 18. Zusammen erfassen sie dieselben q disjunkt und vollständig. Das C-Programm bleibt unverändert.

Die Teil-Dateinamen enthalten jetzt LMAX, Modul und Restklasse, damit fertige Teile der ursprünglichen Verteilung nicht versehentlich wiederverwendet werden. Der Aufruf des Vergleichsskripts propagiert nun einen fehlerhaften Prozessstatus. Dies ändert keine Suchgrenzen oder Zyklusberechnungen.

Der ausgeführte Befehl bleibt:

```bash
python3 -u scripts/run_census.py run 20000 59999 6
```

Ausgabe: census_stdout.txt. Daten: data/census_c_20000_59999.txt. Das beigefügte run_census.py enthält die beschriebene Korrektur.

## SHA-256

- `c/census.c`: `f4ec96dae0d764864f8352633684ed061510fb313c555983d6e0f91b419c2312`
- `scripts/run_census.py`: `898676ec6cfa376a00baa375103d83e3654c4b14dfcb3c31f6de9fea6309b33a`
- `scripts/compare_census.py`: `f5285610c1b109676b69294275853797e29038a8033f7abcae0e4e382e639f0a`
- `data/census_c_20000_59999.txt`: `f661e673a1b23f3643b3d6c70dfdf36231fd316b71717d8d3816c406e87f3808`
- `census_stdout.txt`: `0304b995f13588e5a7dfb250ced4e3e745575d35c8de2290f9626004b961d996`
