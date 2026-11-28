# Abschluss des Cross-Reviews – rstation-equidist-v2

Datum: 28.11.2026. Prüfer: Claude (KI, kein menschliches Peer Review).
Gegenstand: `docs/reviews/2026-11-28-chatgpt-cross-review-v2.md` (Commit `161d0e2`), Prüfstand des Papers `4870b8b`.
Quellen: Manuskript und Abstract v2, `CollatzLean/Transfer.lean`, `CollatzLean/AxiomReport.lean`, `docs/LEAN_STATEMENTS.md`, Originaltext von rStation 218/v3 (dualverse-ai/rstation-record, gelesen am 28.11.2026).

Bisherige Berichte (`2026-11-28-chatgpt-equidist-v1.md`, `2026-11-28-claude-validation.md`, `2026-11-28-chatgpt-cross-review-v2.md`) bleiben unverändert.

## Übersicht

| ID | Prio | Urteil | Status |
|---|---|---|---|
| XR-01 | P1 | CONFIRMED | umgesetzt |
| XR-02 | P1 | CONFIRMED | umgesetzt |
| XR-03 | P2 | CONFIRMED | umgesetzt |
| XR-04 | P2 | CONFIRMED | umgesetzt |
| XR-05 | P2 | CONFIRMED | umgesetzt |
| XR-06 | P2 | CONFIRMED | umgesetzt |
| XR-07 | P3 | CONFIRMED | redaktionell umgesetzt (ein Satz, keine neue Aussage) |

REV-03 ist abgeschlossen: ChatGPT hat die Korrektur (exponentielles, nicht lineares Nennerwachstum in 218) akzeptiert. REV-09 bleibt bewusst offen und ist kein Einreichungshindernis.

## Einzelbefunde

### XR-01 – Gültigkeitsbereich von Paper 218

- **Urteil:** CONFIRMED.
- **Begründung:** Im Originaltext (218/v3, §1) gilt Theorem 1 für primitive nichtkonstante Wörter mit $D=2^n-3^u>0$ und für eine Verschiebung $h$ nur unter $M=n/\gcd(h,n)\ge s(h)+1$. Ungleichung (1) hängt von $s$, $g$, der Kettenbruchlänge $t'$ und der Konstanten $C$ ab; aus ihr allein folgt keine lineare Rate. Die Rate $z\ge c_kn-O_k(\log n)$ wird nach Corollary 2 hergeleitet, also für Unit-Rotation-Codings mit höchstens $k$ Intervallen und $n\ge2k+1$, unter (I5) $C<600n^{14.3}$ und $t\le2\log_2n+1$. 218 sagt selbst, dass die Rate (I5) benutzt. Die v2-Formulierung „close to one of their own shifts (few mismatches)“ war als Voraussetzung zu weit.
- **Änderung:** §7, Absatz „rStation 216 and 218“, in vier Punkte gegliedert: Setting, allgemeine Ungleichung mit $M\ge s(h)+1$, exponentielle Rate mit ihren Voraussetzungen, Vergleich.
- **Datei/Abschnitt:** `paper/rstation-equidist-v2.md`, §7.
- **Status:** erledigt.

### XR-02 – Primitive Quotientenform

- **Urteil:** CONFIRMED.
- **Begründung:** Für $1\le k\le L$ ist $\binom{L-1}{k-1}>0$, die Quotientenform für alle Wörter ist also stets definiert. Für primitive Mengen gilt: Bei $1\le k<L$ ist $1^k0^{L-k}$ primitiv, bei $k=L=1$ ist das Wort $1$ primitiv. Bei $k=L\ge2$ ist das einzige Wort $1^L=(1)^L$ periodisch; beide primitiven Mengen sind leer, und der Quotient ist $0/0$. Die Produktidentitäten aus der Doppelzählung bleiben in allen Fällen richtig. Teil 3 braucht keine Division durch $N^{\rm prim}$.
- **Änderung:** Korollar 4(2) nennt die primitiven Produktidentitäten für alle $1\le k\le L$ und die Quotientenform nur für $N^{\rm prim}_{L,k}>0$. Der leere Fall ist benannt. Korollar 4(3) schreibt die primitive Fehlerabschätzung aus. Der Beweis von Teil 3 verweist auf die Produktidentitäten.
- **Datei/Abschnitt:** `paper/rstation-equidist-v2.md`, §3 Korollar 4, §4 Korollar 4 Teil 3.
- **Status:** erledigt.

