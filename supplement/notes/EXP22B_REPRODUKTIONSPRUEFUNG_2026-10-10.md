# Experiment 22b: unabhängige Reproduktionsprüfung

**Datum:** 10. Oktober 2026  
**Grundlage:** `exp22b_repro.zip`, zuvor hochgeladene Daten und Plan. Originalquellen unverändert; Prüfungen in einer Arbeitskopie.

## Urteil

**Die Implementierung und die Auswertung sind reproduzierbar. H2 erfüllt weiterhin die vorab festgelegte Entscheidungsregel. Die Nachrechnung zeigt jedoch, dass der verwendete Konvergenztest einzelne Spektralschätzungen zu früh akzeptiert.**

Ein mathematischer Fehler in der Operatorimplementierung wurde nicht gefunden. Die Fourier-Darstellung stimmt mit einer unabhängigen Rechnung im ursprünglichen Funktionenraum überein. Der V3-Fehler aus Experiment 22 ist im neuen Code korrigiert.

Die mechanischen Urteile bleiben **H1: unklar**, **H2: stützt**. Dies ist von der Frage zu unterscheiden, wie genau die gespeicherten endlichen Potenziterationswerte den tatsächlichen Spektralradius approximieren. Für eine abschließende Veröffentlichungsempfehlung zur exakten Häufigkeit „60 von 87“ sollte die numerische Robustheit insbesondere der kleinen Paardifferenzen weiter geprüft werden.

## 1. Integrität und Reproduktion

- Alle zehn Einträge in `SHA256SUMS` stimmen.
- Die vier Datendateien sind bytegleich zum vorher hochgeladenen `data(1).zip`.
- Der Plan ist bytegleich zum vor dem Hauptlauf hochgeladenen Plan.
- `exp22b_run.py` hat den angegebenen SHA-256-Präfix `ab10645c0d09a321`.
- Die gesamte Modulliste wurde mit `build_lists()` in einem separaten Verzeichnis neu erzeugt: **bytegleich**, SHA-256 `9001056e8d74900a8276cda91ec20ec3f28ba5355c9725bbcd3416f2bd0fd04d`.
- `evaluate()` erzeugt exakt dieselben JSON-Inhalte und Zahlen. Die Bytes unterscheiden sich ausschließlich durch Windows-CRLF gegenüber Linux-LF. Die ursprüngliche Zusammenfassung wurde anschließend wiederhergestellt.
- Alle 275 vorgesehenen Moduln sind vorhanden; keine Überschneidung mit den berechneten Moduln von Experiment 22.

Die Rechnung erfolgte mit NumPy 2.3.5 und SciPy 1.17.0. Für die Kontrollrechnungen wurden BLAS-/OpenMP-Threads auf eins begrenzt.

## 2. Quellcodeprüfung

**Operator:** Die Indizes und der Phasenfaktor in `setup()` entsprechen der angegebenen Fourier-Transformation des Operators. Die beiden Summanden und die Normierung durch 1+|z| stimmen.

**Ersatzrechnungen:** Der Code ersetzt den Wert des bislang maximierenden Winkels nach einer längeren Rechnung und bestimmt das Maximum erneut. Wechselt der maximierende Winkel, wird dieser ebenfalls geprüft. Jeder Winkel erhält höchstens eine Ersatzrechnung. Die Schleife entspricht dem Plan.

**V3:** Der zweite Startvektor wird mit `nsteps[ib]` berechnet, also mit derselben Schrittzahl wie der endgültige Hauptwert. Der frühere Vergleich von 1.200 gegen 300 Schritte ist damit behoben.

**Auswertung:** Die Prioritäten der H1-/H2-Regeln und der einseitige Binomial-Vorzeichentest sind wie geplant implementiert. Die aktuellen Daten enthalten keine Gleichstände. Alle vorgesehenen V1-Moduln sind tatsächlich vorhanden; das ist unabhängig von der lediglich mengenbasierten Anzahlprüfung im Skript kontrolliert worden.

