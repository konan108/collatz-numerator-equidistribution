#!/usr/bin/env bash
# Run once after cloning: activates the repository hooks and sets the pseudonymous identity.
set -eu
cd "$(git rev-parse --show-toplevel)"
git config core.hooksPath .githooks
chmod +x .githooks/pre-push
git config user.name "konan108"
if ! git config user.email | grep -qE '^([0-9]+\+)?konan108@users\.noreply\.github\.com$'; then
  echo "user.email is not a GitHub noreply address."
  echo "Set it (see GitHub > Settings > Emails):  git config user.email '<id>+konan108@users.noreply.github.com'"
  exit 1
fi
echo "Hooks active. Identity: $(git config user.name) <$(git config user.email)>"
