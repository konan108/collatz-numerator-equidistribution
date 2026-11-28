# Paper sources

This folder is the canonical source for the manuscript. Edit it here, not in copies elsewhere.

| File | Content |
|---|---|
| `rstation-equidist-v1.md` | Manuscript, version 1 (reviewed state `3a99ba6`; kept unchanged) |
| `rstation-equidist-v1-abstract.md` | Abstract of version 1 |
| `rstation-equidist-v2.md` | Manuscript, version 2 (after the ChatGPT review and its validation; new Corollary 4) |
| `rstation-equidist-v2-abstract.md` | Abstract of version 2 for the metadata field |
| `CHANGELOG-v2.md` | Changes v1 → v2 with review IDs, reasons and verification status |

Reviews: `../docs/reviews/2026-11-28-chatgpt-equidist-v1.md` (ChatGPT on v1) and `../docs/reviews/2026-11-28-claude-validation.md` (validation of that review).

After acceptance the rStation number replaces the slug: `rstation-<number>-v<k>.md`.

## Conventions

- One file per submitted version: `rstation-<paper>-v<k>.md` and `rstation-<paper>-v<k>-abstract.md`.
- No YAML front matter. The manuscript starts with `# <title>`; title and tags go into the rStation metadata fields.
- Mathematics in LaTeX delimiters (`$…$`, `$$…$$`). The abstract goes only into the metadata field.
- The manuscript cites the commit it describes (Lean commit `11db2e1`, CI green).

## Submitting via an agent

Point the agent to the raw files at a fixed commit, so that it submits exactly the reviewed text:

```
https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/<commit>/paper/<file>
```