**Zahlentheorie:** Die Primzahleigenschaft, kurzen Relationen, fehlenden kurzen Relationen der Kontrollmoduln und die übereinstimmenden Indexklassen wurden bereits unabhängig nachgerechnet. Alle 87 Paare erfüllen diese Bedingungen. Die vollständige Neuerzeugung bestätigt nun zusätzlich die vorgegebene Listenkonstruktion.

## 3. Mechanische Ergebnisse

| Merkmal | Ergebnis |
|---|---:|
| H2-Paare | 87 |
| Positive / negative Paardifferenzen | 60 / 27 |
| Median der Paardifferenzen | 0,028955636922873507 |
| Einseitiger Vorzeichentest | 0,00026217733689751243 |
| Ausschlüsse | 0 |
| Größte gespeicherte Startvektorabweichung | 0,0008405227543144544 |
| Größte gespeicherte Full-/Late-Abweichung am Maximum | 0,002982517354384817 |
| Größte V1-Abweichung | 0,0006210513275930474 |
| Werte mit 600 / 2.400 Schritten | 426 / 9 |

H1 verfehlt die Schranke |r₄|≤0,005: |r₄|=0,0054322941820530435. Die Abnahme gegenüber R1 beträgt 0,002947696529384314 und erfüllt die andere Bedingung. **Die Regel darf deshalb nicht als „stützt“ interpretiert werden.**

## 4. Unabhängige Spektralkontrollen

### Dichte Eigenwerte in einer anderen Basis

Für die Primmoduln d=467 und d=547 wurde eine eigene orthonormale Basis des Raums der Funktionen mit Summe null aufgebaut. Der Operator wurde direkt über x/2 und (3x+1)/2 gebildet. Die dichten Eigenwerte wurden für alle acht ursprünglichen Gitterwinkel berechnet.

| d | Maximum im ursprünglichen Funktionenraum | Gespeichertes dichtes Fourier-Maximum |
|---|---:|---:|
| 467 | 0,7164541426859948 | 0,7164541426859994 |
| 547 | 0,7208227296281733 | 0,7208227296281687 |

Größte Differenz: **4,56·10⁻¹⁵**. Das bestätigt die Operatorimplementierung und die Übereinstimmung der beiden Darstellungen an diesen Fällen.

### Zehn H2-Paare mit eigenem Code

Vor Beginn der Nachrechnungen wurden mit Seed **207102026** fünf ursprünglich positive und fünf ursprünglich negative Paare ausgewählt. Diese geschichtete Auswahl dient der technischen Prüfung; sie ist keine zweite Schätzung des Anteils positiver Paare.

Eigener Code rechnete direkt auf Funktionen auf ℤ/dℤ mit Summe null, mit einem unabhängigen Startvektor und mindestens 1.200 Schritten; gespeicherte 2.400-Schritt-Werte wurden mit 2.400 Schritten kontrolliert. Geprüft wurde jeweils der gespeicherte maximierende Winkel. Es wurde nicht für alle 20 Moduln das vollständige Winkelmaximum neu bestimmt.

| S-Modul | C-Modul | Gespeicherte Differenz | Unabhängige Differenz | Vorzeichen |
|---|---|---:|---:|---|
| 14197 | 21517 | 0.02304515 | 0.02319007 | gleich |
| 14747 | 14797 | 0.01854404 | 0.01771047 | gleich |
| 16381 | 16493 | 0.00243670 | 0.00058750 | gleich |
| 32687 | 32783 | -0.00021637 | -0.00307770 | gleich |
| 106537 | 109897 | 0.11432536 | 0.11312923 | gleich |
| 142031 | 142159 | -0.00065926 | -0.00214942 | gleich |
| 357031 | 358879 | -0.00504180 | -0.00344600 | gleich |
| 369181 | 369301 | -0.00592727 | -0.00892577 | gleich |
| 493447 | 493457 | -0.00057596 | -0.00035003 | gleich |
| 768221 | 768259 | 0.06611352 | 0.06596603 | gleich |

