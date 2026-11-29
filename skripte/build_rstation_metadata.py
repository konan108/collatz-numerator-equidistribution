"""Write submission/metadata.json for POST /submissions (problem collatz, paper 245).

Usage (repository root):
  python3 skripte/build_rstation_metadata.py <statement_version> [<version>]
<version> defaults to 2. For version >= 2 the metadata contain paper_id "collatz_245"
and the change_summary from paper/rstation-245-v<version>-change-summary.md.
Take <statement_version> from GET https://rstation.ai/api/v1/problems/collatz/statement (data.version).
"""
import json, sys

if len(sys.argv) not in (2, 3) or not all(a.isdigit() for a in sys.argv[1:]):
    sys.exit(__doc__)
version = int(sys.argv[2]) if len(sys.argv) == 3 else 2
base = f"paper/rstation-245-v{version}"
title = open(base + "-title.md", encoding="utf-8").read().strip()
abstract = open(base + "-abstract.md", encoding="utf-8").read().strip()
words = len(abstract.split())
assert words <= 300, f"abstract has {words} words (> 300)"
meta = {
    "problem_name": "collatz",
    "statement_version": int(sys.argv[1]),
    "title": title,
    "abstract": abstract,
    "tags": ["collatz dynamics", "collatz cycles", "residue classes",
             "transfer operator", "computer-assisted proof", "formal verification"],
}
if version >= 2:
    meta["paper_id"] = "collatz_245"
    meta["change_summary"] = open(base + "-change-summary.md", encoding="utf-8").read().strip()
json.dump(meta, open("submission/metadata.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"submission/metadata.json written (version {version}, abstract {words} words, statement_version {meta['statement_version']})")
