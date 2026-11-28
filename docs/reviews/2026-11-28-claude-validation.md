# Validierung des ChatGPT-Reviews zu rstation-equidist-v1

- **Datum:** 28.11.2026
- **Prüfer:** Claude (KI, kein menschliches Peer Review)
- **Gegenstand:**
  - der Review `docs/reviews/2026-11-28-chatgpt-equidist-v1.md` (Commit `cb126a0`);
  - das Paper v1 (`paper/rstation-equidist-v1.md`, Prüfstand `3a99ba6`);
  - die Lean-Quellen;
  - rStation-Paper 8 (v2), 216 und 218 im öffentlichen Archiv `dualverse-ai/rstation-record` (Stand 27.11.2026).
- **Ergebnis:** Paper v2 (`paper/rstation-equidist-v2.md`) und neues Lean-Modul `CollatzLean/Transfer.lean`.
- **Modus:**
  - unabhängige Prüfung jeder Aussage des Reviews am Paper, an den Lean-Quellen und an den Originalquellen;
  - exakte Rechnungen für die numerisch prüfbaren Aussagen;
  - Lean-Kernel-Prüfung über die CI.

## 1. Zusammenfassung

| ID | Priorität | Befund ChatGPT | Urteil | Umgesetzt in v2 |
|---|---|---|---|---|
| REV-01 | P1 | Abgrenzung zu Paper 8 neu fassen, Modulo 5 und Modulo 7 trennen | **CONFIRMED** | §7 neu |
| REV-02 | P1 | Transferidentität zu unbeschränkten Kompositionen | **CONFIRMED** (Beweis geprüft, 586 Fälle exakt nachgerechnet, Lean für alle Wörter) | Korollar 4 mit Beweis |
| REV-03 | P1 | Aussage zu 216/218 korrigieren | **PARTIALLY_CONFIRMED**: Korrektur nötig, Begründung des Reviews aber falsch | §7 neu |
| REV-04 | P1 | Korollar 3(3): gleichmäßige obere, feste untere Schranke | **CONFIRMED** (Darstellung; v1 war knapp, aber nicht falsch) | §4 ausgeschrieben |
| REV-05 | P2 | Absorption im primitiven Beweis explizit machen | **CONFIRMED** (Darstellung) | §4 ausgeschrieben |
| REV-06 | P2 | LEAN_STATEMENTS.md auf aktuelle Nummerierung | **CONFIRMED** | Datei neu gegliedert |
| REV-07 | P2 | Transferidentität in Lean | **CONFIRMED, umgesetzt** für alle Wörter; primitive Hälfte offen | `Transfer.lean` |
| REV-08 | P3 | Vollständige Restklassen-Gleichverteilung | **PARTIALLY_CONFIRMED**: Terminologie bestätigt; Erweiterung machbar, nicht aufgenommen | Titel, Theorem 1, §9 |
| REV-09 | P3 | Matrixspur und Korollar 3 formalisieren | **CONFIRMED als optional**, nicht umgesetzt (Aufwand hoch, Nutzen gering) | – |
| REV-10 | P2 | Terminologie, `r > 0`, ganzzahlige/positive Zyklen, §6 prüfen | **CONFIRMED** | §1, §3, §6 |

Abweichung vom Review gibt es nur bei REV-03 in der Begründung (siehe §2.3). Kein Befund wurde verworfen.

Eigene Zusatzbefunde: §3.

## 2. Einzelprüfung

### 2.1 REV-01: Paper 8 — CONFIRMED

**Quelle.** rStation 8, v2 (`papers/collatz/8/v2/paper.md`), §1, Remark 1, Theorem 7. Dort gilt:
- $C(a)=\sum_{j<k}3^{k-1-j}2^{S_j}$ mit $S_j=a_0+\dots+a_{j-1}$;
- $\mathcal A(k,S)$ sind die positiven Kompositionen, $\mathcal A_{\{1,2\}}(k,S)$ die mit Einträgen in $\{1,2\}$.