**Alle zehn Paare behalten ihre Richtung.** Die größte Einzelwertabweichung beträgt jedoch **0,0071570063** bei d=358879. Eine pauschale Aussage, alle kontrollierten Spektralwerte seien innerhalb 0,005 reproduziert, wäre daher falsch.

### Ergänzende Winkelprüfung an zwei Paaren

Für die Paare (14197, 21517) und (14747, 14797) wurde zusätzlich mit dem Fourier-Kernel, einem weiteren Seed und 1.200 Schritten ein vollständiges 64-Winkel-Gitter gerechnet. Dieses enthält die ursprünglichen 14 Winkel dieser kleinen Moduln. Das ist eine ergänzende Robustheitsprüfung, keine Änderung der Originaldaten.

| d | Gespeichertes Maximum | 64-Winkel-Maximum, 1.200 Schritte |
|---|---:|---:|
| 14197 | 0.75395404 | 0.75387969 |
| 21517 | 0.73090890 | 0.73096134 |
| 14747 | 0.75414919 | 0.75376149 |
| 14797 | 0.73560515 | 0.73587453 |

Die größte Abweichung beträgt hier 0,000388; beide Paare bleiben positiv. Für die beiden großen auffälligen Moduln wurde nur der gespeicherte Winkel geprüft. Ein verändertes globales Winkelmaximum bei längerer Iteration wurde dort nicht bestimmt.

## 5. Neuer Befund: zu frühe Konvergenzannahme

Die beiden auffälligen Moduln wurden am gespeicherten Winkel mit 600, 1.200, 2.400 und 4.800 Schritten geprüft. Dazu wurden sowohl der unveränderte Fourier-Kernel mit Seed 1 als auch der eigene Code im ursprünglichen Funktionenraum eingesetzt.

| d | Schritte | Fourier-Kernel, Seed 1 | Eigener Funktionenraum-Code |
|---|---:|---:|---:|
| 357031 | 600 | 0.72295173 | 0.72271986 |
| 357031 | 1200 | 0.71747438 | 0.71761055 |
| 357031 | 2400 | 0.72015193 | 0.72012290 |
| 357031 | 4800 | 0.71723540 | 0.71720520 |
| 358879 | 600 | 0.72803800 | 0.72804396 |
| 358879 | 1200 | 0.72104436 | 0.72105655 |
| 358879 | 2400 | 0.72066141 | 0.72068753 |
| 358879 | 4800 | 0.72252576 | 0.72251179 |

Gespeicherte Hauptwerte:
- d=357031: **0,7231717586729906**.
- d=358879: **0,7282135590802978**.

Die 600-Schritt-Werte des Fourier-Kernels reproduzieren die gespeicherten Seed-1-Kontrollen. Bei längeren Rechnungen ändern sich die Wachstumsraten deutlich. Beide Darstellungen zeigen dabei weitgehend denselben Verlauf. Der Befund ist deshalb kein bloßer Unterschied der Basis oder der Plattform.

Bei d=358879 unterscheidet sich der eigene 2.400-Schritt-Wert um etwa **0,007526** vom gespeicherten Hauptwert. Auch mit 4.800 Schritten liegt der Wert noch etwa **0,005702** darunter. Zugleich ist der Verlauf nicht monoton; 4.800 Schritte sind daher nicht als zertifizierter Endwert anzusehen.

**Der Test „Full und Late im selben 600-Schritt-Lauf stimmen hinreichend überein“ sowie der Startvektortest liefern hier keine ausreichende Absicherung gegen spätere Veränderungen.** Dies kann bei endlichen Potenziterationsfenstern trotz ähnlicher Startvektorwerte auftreten. Die genaue spektrale Ursache wurde in dieser Prüfung nicht bestimmt.

