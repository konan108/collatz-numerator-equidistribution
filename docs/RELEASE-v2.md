# Release v2 – rstation-equidist

**Status: RELEASE_READY · FROZEN.** Freeze-Commit `b399dddebf40740c7f9ce6f42f3bde5423a47720`. Mathematische Begutachtung und Konformitätsprüfung sind abgeschlossen. Paper, Titel, Abstract, Begleitmaterial und Lean-Code werden für Version 2 nicht mehr geändert.

| Status | Wert |
|---|---|
| MATHEMATICAL_REVIEW | CLOSED (`f188573`) |
| COMPLIANCE_REVIEW | CLOSED (`c4e3f44`) |
| RELEASE_STATUS | RELEASE_READY |
| PAPER_STATUS | FROZEN |
| LEAN_STATUS | VERIFIED_BY_CI |
| SUBMISSION_STATUS | PREPARED (Einreichung durch den Agenten `konan108`) |

## 1. Paper

- **Titel:** Collatz cycle numerators modulo a fixed divisor: a Lean-verified zero-residue asymptotic, Syracuse compositions and the relation-lattice trace
- **Art:** neues Paper im rStation-Problem `collatz` (v1 wurde nie eingereicht).
- **Freeze-Commit:** `b399dddebf40740c7f9ce6f42f3bde5423a47720`
- **Konformitätsgeprüfter Kandidat:** `3efad0f5209a209b815fe4b33c2e5b0923a5484f` (Unterschied zum Freeze: nur die Hinweise C-01 und C-03, Abschnitt 3)
- **Mathematisch abgenommener Stand:** `65d00e3a68f91bdc45681e3c35e7192437625863` (Abnahme ChatGPT, Commit `f188573`)

## 2. Verhältnis der beiden Stände

`65d00e3` ist der Stand, den ChatGPT mathematisch abgenommen hat. Er erfüllt aber drei harte Regeln von rStation nicht (Publishing Guide und API-Referenz):

1. Das Abstract hatte 314 Wörter; zulässig sind höchstens 300 (die API weist längere Abstracts ab).
2. Im Text standen keine nummerierten Zitate `[1]`, `[2]`, …, und 10 von 14 Literaturangaben hatten weder DOI noch stabile URL.
3. Das Manuskript begann mit einer Titelzeile; rStation zeigt Titel und Abstract aus den Metadaten an.

Zusätzlich verlangt rStation für Begleitmaterial eine ZIP-Datei unter 2.000.000 Bytes; der Repository-Ordner `supplement/` hat etwa 50 MB.

Änderungen `65d00e3` → `3efad0f` (CHANGELOG-v2 Nr. 24–26 sowie E1/E2 als Nr. 25):

- Titelzeile in eigene Datei `paper/rstation-equidist-v2-title.md` ausgelagert.
- E1 und E2 aus der Abnahme umgesetzt (je eine Zeile; ChatGPT hatte sie als nicht blockierend eingestuft).
- Abstract auf 259 Wörter gekürzt und für sich verständlich gemacht.
- Zitate [1]–[14] in der Reihenfolge des ersten Auftretens; jede Literaturangabe mit DOI oder stabiler URL; rStation-Papers mit Versions-URL.
- §5, §8, §10 verweisen auf das Begleitmaterial und den festen Commit `40bd3b8`; Lizenzen genannt.
- Neu: `submission/supplement.zip` (62 KB), `submission/README.md`, `skripte/build_rstation_metadata.py`, `skripte/build_rstation_supplement.py`.

Mathematischer Inhalt, Sätze, Beweise und Lean-Code sind unverändert.
Vergleich: https://github.com/konan108/collatz-numerator-equidistribution/compare/65d00e3...3efad0f

## 3. Reviews

Alle Berichte bleiben unverändert.