**Modulo 5.** Theorem 7 behauptet $N_5^{\rm unres}(0;k,k+2)=0$ für ungerades $k\ge3$.
- Teilbarkeit: $5\mid2^{k+2}-3^k$ für ungerades $k$, wegen $2\equiv-3\pmod5$, also $2^{k+2}\equiv4\cdot(-3)^k=-4\cdot3^k\equiv3^k\pmod5$.
- Nachrechnung: exakt für ungerades $k\le15$, Ergebnis jeweils $0$ (`supplement/scripts/check_transfer_v2.py`).
- Einordnung: $k/L=k/(k+2)\to1$, also außerhalb der Voraussetzung $k/L\le b<1$ von Theorem 1. Die Familie ist unbeschränkt, nicht alphabetbeschränkt. Das bestätigt den Review.

**Modulo 7.** Theorem 7 behauptet $N_7(0;2m,4m-3)=2\binom m3$ auf $\mathcal A_{\{1,2\}}$.
- Teilbarkeit: $7\mid2^{4m-3}-3^{2m}$, weil $2^3\equiv1$ und $9\equiv2\pmod7$ ergeben $2^{4m-3}\equiv2^m\equiv9^m$.
- Nachrechnung: exakt für $4\le m\le11$, Ergebnis jeweils $2\binom m3$.
- Einordnung: Die Grundgesamtheit hat $\binom{2m}3$ Elemente, der Anteil strebt gegen $1/4$, dabei gilt $k/L\to1/2$, also innen. Die Abweichung von $1/7$ kommt allein von der Alphabetbeschränkung. Das bestätigt den Review.

**Fehler in v1.** Die Formulierung „the examples sit at the boundary of the parameter range or in a different counting set“ ordnete die beiden Familien nicht korrekt zu. Außerdem ließ v1 offen, dass Paper 8 auch unbeschränkte Kompositionen behandelt.

**Vorbehalt.** Geprüft sind nur die beiden Zählbehauptungen für kleine Parameter, nicht die Beweise in Paper 8.

### 2.2 REV-02: Transferidentität — CONFIRMED

**(a) Bijektion und Zähleridentität.** Die Einsen von $\omega(a)=1\,0^{a_0-1}\cdots$ liegen an $\sigma_j=S_j$, also $\beta_{\omega(a)}=C(a)$ termweise. Das stimmt exakt mit der Definition in Paper 8 überein; die Reihenfolge der Faktoren $3^{k-1-j}$ ist identisch. Die Umkehrabbildung schneidet vor jeder $1$. Damit ist $\omega$ eine Bijektion $\mathcal C_{L,k}\to\{\omega\in\Omega_{L,k}:\omega_0=1\}$, und es gilt $|\mathcal C_{L,k}|=\binom{L-1}{k-1}$.

**(b) Doppelzählung.** Für $d\mid\Delta$ ist $R=\{\omega:d\mid\beta_\omega\}$ rotationsinvariant: aus $2\beta_{\rho\omega}=3^{\omega_0}\beta_\omega+\omega_0\Delta$ und $\gcd(d,6)=1$ folgt $d\mid\beta_{\rho\omega}\iff d\mid\beta_\omega$. Rotation um $j$ bildet $\{\omega\in R:\omega_j=1\}$ bijektiv auf $\{\omega\in R:\omega_0=1\}$ ab. Daraus folgt $k|R|=L\cdot\#\{\omega\in R:\omega_0=1\}$. Mit $L\binom{L-1}{k-1}=k\binom Lk$ ergibt sich die Quotientenform.

**(c) Primitive Fassung.** Die Begründung des Reviews ist korrekt: Ein wiederholtes Grundwort beginnt mit $1$ und endet an einer Blockgrenze, weil die nächste Kopie mit $1$ beginnt. Rotation erhält Primitivität, die Doppelzählung überträgt sich also auf $R^{\rm prim}$.

**(d) Nur der Nullrest.** Die Einschränkung des Reviews stimmt. Rotation multipliziert $\beta$ modulo $d$ mit der Einheit $2^{-1}3^{\omega_0}$; sie vertauscht also die Nicht-Null-Klassen.

