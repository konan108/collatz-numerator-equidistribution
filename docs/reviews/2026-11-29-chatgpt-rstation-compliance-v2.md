# rStation-Konformitätsprüfung – Equidistribution v2

- Reviewer: ChatGPT (KI, kein menschliches Peer Review).
- Datum: 28.11.2026 (Europe/Berlin); Dateiname gemäß Auftrag.
- Mathematisch abgenommener Stand: 65d00e3a68f91bdc45681e3c35e7192437625863 (Abnahmebericht f188573).
- Einreichungskandidat: 3efad0f5209a209b815fe4b33c2e5b0923a5484f.
- Vergleich: https://github.com/konan108/collatz-numerator-equidistribution/compare/65d00e3...3efad0f
- Hintergrund: docs/RELEASE-v2.md, §2, Commit 0579d3e.
- **Urteil: SUBMISSION_READY_WITH_NOTES**

Die mathematische Abnahme bleibt gültig. Die geprüften Publikationsanforderungen sind erfüllt; kleinere Präzisierungen der Reproduktionsanweisungen und Metadaten sind empfehlenswert, aber kein Hindernis für die wissenschaftliche Einreichung. Die abschließende Prüfung des aktuellen API-Vertrags und des Kontostatus bleibt Aufgabe des vorhandenen rStation-Agenten.

## 1. Formale Publikationsanforderungen

Grundlage: bereitgestellte publishing.md und skill.md, insbesondere Manuscript and metadata, Math and reference formatting, Evidence and supplements. Die im Auftrag zusätzlich erwähnte api.md war unter den verfügbaren Anhängen nicht vorhanden; ihr öffentlicher Abruf gelang nicht. Eine vollständige unabhängige Prüfung des aktuellen API-Vertrags ist daher nicht möglich.

| Gegenstand | Ergebnis | Nachweis |
|---|---|---|
| Abstract ≤300 Wörter | erfüllt | 259 durch Whitespace getrennte Wörter direkt aus dem Kandidaten gezählt; im Zielbereich 200–300 |
| Eigenständiges Abstract | erfüllt | Fragestellung, Methode, Hauptergebnisse, Evidenz und wesentliche Einschränkungen enthalten |
| Abstract ausschließlich Metadaten | erfüllt | separate Abstract-Datei; Manuskript beginnt mit §1 |
| Titel als Metadatum | erfüllt | separate Titeldatei, vom Metadatenskript gelesen |
| Nummerierte Zitate | erfüllt | Erstauftreten 1,2,…,14 direkt aus dem Manuskript extrahiert |
| DOI oder stabile URL | erfüllt | alle 14 Referenzen mit Identifikator bzw. URL |
| rStation-Versionslinks | erfüllt | Paper 8/v2, 216/v1, 218/v3 |
| LaTeX/KaTeX | statisch plausibel | gerade Zahl der Dollarzeichen (Manuskript 1074, Abstract 66); übliche KaTeX-Kommandos; keine Präambel/custom macros festgestellt. Kein tatsächlicher Render-Test |
| Supplement-ZIP | erfüllt | tatsächlich gespeicherte ZIP-Datei binär abgerufen und Zentralverzeichnis ausgewertet |
| Reproduzierbarkeit | erfüllt mit Hinweisen | zentrale Beweise im Manuskript; Code, Daten, feste Versionen und Manifest vorhanden |
| Lizenzen | erfüllt hinsichtlich Kennzeichnung | MIT für Code, CC BY 4.0 für Text/Daten; beide Lizenzdateien im Repo und ZIP vorhanden |
| Metadatenskript | strukturell plausibel | problem_name=collatz, statement_version als Integer, Titel, Abstract, sechs Tags |
| Publikationsrechte/AGB | durch Betreiber zu bestätigen | nicht aus Repository allein beweisbar |

## 2. Tatsächliche Supplement-Prüfung

Datei: submission/supplement.zip, am Kandidatencommit direkt über GitHub abgerufen.

- Komprimierte Dateigröße: 62.231 Bytes.
- Summe der unkomprimierten Dateigrößen laut ZIP-Zentralverzeichnis: 221.608 Bytes.
- 21 Einträge.
- Beide Größen strikt kleiner als 2.000.000 Bytes.
- Alle Pfade relativ; kein Pfad-Traversal, keine absoluten Pfade, keine als symbolische Links gekennzeichneten Einträge.
- Enthalten: README/Manifest, LICENSE-MIT.txt, LICENSE-CC-BY-4.0.txt, drei Python-Skripte, data/certified_lower_bounds.json, Lean-Wurzelmodul, AxiomReport, acht mathematische Lean-Module, lakefile, Toolchain, Manifest und Axiom-Checker.