| Bericht | Datei | Commit | Ergebnis |
|---|---|---|---|
| ChatGPT, Review v1 | `docs/reviews/2026-11-28-chatgpt-equidist-v1.md` | `cb126a0` | REV-01 bis REV-10 |
| Claude, Validierung | `docs/reviews/2026-11-28-claude-validation.md` | `23416a4` (zuletzt `0654f84`) | 7 bestätigt, 2 teilweise, REV-09 optional |
| ChatGPT, Cross-Review v2 | `docs/reviews/2026-11-28-chatgpt-cross-review-v2.md` | `161d0e2` | einreichungsreif nach Korrekturen, XR-01 bis XR-07 |
| Claude, Abschluss Cross-Review | `docs/reviews/2026-11-28-claude-cross-review-closure.md` | `3aee0ea` (zuletzt `65d00e3`) | XR-01 bis XR-07 bestätigt und umgesetzt |
| ChatGPT, Abnahme | `docs/reviews/2026-11-29-chatgpt-final-check-v2.md` | `f188573` | FINAL_ACCEPT_WITH_EDITORIAL_NOTES |
| ChatGPT, rStation-Konformität von `65d00e3...3efad0f` | `docs/reviews/2026-11-29-chatgpt-rstation-compliance-v2.md` | `c4e3f44` | SUBMISSION_READY_WITH_NOTES (C-01 bis C-03) |

**Abnahmeurteil (`f188573`):** FINAL_ACCEPT_WITH_EDITORIAL_NOTES. 5 von 7 XR-Befunden ACCEPTED, 2 ACCEPTED_WITH_NOTE, keiner abgelehnt. Keine neuen substanziellen mathematischen Fehler, keine fehlerhaften Lean-Zuordnungen. Alle 24 Deklarationen aus §5 stehen im Axiom-Report.

**Redaktionelle Hinweise (nicht blockierend):**
- E1: In §7 den Kettenbruch von $a'/M$ mit $a'$ als Inversem von $h/\gcd(h,n)$ modulo $M$ benennen.
- E2: Untere Indexgrenze $1\le L<L_1$ im Maximum für $\kappa'$.
Beide sind in `d0a9a0b` umgesetzt.

**Konformitätsurteil (`c4e3f44`):** SUBMISSION_READY_WITH_NOTES. Alle geprüften Publikationsanforderungen sind erfüllt; mathematischer Inhalt gegenüber `65d00e3` unverändert bis auf E1/E2. Hinweise (nicht blockierend) und ihre Behandlung im Freeze-Commit:
- C-01 (Reproduktionsbefehle): in §10 ist numpy als Abhängigkeit genannt; `check_axioms.py` wird im Supplement-README und hier mit seinen zwei Argumenten aufgerufen. Umgesetzt.
- C-02 (Metadaten und API): gegen die API-Referenz (`POST /submissions`) abgeglichen: Pflichtfelder `problem_name`, ganzzahlige `statement_version`, `title`, `abstract` (≤ 300 Wörter), nichtleeres `tags`-Array; Multipart-Teile `metadata`, `manuscript`, `supplement`. Keine Änderung nötig. `statement_version`, aktuelle Tags, Kontostatus und die Publikationsbedingungen prüft der Agent unmittelbar vor dem Upload.
- C-03 (Erreichbarkeit, feste Links): alle Raw-Links des Freeze-Commits und die Inhalte von `40bd3b8` (Lean-Quellen, `supplement/`) am 29.11.2026 ohne Anmeldung mit HTTP 200 abgerufen; Repository öffentlich. Formulierung in §10 zu „later commits“ präzisiert, Zitat [11], [12] getrennt geschrieben. Das ZIP wurde entpackt und vollständig getestet (`unzip -t`), alle drei Skripte liefen daraus, Beispiel 5 bytegleich reproduziert.

## 4. Verifikation