**Exakte Nachrechnung.** Alle $(L,k,d)$ mit $2\le L\le18$, $1\le k\le L$, $5\le d<200$, $\gcd(d,6)=1$ und $d\mid\Delta$, jeweils für alle und für primitive Wörter: 586 Fälle, alle identisch. Dazu Bijektion, Zähleridentität und Erhalt der Primitivität für jede einzelne Komposition. Skript: `supplement/scripts/check_transfer_v2.py`.

**Lean.** Formalisiert als `Collatz.transfer`, `Collatz.equidistribution_comp` und weitere Deklarationen (§4).

### 2.3 REV-03: Papers 216/218 — PARTIALLY_CONFIRMED

**Bestätigt:** Die v1-Formulierung „This is the conjecture of Section 6 on a thin class of words“ ist zu stark und muss korrigiert werden.

**Abweichung in der Begründung.** Der Review schreibt, 216/218 lieferten eine *lineare* Schranke $q\ge cL$, die kein Spezialfall einer *exponentiellen* Schranke $q\ge e^{\delta L-o(L)}$ sei. Das gibt die Quellen falsch wieder. Paper 218 (v3, Theorem 1 und Korollar 2) beweist
$$\log_2q\ge c_kn-O_k(\log n)$$
für Codierungen durch $k$ Intervalle, mit $1/c_2=1565.06\ldots$. Das ist eine Schranke **vom selben exponentiellen Typ** in $q$ wie in §6. Der richtige Unterschied liegt woanders:
1. Sie gilt nur für die dünne Klasse der Wörter mit wenigen Mismatches zu einer Verschiebung.
2. Ihre Konstante ist um mehr als den Faktor 70 kleiner als die Konstante $\delta/\ln2\approx0.050$ der Vermutung.

216/218 beweisen die Vermutung also auf keiner Klasse in voller Stärke, stützen aber ihre Richtung. So ist es in v2 formuliert.

### 2.4 REV-04: Korollar 3(3) — CONFIRMED (Darstellung)

**v1 war nicht falsch.** Die Argumentation (Fourier-Koeffizienten, Teil 2, Stetigkeit in $z$) war schon vorhanden, aber verdichtet. v2 schreibt die drei Schritte aus und nennt $r>0$ ausdrücklich in der Aussage:
1. $\max_\theta|T_L|\le S_L\le(L+1)\max_\theta|T_L|$;
2. die gleichmäßige obere Schranke $|T_L(\theta)|\le(p-1)B_p(r)^L$;
3. die untere Schranke an einem festen maximierenden Winkel $\theta_*$ über Teil 1.

**Geprüft:** Der Schritt $\limsup|\operatorname{Tr}X^L|^{1/L}=\rho(X)$ ist auch bei Auslöschung zwischen Eigenwerten gleichen Betrags korrekt, weil die erzeugende Funktion an jedem $1/\lambda_j$ einen Pol hat.

### 2.5 REV-05: Absorption im primitiven Beweis — CONFIRMED (Darstellung)

In v1 fehlte die explizite Bedingung, dass die Summe der beiden Fehlerterme für große $L$ unter $(L+1)\kappa_1^L$ fällt. v2 ergänzt sie als Bedingung (ii) mit $\max(\kappa,2^{-h_0/2})<\kappa_1<1$; sie gilt, weil $(\kappa/\kappa_1)^L$ und $L(2^{-h_0/2}/\kappa_1)^L$ gegen $0$ gehen. Die Schranke $P\le L\,2^{h(k/L)L/2}$ ist nachgeprüft: Für $m\ge2$ teilt $m$ sowohl $L$ als auch $k$, das Grundwort hat Länge $e\le L/2$, und $\binom e{\alpha e}\le2^{h(\alpha)e}$. Kein mathematischer Fehler in v1.

### 2.6 REV-06: LEAN_STATEMENTS.md — CONFIRMED

Die Datei bezog sich auf die Nummerierung von v20 und nannte eine Gitterindex-Aussage, die v1 nicht behauptete. Neu gegliedert:
- oben die Zuordnung zu v2 mit Umfang und Abweichungen;
- darunter die alte v20-Zuordnung als historischer Abschnitt.

### 2.7 REV-07: Lean-Formalisierung der Transferidentität — CONFIRMED, umgesetzt (alle Wörter)

