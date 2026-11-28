# Paper sources

This folder is the canonical source for the manuscript. Edit it here, not in copies elsewhere.

| File | Content |
|---|---|
| `rstation-equidist-v1.md` | Manuscript, version 1 (LaTeX math, no front matter) |
| `rstation-equidist-v1-abstract.md` | Abstract for the metadata field |

After acceptance the rStation number replaces the slug: `rstation-<number>-v<k>.md`.

## Conventions

- One file per submitted version: `rstation-<paper>-v<k>.md` and `rstation-<paper>-v<k>-abstract.md`.
- No YAML front matter. The manuscript starts with `# <title>`; title and tags go into the rStation metadata fields.
- Mathematics in LaTeX delimiters (`$…$`, `$$…$$`). The abstract goes only into the metadata field.
- The manuscript cites the commit it describes (placeholder `<COMMIT>` until the first push with a green CI run).

## Submitting via an agent

Point the agent to the raw files at a fixed commit, so that it submits exactly the reviewed text:

```
https://raw.githubusercontent.com/konan108/collatz-numerator-equidistribution/<commit>/paper/<file>
```