Das macht den ursprünglichen Lauf nicht nachträglich ungültig nach seiner vorab festgelegten Regel: Seine dokumentierten Kontrollen sind bestanden. Es begrenzt aber die belastbare Interpretation als präzise Schätzung des asymptotischen Spektralradius.

## 6. Bedeutung für H2 und das Paper

Der H2-Befund wird durch die Nachrechnung nicht widerlegt: Die zehn kontrollierten Paare behalten ihr Vorzeichen, und große positive Unterschiede werden ebenfalls reproduziert. Der Median von 0,029 bleibt ein interessanter Befund der Originaldaten.

Die exakte Anzahl 60 positiver Paare ist bislang jedoch nur aus den gespeicherten Schätzungen bestätigt. **Acht positive Paare liegen unter 0,005, elf unter 0,01; 21 negative Paare liegen im Betrag unter 0,005.** Für solche Paare können Verschiebungen in der hier beobachteten Größenordnung relevant sein. Aus dem Stichprobentest darf weder eine korrigierte Gesamtzahl noch ein neuer p-Wert abgeleitet werden.

Empfohlener nächster Schritt:

1. Die Originalauswertung unverändert archivieren.
2. Eine separate Robustheitsprüfung der 87 H2-Paare festlegen, insbesondere der kleinen Differenzen. Vorzeichenwechsel und Einzelwertänderungen vollständig berichten.
3. Neben Fenstervergleich auch Stabilität bei verlängerter Schrittzahl kontrollieren; bei strittigen Fällen eine eigenständige Eigenwertmethode und feinere Winkelprüfung erwägen.
4. Erst danach entscheiden, ob die Observation mit „60 von 87“ und dem zugehörigen p-Wert hinreichend numerisch abgesichert ist. Alternativ muss die Observation die endlichen Iterationsschätzungen und diese Einschränkung ausdrücklich benennen.

Eine solche nachträgliche Robustheitsprüfung ist als ergänzende Prüfung auszuweisen. Sie darf nicht stillschweigend die vorab festgelegten Hauptdaten oder Entscheidungsregeln ersetzen. Eine ursächliche Erklärung, eine gleichmäßige Schranke oder ein Grenzwert sind weiterhin nicht nachgewiesen.

## 7. Reproduzierbarer Kern des unabhängigen Checks

Die Moduln und Winkel stammen aus den oben angegebenen Daten. Der eigene Rechenkern verwendet den normierten Operator direkt, ohne Fourier-Transformation:

```python
import math
import numpy as np

def direct_check(d, theta, n, seed=7919):
    p = math.log(2) / math.log(3)
    x = np.arange(d, dtype=np.int64)
    inv2 = pow(2, -1, d)
    a = x * inv2 % d
    b = (3*x + 1) * inv2 % d
    rng = np.random.default_rng([seed, d])
    v = rng.standard_normal(d) + 1j*rng.standard_normal(d)
    v -= v.mean()
    v /= np.linalg.norm(v)
    total = 0.0
    marks = {}
    for j in range(1, n+1):
        v = (1-p)*v[a] + p*np.exp(1j*theta)*v[b]
        v -= v.mean()
        size = np.linalg.norm(v)
        total += math.log(size)
        v /= size
        if j in (n//2, 3*n//4):
            marks[j] = total
    full = math.exp((total-marks[n//2])/(n-n//2))
    late = math.exp((total-marks[3*n//4])/(n-3*n//4))
    return full, late
```

**Abschlussbefund:** Quellen, Listen und Auswertung sind reproduziert. H2 bleibt nach der ursprünglichen Regel gestützt. Die unabhängige numerische Prüfung identifiziert zusätzlich eine bislang nicht erfasste Instabilität der endlichen Iterationsschätzungen; eine uneingeschränkte Bestätigung aller publizierbaren Spektralwerte ist deshalb noch nicht gegeben.