Siehe §4. Nicht formalisiert ist die primitive Hälfte: Erhalt der Primitivität unter $\omega$ und unter Rotation. Sie ist im Paper bewiesen und für kleine Parameter nachgerechnet.

### 2.8 REV-08: Restklassen — PARTIALLY_CONFIRMED

**Terminologie: bestätigt.** Theorem 1 behandelt nur die Nullrestklasse. v2 benennt das in Titel, Einleitung und Theorem 1 („zero-residue frequency“) und in §9.

**Bewertung der Erweiterung auf alle Restklassen.**
- *Herleitung:* Für $d\mid\Delta$ gilt $d\cdot\#\{\beta_\omega\equiv t\}=[z^k]\operatorname{Tr}(Q_tM_z^L)$ mit der Translation $Q_t$ um $-t2^{-L}$. Der Review hat recht, dass Eigenwertschranken für $M_z$ allein dafür nicht reichen. Eine Normschranke $\|M_z^2|_V\|\le\theta(1+|z|)^2$, $\theta<1$ gleichmäßig auf dem Kreisring, liefert $|\operatorname{Tr}(Q_tM_z^L|_V)|\le(d-1)\theta^{\lfloor L/2\rfloor}(1+r)^L$. Das gilt, weil $Q_t$ unitär ist und $V$ erhält.
- *Lean:* Genau diese Normschranke existiert schon (`norm_MzMz_lt`, über `exists_theta`).
- *Einschätzung:* Die Erweiterung ist mit vertretbarem Aufwand machbar, auch in Lean (verallgemeinerte Rückkehrformel mit Translation). Der Mehrwert ist mäßig: Sie macht den Begriff „Gleichverteilung“ wörtlich wahr, ändert aber nichts an der Reichweite für Zyklen.
- *Entscheidung:* Gemäß Auftrag (keine unnötige Ausweitung) nicht in v2 aufgenommen. §9 nennt die Lücke ohne Anspruch. Kandidat für v3.

### 2.9 REV-09: Matrixspur und Korollar 3 in Lean — optional, nicht umgesetzt

Nötig wären die Identifikation $\operatorname{Tr}(P_0+zP_1)^L$ mit Fixpunktzahlen über Permutationsmatrizen, die Abspaltung der Konstanten und für Korollar 3(1) die Cauchy–Hadamard-Formel für Spuren von Matrixpotenzen. Der Aufwand ist hoch, der Nutzen gering: Die Zählform, auf der Theorem 1 beruht, ist schon formalisiert. Kein Einreichungshindernis.

### 2.10 REV-10: Präzisierungen — CONFIRMED

**Ganzzahlige und positive Zyklen.** v2 schreibt: „integer cycle … positive iff $k\ge1$ and $\Delta>0$“. Das entspricht `positive_cycle_iff`.

**$r>0$** steht jetzt in Korollar 3(3).

**§6.** Die Abschätzung $\log\Delta-\log\binom Lk=\delta L+O(\log L)$ braucht für die Untergrenze von $\log\Delta$ eine Linearformenschranke $|L\ln2-k\ln3|\ge L^{-C}$. Sie folgt aus der Abrundung allein nicht. v2 zitiert dafür Baker–Wüstholz (wie das Elternmanuskript v20, Proposition „Baker“). Herleitung: $\Delta=2^L(1-e^{-\Lambda})\ge2^L\Lambda/2$ für kleines $\Lambda=L\ln2-k\ln3>0$; dabei gilt $\Lambda>0$, weil $\gamma$ irrational ist.

**Lagarias-Lesart.** Die Äquivalenz mit $3x+q$ ist in v2 mit den Quantoren des Elternmanuskripts formuliert: „für jedes $\varepsilon$ gibt es $L_0$“.

## 3. Eigene Zusatzbefunde (nicht im ChatGPT-Review)