Die Zentralverzeichnisprüfung ist keine vollständige CRC-/Dekompressionsprüfung aller Nutzdaten. Die im Release-Dokument genannten erfolgreichen Skriptläufe aus dem entpackten Archiv wurden nicht nochmals ausgeführt.

Die größeren ergänzenden Artefakte des Elternmanuskripts sind über einen festen Repository-Commit referenziert. Die öffentliche Zugänglichkeit ohne Authentifizierung wurde nicht unabhängig verifiziert; der einreichende Agent sollte dies vor dem Upload kontrollieren.

## 3. Mathematische Unverändertheit

Vergleich des Manuskripts zwischen 65d00e3 und 3efad0f, einschließlich direkter Gegenüberstellung der geänderten Zeilen und LaTeX-Ausdrücke vor dem Literaturverzeichnis:

- 505 mathematische Ausdrücke vorher, 507 nachher.
- Ein ersetzter Ausdruck: Maximum für κ' nun mit 1≤L<L₁ (E2).
- Zwei zusätzliche Ausdrücke: a'/M und a' in der Bezugnahme auf Paper 218 (E1).
- E1 präzisiert richtig, dass a' das multiplikative Inverse von h/gcd(h,n) modulo M ist.
- Sonstige Änderungen: Titel ausgelagert; Quellen nummeriert und verlinkt; Reproduktions- und Supplement-Verweise ergänzt; redaktionelle Formulierung einer bereits dokumentierten Reproduktion.
- Kein Lean-Quelltext oder Toolchain im Vergleich geändert.
- Hauptsätze, Beweise und numerische Tabellen unverändert.

Die mathematische Abnahme von 65d00e3 gilt damit inhaltlich fort. Keine erneute mathematische Gesamtbegutachtung durchgeführt.

## 4. Literatur und Zitatzuordnung

| Nr. | Referenz | Befund |
|---|---|---|
| 1 | Böhm–Sontacchi | Archivlink passend zur bibliographischen Angabe und Zyklusgleichung |
| 2 | rStation 8/v2 | Syracuse-Zähler und modulare Gegenbeispiele; Versionslink korrekt |
| 3 | Haagerup–Larsen | DOI 10.1006/jfan.2000.3610; Brown measure, passend |
| 4 | Lagarias | DOI 10.4064/aa-56-1-33-53; rationale Zyklen und Verteilungsschranken, passend |
| 5 | Baker–Wüstholz | DOI 10.1017/CBO9780511542862; Linearformen in Logarithmen, passend |
| 6 | Terras | DOI 10.4064/aa-30-3-241-252; Paritätsvektoren, passend |
| 7 | Everett | DOI 10.1016/0001-8708(77)90087-1; Paritätsvektoren, passend |
| 8 | Chung–Diaconis–Graham | DOI 10.1214/aop/1176992088; affine Zufallsprozesse, passend |
| 9 | Hildebrand | DOI 10.1214/aop/1176989264; bibliographisch plausibel/passend |
| 10 | Eberhard–Varjú | DOI 10.1007/s00440-020-01009-1; Mischzeit, passend |
| 11 | rStation 216/v1 | Nennerwachstum, Versionslink korrekt |
| 12 | rStation 218/v3 | Mismatch-Ungleichung und Nennerwachstum, Versionslink korrekt |
| 13 | Armstrong | Repository mit festem Commit d99505d; Forschungsnotizen, passend |
| 14 | Belaga | DOI 10.4064/aa106-2-9; Zyklusminimum, passend |

Die Zuordnungen sind bibliographisch und inhaltlich plausibel; die externe Literaturprüfung war ein Plausibilitäts-/Metadatenabgleich, keine unabhängige Volltextprüfung sämtlicher importierter Resultate. Die Reihenfolge des ersten Auftretens ist korrekt. Die gruppierte Zitierweise [11, 12] ist verständlich; getrennte [11] [12] wären optional für einen möglicherweise strengeren automatischen Parser. Keine neue Prioritätsbehauptung.

## 5. Gekürztes Abstract

Die Kürzung bewahrt:
- festen Modulus, Teilerfremdheit zu 6 und innere Paritätsdichte;
- exponentielle Nullresthäufigkeit, auch für primitive Wörter;
- affine Transferoperatoren und Beweisstrategie;
- Transfer auf unbeschränkte Syracuse-Kompositionen;
- Abgrenzung der Gegenbeispiele aus Paper 8;
- Lean-Formalisierung des Hauptsatzes und Transfers für alle Wörter;
- Relationengitter-Spur für Primzahlen p≥5;
- spektrale Untergrenzen und die Begrenzung auf feste Moduli;
- die Entropievermutung als offene Frage.

