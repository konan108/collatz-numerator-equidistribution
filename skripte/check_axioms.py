#!/usr/bin/env python3
"""Prueft Ausgaben von `lake env lean CollatzLean/AxiomReport.lean`.

Aufruf: check_axioms.py BERICHT.txt QUELLE.lean [BERICHT2.txt QUELLE2.lean ...]

Fehler (Exit 1), wenn
- ein Satz von einem Axiom ausserhalb {propext, Classical.choice, Quot.sound} abhaengt
  (insbesondere sorryAx, Lean.ofReduceBool, Lean.trustCompiler),
- die Zahl der Eintraege nicht der Zahl der `#print axioms`-Zeilen der Quelle entspricht.
"""
import os
import re
import sys

ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
DEP = re.compile(r"^'(.+?)' depends on axioms: \[([^\]]*)\]", re.M | re.S)
NODEP = re.compile(r"^'(.+?)' does not depend on any axioms", re.M)


def check(report, source):
    text = open(report, encoding="utf-8").read()
    src = open(source, encoding="utf-8").read()
    expected = len(re.findall(r"^#print axioms ", src, re.M))
    entries, bad = 0, []
    for m in DEP.finditer(text):
        entries += 1
        axioms = {a.strip() for a in m.group(2).replace("\n", " ").split(",") if a.strip()}
        extra = axioms - ALLOWED
        if extra:
            bad.append(f"{m.group(1)}: {sorted(extra)}")
    entries += len(NODEP.findall(text))
    if "sorryAx" in text and not any("sorryAx" in b for b in bad):
        bad.append("sorryAx kommt in der Ausgabe vor")
    ok = not bad and entries == expected
    lines = [f"### {os.path.basename(report)}",
             f"- Eintraege: {entries} (erwartet {expected} laut {source})",
             f"- Zulaessige Axiome: {', '.join(sorted(ALLOWED))}"]
    lines += [f"- VERSTOSS: {b}" for b in bad]
    if entries != expected:
        lines.append("- FEHLER: Eintragszahl weicht ab")
    lines.append(f"- Ergebnis: {'OK' if ok else 'FEHLER'}")
    return ok, "\n".join(lines)


def main(argv):
    if len(argv) < 3 or len(argv) % 2 == 0:
        print(__doc__)
        return 2
    all_ok, out = True, []
    for i in range(1, len(argv), 2):
        ok, msg = check(argv[i], argv[i + 1])
        all_ok &= ok
        out.append(msg)
    report = "\n\n".join(out)
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("## Axiom-Bericht\n\n" + report + "\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
