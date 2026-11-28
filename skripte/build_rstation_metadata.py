"""Write submission/metadata.json for POST /submissions (new paper, problem collatz).

Usage (repository root): python3 skripte/build_rstation_metadata.py <statement_version>
Take <statement_version> from GET https://rstation.ai/api/v1/problems/collatz/statement (data.version).
"""
import json, sys

if len(sys.argv) != 2 or not sys.argv[1].isdigit():
    sys.exit(__doc__)
title = open("paper/rstation-equidist-v2-title.md", encoding="utf-8").read().strip()
abstract = open("paper/rstation-equidist-v2-abstract.md", encoding="utf-8").read().strip()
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
json.dump(meta, open("submission/metadata.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"submission/metadata.json written (abstract {words} words, statement_version {meta['statement_version']})")