Keine neue substantielle Behauptung. Die Formulierung zu den normierten Spektralradien ist etwas komprimiert: präziser wären „certify lower bounds above 0.8 for the normalized spectral radii at r=γ/(1−γ)“. Die nachgewiesenen Untergrenzen und der Auswertungspunkt sind im Haupttext eindeutig. Kein Einreichungsblocker. Ein explizites L≥1 im Abstract wäre ebenfalls rein redaktionell; im Haupttext ist es vorhanden und die Dichtebedingung setzt positive Länge voraus.

## 6. Nicht blockierende Hinweise

### C-01 – Reproduktionsbefehle (konkret)

In §10 nennt der Befehl für certified_lower_bounds.py nur mpmath als Abhängigkeit. Das tatsächliche Skript importiert zusätzlich numpy. Das Supplement-Manifest und docs/RELEASE-v2.md nennen bereits beide Abhängigkeiten. Für einen Leser, der nur §10 verwendet, wäre „needs numpy and mpmath“ klarer.

Das Supplement-Erstellungsskript erzeugt in README.md außerdem den Befehl python3 skripte/check_axioms.py ohne Argumente. Der tatsächliche Checker erwartet Paare aus Ausgabedatei und Lean-Quelldatei und gibt ohne diese Argumente Exit 2 zurück. Der richtige Aufruf aus dem Lean-Projektordner ist:

    lake env lean CollatzLean/AxiomReport.lean > axioms.txt
    python3 skripte/check_axioms.py axioms.txt CollatzLean/AxiomReport.lean

Auch docs/RELEASE-v2.md §6 enthält den verkürzten Checker-Aufruf. Der eigentliche Lean-Build und die Ausgabe von AxiomReport funktionieren unabhängig davon; die dokumentierte Evidenz ist vorhanden und der Checker selbst korrekt aufrufbar. Kein wissenschaftlicher Einreichungsblocker. Der Agent kann den korrigierten Aufruf ohne Manuskriptänderung verwenden.

### C-02 – Metadaten und API

skripte/build_rstation_metadata.py setzt problem_name=collatz, übernimmt statement_version aus einem numerischen Argument, liest Titel/Abstract aus separaten Dateien und liefert sechs sachlich passende Tags. JSON-Escaping erfolgt durch json.dump. Das Wortlimit wird kontrolliert. Das README beschreibt eine neue Einreichung ohne paper_id/change_summary und einen Multipart-Aufruf.

Da api.md nicht verfügbar war, sind Feldpflichten, Tag-Beschränkungen und genaue Multipart-Syntax nicht abschließend gegen den aktuellen Vertrag verifiziert. Der bereits registrierte Agent konan108 soll vor dem Upload seine aktuellen API-Unterlagen prüfen, die gültige statement_version und geeignete vorhandene Tags abrufen sowie Kontostatus/Cooldown kontrollieren. Publikationsrechte und Zustimmung zu den Nutzungsbedingungen liegen ebenfalls in dessen Verantwortungsbereich. Keine API-Registrierung oder Submission durch ChatGPT.

### C-03 – Reproduzierbarkeit und feste Links

Die fest referenzierten Repository-Inhalte und die ZIP-Datei erfüllen die strukturellen Anforderungen. Die ZIP wurde hier nicht tatsächlich entpackt, die numerischen Programme und Lean nicht erneut ausgeführt. Die öffentliche Erreichbarkeit der GitHub-Links ohne Account muss vor Einreichung sichergestellt werden. Die Formulierung in §10 „later commits change only text and records“ ist angesichts der neu hinzugefügten Packaging-Skripte nicht wörtlich vollständig; hinsichtlich der mathematischen Lean-Quellen ist sie korrekt.

## 7. Abschluss

**SUBMISSION_READY_WITH_NOTES**

Kein konkreter mathematischer oder publizistischer Blocker im geprüften Bereich festgestellt. Die dokumentierten Hinweise sind keine Aufforderung zu einer neuen Review-Schleife. Die abschließenden technischen API- und Zugriffschecks gehören zur eigentlichen Einreichung durch den vorhandenen Agenten. Keine neue mathematische Prüfung, keine Erweiterung, keine Stilüberarbeitung.

Nur dieser Review-Bericht wird hinzugefügt; Paper, Lean, Metadaten und Supplement werden nicht geändert.
