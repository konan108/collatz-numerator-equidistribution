"""Build the rStation supplement ZIP for paper v2 (submission/supplement.zip).

Contents: README (manifest), scripts and data for Example 5 and Corollary 4,
and the Lean sources. Limit: compressed and expanded size strictly below
2,000,000 bytes, at most 200 entries, relative paths only.
Run from the repository root: python3 skripte/build_rstation_supplement.py
"""
import os, zipfile, glob

FILES = {
    "scripts/certified_lower_bounds.py": "supplement/scripts/certified_lower_bounds.py",
    "scripts/verify_certificates.py": "supplement/scripts/verify_certificates.py",
    "scripts/check_transfer_v2.py": "supplement/scripts/check_transfer_v2.py",
    "data/certified_lower_bounds.json": "supplement/data/certified_lower_bounds.json",
    "lean/lakefile.toml": "lakefile.toml",
    "lean/lean-toolchain": "lean-toolchain",
    "lean/lake-manifest.json": "lake-manifest.json",
    "lean/CollatzLean.lean": "CollatzLean.lean",
    "lean/skripte/check_axioms.py": "skripte/check_axioms.py",
    "LICENSE-MIT.txt": "LICENSE-MIT.txt",
    "LICENSE-CC-BY-4.0.txt": "LICENSE-CC-BY-4.0.txt",
}
for f in sorted(glob.glob("CollatzLean/*.lean")):
    FILES["lean/" + f] = f

README = """# Supplement: Collatz cycle numerators modulo a fixed divisor

Repository (complete development, fixed commit):
https://github.com/konan108/collatz-numerator-equidistribution/tree/40bd3b8

## Contents

| Path | Purpose |
|---|---|
| `scripts/certified_lower_bounds.py` | Example 5: exact counts $A_p(L,k)$ on $\\Lambda_p$ for $L\\le200$ and interval evaluation of Corollary 3(2); writes `data/certified_lower_bounds.json` |
| `scripts/verify_certificates.py` | Example 5: independent re-check of every certificate in exact rational arithmetic from the stored integers |
| `data/certified_lower_bounds.json` | Stored output of the run above (reproduced byte for byte on 28 Nov 2026) |
| `scripts/check_transfer_v2.py` | Corollary 4 (all and primitive words, $L\\le18$, $d<200$) and the paper-8 counts modulo 5 and 7, by exact enumeration |
| `lean/` | Lean 4 / Mathlib sources as at commit `40bd3b8` (unchanged since), with toolchain, manifest and the axiom check |

## Reproduction

```
python3 scripts/check_transfer_v2.py          # standard library only, a few seconds
python3 scripts/verify_certificates.py        # standard library only
python3 scripts/certified_lower_bounds.py --L 200   # needs numpy, mpmath; about a minute
```

Lean (Lean v4.37.0-rc1, Mathlib v4.37.0-rc1 commit 31ce06ea):

```
cd lean
lake exe cache get
lake build
lake env lean CollatzLean/AxiomReport.lean > axioms.txt
python3 skripte/check_axioms.py axioms.txt CollatzLean/AxiomReport.lean
```

Expected: build without errors; 34 entries in `AxiomReport.lean`, each depending only on `propext`, `Classical.choice`, `Quot.sound`; no `sorry`, no `native_decide`, no own axiom.

## Not included

The computations of Section 8 of the paper (census of $3x+q$ cycles, divisor counts, randomised maps, spectral estimates; about 50 MB) are in the folder `supplement/` of the repository at the commit above.

## Licenses

Code: MIT (`LICENSE-MIT.txt`). Text and data: CC BY 4.0 (`LICENSE-CC-BY-4.0.txt`).
"""

out = "submission/supplement.zip"
os.makedirs("submission", exist_ok=True)
if os.path.exists(out):
    os.remove(out)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(zipfile.ZipInfo("README.md", date_time=(2026, 11, 29, 0, 0, 0)), README)
    for arc, src in sorted(FILES.items()):
        info = zipfile.ZipInfo(arc, date_time=(2026, 11, 29, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, open(src, "rb").read())
with zipfile.ZipFile(out) as z:
    n = len(z.infolist()); expanded = sum(i.file_size for i in z.infolist())
comp = os.path.getsize(out)
print(f"{out}: {n} entries, compressed {comp} bytes, expanded {expanded} bytes")
assert n <= 200 and comp < 2_000_000 and expanded < 2_000_000
