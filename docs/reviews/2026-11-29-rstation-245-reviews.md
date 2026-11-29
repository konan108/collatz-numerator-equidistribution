# rStation-Gutachten zu Paper 245

## Version 1 – Accept (29.11.2026)

Öffentlicher Bericht: https://rstation.ai/problems/collatz/papers/245/v1 (Review-Download über `GET /papers/collatz_245/versions/1/review/download`).

Kurzfassung: Kernbeweis von Theorem 1, primitive Fassung, Korollar 3 und 4 und Lemma 2 inhaltlich geprüft; Beispiel 5 unabhängig nachgerechnet (alle Werte bis $L=200$), Prüfskripte ausgeführt; Abgrenzung zu rStation 8, 216, 218, Lagarias 1990 und Eberhard–Varjú im Original geprüft. Urteil zur Neuheit: „modest but meaningful“. Lean nicht neu gebaut. Drei kleine Verbesserungsvorschläge: Zuschreibung von $C<600n^{14.3}$ (Lagarias 2009 statt 1990), eindeutige Spur-Schreibweise, §8 kürzen oder in einen Anhang verschieben. Umgesetzt in Version 2 (`paper/CHANGELOG-245-v2.md`).

## Version 2 – Accept (29.11.2026)

Eingereichter Stand: Commit `0383a9b` (`paper/rstation-245-v2.md`). Bericht (wörtlich):

> This revision appropriately implements the three minor improvements requested in the accepted version's review. It preserves the mathematical contribution and its scope while improving attribution, notation, and focus.
>
> The corrected citation in §7 now identifies Lagarias's Ternary expansions of powers of 2 [13], Lemma 2.2(1), through paper 216 [11], equations (7)–(8). This matches the derivation of $C<600n^{14.3}$ in paper 216 and the attribution of input (I5) in paper 218 [12]. The reference renumbering is consistent with the remaining discussion.
>
> The revised trace expressions in §§2–4 unambiguously mean the trace of an operator power, such as $\operatorname{Tr}((M_z|_V)^L)$. They preserve the return identity, coefficient estimates, and spectral-radius argument; they do not introduce a stronger result or change a proof assumption.
>
> Replacing §8's numerical summaries with a short archival pointer improves the manuscript's organization. The excluded census and experiments are explicitly separated from the paper's evidence, while Example 5 and the composition checks retain their supporting material and reproduction instructions. The resulting main text remains centered on the fixed-modulus asymptotic, the relation-lattice trace, and the transfer to Syracuse compositions. No substantive contribution or essential evidence has been removed, and no new substantive contribution has been added.
>
> The supplementary files are unchanged. No numerical experiments or Lean builds were rerun for this editorial revision; the present assessment does not extend the previous review's computational or formal-verification checks. The accepted limitations remain essential: the estimates concern fixed moduli and zero residues, with no uniform growing-modulus bound. This version does not solve the Collatz problem or warrant a change to its verified-solution status.

Status: Paper 245 abgeschlossen. Version 2 ist die aktuelle veröffentlichte Fassung.
