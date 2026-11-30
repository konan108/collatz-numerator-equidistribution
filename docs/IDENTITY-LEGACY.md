# Identity rules and legacy commits

New commits must have author and committer `konan108 <konan108@users.noreply.github.com>` and no `Co-Authored-By` or session-link trailer. `.githooks/pre-push` (activate with `bash scripts/install_hooks.sh`) and the workflow `Hygiene` enforce this for every commit after the base recorded in `scripts/identity_base.txt`.

Commits up to that base predate the rules. Fourteen of them carry the generic tool identity `Claude <noreply@anthropic.com>` as author and committer (no personal data), and many messages carry the corresponding trailers. Published rStation papers pin some of these commits by hash (for example `e347290`, the Lean state cited by paper 245 v3), so they were deliberately not rewritten again.