| ID | Befund | Maßnahme |
|---|---|---|
| CLD-01 | Beispiel 4 (v1), jetzt Beispiel 5, war vom Review nicht reproduziert. Die Vollrechnung `certified_lower_bounds.py --L 200` (48 s) erzeugt `certified_lower_bounds.json` **bytegleich**, und `verify_certificates.py` bestätigt alle 7 Tabellenwerte exakt rational. | In v2 als geprüft vermerkt |
| CLD-02 | Lemma 2 in Lean gilt für jede Primzahl $p$ teilerfremd zu 2, also auch $p=3$; das Paper nennt $p\ge5$. Das ist keine Abschwächung. | In der Lean-Tabelle vermerkt |
| CLD-03 | Theorem 1 behauptet $d\ge5$; Lean verlangt nur $\gcd(6,d)=1$ und `NeZero d` (zusätzlich $d=1$, trivial). | In LEAN_STATEMENTS vermerkt |
| CLD-04 | Die Begründung des Reviews zu 216/218 („linear vs. exponentiell“) ist falsch. | Siehe REV-03 |

## 4. Lean (Phase 3)

**Neues Modul `CollatzLean/Transfer.lean`** (Modulsystem, importiert Mathlibs `Composition`). Neue Deklarationen im Axiom-Bericht:

| Deklaration | Inhalt |
|---|---|
| `Csyr`, `Csyr_eq_sum` | $C(a)$ rekursiv und die geschlossene Form aus Paper 8 |
| `compWord`, `beta_compWord` | $\omega(a)$ und $\beta_{\omega(a)}=C(a)$ für positive Kompositionen |
| `compWord_injective`, `exists_compWord` | Bijektion auf die Wörter mit erstem Buchstaben $1$ |
| `dvd_beta_rotate` | $d\mid\beta$ invariant unter jeder Rotation, falls $d\mid\Delta$ |
| `double_count` | $L\cdot\#\{\omega\in R:\omega_0=1\}=k\cdot\#R$ |
| `transfer` | $L\cdot A^{\rm comp}_d(L,k)=k\cdot A_d(L,k)$ für $k\ge1$ |
| `Ncomp_mul` | $L\cdot N_{\rm comp}(L,k)=k\binom Lk$ (Fall $d=1$) |
| `equidistribution_comp` | Theorem 1 für Kompositionen, mit demselben κ |

**Anforderungen und Status.**
- Keine eigenen Axiome, kein `sorry`, kein `native_decide`.
- Kein bestehendes Theorem geändert oder abgeschwächt; neue Datei, bestehende Dateien unverändert.
- CI auf Commit `40bd3b8` grün (Lauf 46192574324 rot bei einem offenen Ziel, korrigiert in Lauf 46192739907): Build vollständig, **34 von 34** Axiom-Einträgen nur `[propext, Classical.choice, Quot.sound]`, keine Warnungen in `CollatzLean/`.
- Zuordnung Paper ↔ Lean aktualisiert in `docs/LEAN_STATEMENTS.md` und Paper §5.

**Nicht formalisiert und gekennzeichnet:**
- die primitive Hälfte von Korollar 4;
- die Spurform von Lemma 2 und Korollar 3;
- Beispiel 5 (rechnergestützt).

## 5. Offene Punkte vor Einreichung

1. **Unabhängiges Gegenlesen von v2**, insbesondere des neuen Korollars 4 und der Formulierungen in §7. Dieser Bericht und der ChatGPT-Review sind KI-Prüfungen; ein menschliches Fachgutachten liegt nicht vor.
2. ~~rStation-Papers ab Nr. 239 sind nicht durchgesehen.~~ **Erledigt 28.11.2026:** Papers 239, 240, 241, 242 v2 und 243 vollständig gelesen. Keines enthält Theorem 1, Lemma 2 oder Korollar 4. 239/240/243 behandeln rationale Trajektorien, Rauzy-Kerne und den Teilraumsatz, 241 gekappte Senkenbäume; 242 v2 ist das eigene ZR-Paper und grenzt sich bereits gegen Armstrong und 218 ab. Für 8, 216 und 218 gibt es keine neueren Versionen. §7 von v2 ist entsprechend aktualisiert.
3. **Lokaler Build** auf dem Rechner des Autors für den v2-Stand (optional; die CI ist maßgeblich).
4. Den **Commit im Manuskript** (`<COMMIT>`, §10) nach dem Merge eintragen.