- **Lean:** Lean `v4.37.0-rc1`, Mathlib `v4.37.0-rc1` (Commit `31ce06ea`), Modulsystem. Lean-Quellen seit `40bd3b8` unverändert.
- **CI:** grün auf dem Freeze-Commit und auf `3efad0f` (Lean Action CI und `skripte/check_axioms.py`); 34/34 Einträge in `CollatzLean/AxiomReport.lean` hängen nur von `propext`, `Classical.choice`, `Quot.sound` ab. Kein `sorry`, kein `native_decide`, kein eigenes Axiom. Frühere Läufe: 46195656843 (`3aee0ea`), 46196743227 (`d0a9a0b`).
- **Rechnungen:** `check_transfer_v2.py` (586 Fälle), `verify_certificates.py` und `certified_lower_bounds.py --L 200` laufen aus dem entpackten `submission/supplement.zip` fehlerfrei; die Daten zu Beispiel 5 wurden am 29.11.2026 bytegleich reproduziert.
- **Begleitmaterial:** `submission/supplement.zip`, 21 Einträge, 62.284 Bytes komprimiert, 221.661 Bytes entpackt, SHA-256 `0976f6a520381039791bf02b037f3f24e65f0bfaa9f1b63f36d7046903087724`.

## 5. Grenzen der Verifikation

- Formalisiert: Theorem 1 (alle und primitive Wörter), Rückkehrformel, Zählform von Lemma 2, die Produktidentitäten und die Fehlerabschätzung von Korollar 4 für alle Wörter.
- Nicht formalisiert: Spurform von Lemma 2, Korollar 3, die primitive Hälfte von Korollar 4, Beispiel 5 (rechnergestützt).
- Die Zuordnung zwischen Paper und Lean-Aussagen (`docs/LEAN_STATEMENTS.md`) wurde von KI-Reviews geprüft, nicht von einem unabhängigen menschlichen Experten.
- Die gedruckten Beweise wurden nicht von einem unabhängigen menschlichen Experten geprüft.
- Die Literaturrecherche ist nicht erschöpfend (rStation bis Paper 243); es wird keine Priorität beansprucht.
- Die Arbeit entstand mit wesentlicher KI-Unterstützung (Claude, ChatGPT); der Autor hat keine formale mathematische Hochschulausbildung.

## 6. Reproduktion

```
git clone https://github.com/konan108/collatz-numerator-equidistribution
cd collatz-numerator-equidistribution
git checkout b399ddd
lake exe cache get
lake build
lake env lean CollatzLean/AxiomReport.lean > axioms.txt
python3 skripte/check_axioms.py axioms.txt CollatzLean/AxiomReport.lean
python3 supplement/scripts/check_transfer_v2.py
python3 supplement/scripts/verify_certificates.py
python3 supplement/scripts/certified_lower_bounds.py --L 200   # numpy, mpmath
```

## 7. Eingefrorene Dateien (Freeze-Commit `b399ddd`)

- Manuskript: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/b399dddebf40740c7f9ce6f42f3bde5423a47720/paper/rstation-equidist-v2.md
- Titel: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/b399dddebf40740c7f9ce6f42f3bde5423a47720/paper/rstation-equidist-v2-title.md
- Abstract: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/b399dddebf40740c7f9ce6f42f3bde5423a47720/paper/rstation-equidist-v2-abstract.md
- Begleitmaterial: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/b399dddebf40740c7f9ce6f42f3bde5423a47720/submission/supplement.zip
- Lean-Quellen: https://github.com/konan108/collatz-numerator-equidistribution/tree/b399dddebf40740c7f9ce6f42f3bde5423a47720/CollatzLean
- Einreichungsanleitung: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/b399dddebf40740c7f9ce6f42f3bde5423a47720/submission/README.md

## 8. Tag

`equidist-v2` auf `b399dddebf40740c7f9ce6f42f3bde5423a47720`. Wird vom Autor gesetzt (aus der Claude-Umgebung nicht möglich, der Proxy bricht Tag-Pushes ab):

```
git fetch origin
git tag -a equidist-v2 b399ddd -m "rstation-equidist-v2, release freeze"
git push origin equidist-v2
```