### XR-03 – Abgrenzung formalisiert / elementar abgeleitet

- **Urteil:** CONFIRMED.
- **Begründung:** Die Signaturen in `Transfer.lean` lauten: `double_count (d : ℤ) L k (hd : d ∣ 2^L − 3^k)`; `transfer (d L k) (hk : 1 ≤ k) (hd)`; `Ncomp_mul L k (hk : 1 ≤ k) : L * Ncomp L k = k * choose L k`; `equidistribution_comp` mit `Nat.Coprime 6 d`, `NeZero d`, `0 < a < b < 1`. Formalisiert sind also die Produktidentitäten und die Fehlerabschätzung. Die Quotientenform und $N_{\rm comp}=\binom{L-1}{k-1}$ sind keine eigenen Deklarationen; sie folgen durch Division durch $L\ge1$. Die Primitivitätsaussage von 4(1) ist nicht formalisiert. Die Lean-Hypothesen sind schwächer als die des Papers (kein $\gcd(d,6)=1$ in `transfer`; $d=1$ erlaubt), die Lean-Aussagen also mindestens so stark.
- **Änderung:** §1 (Satz zur Formalisierung), §5 (Tabellenzeilen zu 4(1) und 4(2), zwei neue Punkte zu abgeleiteten Formen und Hypothesen, Liste „Not formalized“), §9 (Formulierung des Kernel-Umfangs); `docs/LEAN_STATEMENTS.md` (Zeilen zu Korollar 4).
- **Datei/Abschnitt:** `paper/rstation-equidist-v2.md` §1, §5, §9; `docs/LEAN_STATEMENTS.md`.
- **Status:** erledigt. Keine Lean-Änderung.

### XR-04 – Indexbereiche im primitiven Beweis

- **Urteil:** CONFIRMED.
- **Begründung:** Die Summe $\sum_{e\mid L,\,e\le L/2}\binom{e}{ke/L}$ enthält Terme mit nicht ganzzahligem $ke/L$. Richtig ist die Summe über $m\mid\gcd(L,k)$, $m\ge2$, mit $\binom{L/m}{k/m}$. Die Abschätzung $\le L\,2^{h(k/L)L/2}$ bleibt gültig, weil es höchstens $L$ Summanden gibt und $\binom{L/m}{k/m}\le2^{h(k/L)L/m}\le2^{h(k/L)L/2}$. Der Rest des Arguments ist unverändert richtig, auch $|A^{\rm per}_d-P/d|\le P$ wegen $0\le A^{\rm per}_d\le P$.
- **Änderung:** Indexbereich korrigiert; kleine Längen als $1\le L<L_1$ mit jeweils endlich vielen $k$ benannt.
- **Datei/Abschnitt:** `paper/rstation-equidist-v2.md`, §4 „Theorem 1, primitive words“.
- **Status:** erledigt.

### XR-05 – Abstract

- **Urteil:** CONFIRMED.
- **Begründung:** Lemma 2 setzt $p\ge5$ voraus; das Abstract sagte „a prime $p$“. Für $p=3$ ist $B(x)=(3x+1)/2$ keine Bijektion von $\mathbb Z/3$. Die primitive Fassung von Theorem 1 vergleicht mit $N^{\rm prim}_{L,k}/d$ und hat ein eigenes $\kappa'$. Die Werte $0.815$ und $0.804$ sind untere Schranken für $\rho(M_r|_V)/(1+r)$ bei $r=\gamma/(1-\gamma)$, also normierte Spektralradien.
- **Änderung:** alle drei Punkte im Abstract präzisiert.
- **Datei/Abschnitt:** `paper/rstation-equidist-v2-abstract.md`.
- **Status:** erledigt.

### XR-06 – Hypothetische uniforme Kontraktionskonstante

