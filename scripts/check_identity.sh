#!/usr/bin/env bash
# CI check over the complete history: every author and committer is konan108 with a GitHub noreply
# address, and no file or commit message contains a private mail address or a session link.
# Legacy: if scripts/identity_base.txt exists, only commits after that base commit are checked
# (older commits predate the rules and are documented in docs/IDENTITY-LEGACY.md).
set -u
base=$(cat "$(dirname "$0")/identity_base.txt" 2>/dev/null || true)
if [ -n "$base" ]; then range=("$base..HEAD"); else range=(--all); fi
mail_re='^([0-9]+\+)?konan108@users\.noreply\.github\.com$'
bad=0
while IFS='|' read -r sha an ae cn ce; do
  for pair in "author:$an:$ae" "committer:$cn:$ce"; do
    role=${pair%%:*}; rest=${pair#*:}; n=${rest%%:*}; e=${rest#*:}
    if [ "$n" != "konan108" ] || ! [[ "$e" =~ $mail_re ]]; then
      echo "FAIL: ${sha:0:7} $role '$n <$e>'"; bad=1
    fi
  done
done < <(git log "${range[@]}" --format='%H|%an|%ae|%cn|%ce')
if git log "${range[@]}" --format='%B' | grep -qiE 'claude\.ai/code/session|@gmail\.com|@googlemail\.com'; then
  echo "FAIL: commit message with session link or private mail address"; bad=1
fi
if git grep -nIiE '@gmail\.com|@googlemail\.com|claude\.ai/code/session' -- . ':!scripts/check_identity.sh' ':!.githooks/pre-push'; then
  echo "FAIL: file content with private mail address or session link"; bad=1
fi
if [ -n "$(git for-each-ref --format='%(objecttype) %(refname)' refs/tags | grep '^tag ')" ]; then
  echo "FAIL: annotated tag present"; bad=1
fi
[ "$bad" -eq 0 ] && echo "identity check OK"
exit "$bad"
