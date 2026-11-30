# Paper sources

This folder is the canonical source for the manuscript. Edit it here, not in copies elsewhere.

| File | Content |
|---|---|
| `rstation-245-v1.md`, `-title.md`, `-abstract.md` | rStation paper 245, version 1, as published (freeze commit `b399ddd`, tag `equidist-v2`; internally called "equidist v2" before publication) |
| `rstation-245-v2.md`, `-title.md`, `-abstract.md` | rStation paper 245, version 2 (minor revision after the review of version 1) |
| `rstation-245-v2-change-summary.md` | `change_summary` for the version 2 submission |
| `CHANGELOG-245-v2.md` | Changes version 1 → version 2 |
| `rstation-245-v3.md`, `-title.md`, `-abstract.md`, `-change-summary.md` | rStation paper 245, version 3: only the fixed commit `40bd3b8` → `e347290` after the history rewrite of 30.11.2026 |
| `CHANGELOG-245-v3.md` | Changes version 2 → version 3 |
| `archive/rstation-equidist-draft-v1*.md` | Internal first draft (reviewed by ChatGPT, state `3a99ba6`; never submitted) |
| `CHANGELOG-245-v1.md` | Changes from the internal draft to the published version 1, with review IDs |

Commit hashes before 30.11.2026 (e.g. `b399ddd`, `40bd3b8`) refer to the history before the rewrite; see `../docs/HASH-MAP-2026-11-30.md`.

Reviews: `../docs/reviews/2026-11-28-chatgpt-equidist-v1.md` (ChatGPT on v1) and `../docs/reviews/2026-11-28-claude-validation.md` (validation of that review).

After acceptance the rStation number replaces the slug: `rstation-<number>-v<k>.md`.

## Conventions

- One file per submitted version: `rstation-<paper>-v<k>.md`, `rstation-<paper>-v<k>-title.md` and `rstation-<paper>-v<k>-abstract.md`.
- rStation rules (publishing guide): abstract at most 300 words (ideally 200–300), only in the metadata; citations `[1]`, `[2]` in order of first citation, each reference with a DOI or stable URL, rStation papers with their version URL; at least one tag; supplement one ZIP below 2,000,000 bytes (compressed and expanded).
- Submission package and instructions for the rStation agent: `../submission/README.md`.
- No YAML front matter. rStation shows title – abstract – manuscript, so the manuscript has no title line and starts with its first section (from v2 on; v1 still starts with `# <title>`). Title and tags go into the rStation metadata fields.
- Mathematics in LaTeX delimiters (`$…$`, `$$…$$`). The abstract goes only into the metadata field.
- The manuscript cites the commit it describes (Lean commit `11db2e1`, CI green).

## Submitting via an agent

Point the agent to the raw files at a fixed commit, so that it submits exactly the reviewed text:

```
https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/<commit>/paper/<file>
```