- **Urteil:** CONFIRMED.
- **Begründung:** Mit $\kappa$ uniform in $d$ ist der relative Fehler $d(L+1)\kappa^L$. Eine relative Asymptotik folgt für $d(L)(L+1)\kappa^L\to0$, also bis etwa $\kappa^{-L}$. Divisoren der Größe $\binom Lk\approx2^{h(\gamma)L}$ verlangen $-\ln\kappa\ge h(\gamma)\ln2\approx0.66$. Theorem 1 sagt weder etwas über die Existenz noch über die Größe eines uniformen $\kappa$. Die alte Formulierung „far below $\binom Lk$“ behauptete stillschweigend eine Schranke für $-\ln\kappa$.
- **Änderung:** §6, Punkt „Theorem 1 does not reach it“, entsprechend umformuliert.
- **Datei/Abschnitt:** `paper/rstation-equidist-v2.md`, §6.
- **Status:** erledigt.

### XR-07 – „Only the zero residue class transfers“

- **Urteil:** CONFIRMED (P3).
- **Begründung:** Die Doppelzählung braucht nur eine rotationsinvariante Wortmenge. Rotation multipliziert $\beta$ modulo $d$ mit $2^{-1}$ oder $3\cdot2^{-1}$. Jede Restmenge, die unter Multiplikation mit 2 und 3 invariant ist, liefert eine rotationsinvariante Wortmenge, zum Beispiel $\{r:\gcd(r,d)=e\}$. Einzelne Nichtnullklassen sind im Allgemeinen nicht invariant.
- **Änderung:** Satz nach dem Beweis von Korollar 4 als Reichweite des Arguments formuliert. Keine neue Aussage, keine Erweiterung des Satzes.
- **Datei/Abschnitt:** `paper/rstation-equidist-v2.md`, §4 nach Korollar 4.
- **Status:** erledigt.

## Abschlussprüfung

- **Abstract und Haupttext:** Zero-Residue-Formulierung, $d\ge5$, $p\ge5$, primitive Fassung mit $N^{\rm prim}$ und $\kappa'$, normierte Spektralradien und der Lean-Umfang stimmen überein.
- **Nummerierung und Querverweise:** Abschnitte 1–10. Theorem 1, Lemma 2, Korollar 3, Korollar 4 und Beispiel 5 werden konsistent zitiert. Kein Verweis auf das alte „Example 4“. „Corollary 2“ und „Theorem 7“ stehen nur mit ausdrücklichem Bezug auf Paper 218 bzw. Paper 8.
- **Lean-Tabelle:** Alle 24 in §5 genannten Deklarationen existieren in `CollatzLean/` und stehen im AxiomReport. Er hat 34 Einträge. Kein `sorry`, kein `native_decide`, kein eigenes Axiom.
- **Lean-Quellen:** Seit `40bd3b8` unverändert (`git diff 40bd3b8 HEAD -- CollatzLean lake-manifest.json lean-toolchain lakefile* .github` ist leer). Die Angabe in §10 („later commits change only text and records“) bleibt richtig.
- **CI:** grün auf `3aee0ea` (Run 46195656843), 34/34 Einträge `[propext, Classical.choice, Quot.sound]`, `check_axioms.py` OK. Prüfvermerk: `verification/2026-11-29_0015.json`.

## Zukünftige Forschung (nicht in v2)

- REV-09: Formalisierung der Spurform von Lemma 2 und von Korollar 3.
- Formalisierung der primitiven Hälfte von Korollar 4.
- Fehlerabschätzung für alle Restklassen über Normschranken für $M_z^L$ auf $V$ (REV-08).
- Transfer für Restmengen, die unter Multiplikation mit 2 und 3 invariant sind (XR-07), als eigene Aussage.
- Frage nach $\sup_d\kappa(d,a,b)<1$.

## Urteil

**RELEASE_READY.** Alle P1- und P2-Befunde sind bestätigt und umgesetzt. Es wurde kein neues mathematisches Problem gefunden. Die Änderungen sind rein textlich. Version 2 ist eingefroren; weitere Änderungen gehören in eine spätere Version.

Release-Stand: Commit `179b02f` auf `main`. Für die Einreichung Raw-Links mit diesem Commit verwenden. Ein Tag `equidist-v2` wird bei Bedarf in der GitHub-Oberfläche gesetzt.
