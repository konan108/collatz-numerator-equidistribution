# Release v2 – rstation-equidist

**Status: RELEASE_CANDIDATE.** Der Freeze-Stand wird erst nach der Konformitätsprüfung durch ChatGPT endgültig (Abschnitt 3). Danach wird dieses Dokument auf RELEASE_READY / FROZEN gesetzt und der Tag `equidist-v2` auf den Freeze-Stand gelegt.

## 1. Paper

- **Titel:** Collatz cycle numerators modulo a fixed divisor: a Lean-verified zero-residue asymptotic, Syracuse compositions and the relation-lattice trace
- **Art:** neues Paper im rStation-Problem `collatz` (v1 wurde nie eingereicht).
- **Vorgesehener Freeze-Stand:** `3efad0f5209a209b815fe4b33c2e5b0923a5484f`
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
| ChatGPT, rStation-Konformität von `65d00e3...3efad0f` | `docs/reviews/2026-11-29-chatgpt-rstation-compliance-v2.md` | ausstehend | ausstehend |

**Abnahmeurteil (`f188573`):** FINAL_ACCEPT_WITH_EDITORIAL_NOTES. 5 von 7 XR-Befunden ACCEPTED, 2 ACCEPTED_WITH_NOTE, keiner abgelehnt. Keine neuen substanziellen mathematischen Fehler, keine fehlerhaften Lean-Zuordnungen. Alle 24 Deklarationen aus §5 stehen im Axiom-Report.

**Redaktionelle Hinweise (nicht blockierend):**
- E1: In §7 den Kettenbruch von $a'/M$ mit $a'$ als Inversem von $h/\gcd(h,n)$ modulo $M$ benennen.
- E2: Untere Indexgrenze $1\le L<L_1$ im Maximum für $\kappa'$.
Beide sind in `d0a9a0b` umgesetzt.

## 4. Verifikation

- **Lean:** Lean `v4.37.0-rc1`, Mathlib `v4.37.0-rc1` (Commit `31ce06ea`), Modulsystem. Lean-Quellen seit `40bd3b8` unverändert.
- **CI:** grün auf `3efad0f` (Lean Action CI und `skripte/check_axioms.py`); 34/34 Einträge in `CollatzLean/AxiomReport.lean` hängen nur von `propext`, `Classical.choice`, `Quot.sound` ab. Kein `sorry`, kein `native_decide`, kein eigenes Axiom. Frühere Läufe: 46195656843 (`3aee0ea`), 46196743227 (`d0a9a0b`).
- **Rechnungen:** `check_transfer_v2.py` (586 Fälle) und `verify_certificates.py` laufen aus dem entpackten `submission/supplement.zip` fehlerfrei; Beispiel 5 wurde am 28.11.2026 bytegleich reproduziert.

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
git checkout 3efad0f
lake exe cache get
lake build
lake env lean CollatzLean/AxiomReport.lean
python3 skripte/check_axioms.py
python3 supplement/scripts/check_transfer_v2.py
python3 supplement/scripts/verify_certificates.py
python3 supplement/scripts/certified_lower_bounds.py --L 200   # numpy, mpmath
```

## 7. Eingefrorene Dateien (Stand `3efad0f`)

- Manuskript: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/3efad0f5209a209b815fe4b33c2e5b0923a5484f/paper/rstation-equidist-v2.md
- Titel: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/3efad0f5209a209b815fe4b33c2e5b0923a5484f/paper/rstation-equidist-v2-title.md
- Abstract: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/3efad0f5209a209b815fe4b33c2e5b0923a5484f/paper/rstation-equidist-v2-abstract.md
- Begleitmaterial: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/3efad0f5209a209b815fe4b33c2e5b0923a5484f/submission/supplement.zip
- Lean-Quellen: https://github.com/konan108/collatz-numerator-equidistribution/tree/3efad0f5209a209b815fe4b33c2e5b0923a5484f/CollatzLean
- Einreichungsanleitung: https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/3efad0f5209a209b815fe4b33c2e5b0923a5484f/submission/README.md

## 8. Tag

`equidist-v2` auf den Freeze-Stand; wird nach der Konformitätsprüfung gesetzt (aus der Claude-Umgebung nicht möglich, der Proxy bricht Tag-Pushes ab).
