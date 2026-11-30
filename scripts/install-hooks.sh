#!/bin/sh
# Install the versioned pre-push hook into this clone's .git/hooks.
set -e
ROOT=$(git rev-parse --show-toplevel)
HOOK=$(git rev-parse --git-path hooks/pre-push)
SRC="$ROOT/scripts/pre-push"
if [ ! -f "$SRC" ]; then
  # When run from a worktree that does not have scripts/ (e.g. main before
  # the merge), fall back to a sibling gate-lock worktree or refuse.
  echo "scripts/pre-push introuvable dans $ROOT" >&2
  exit 1
fi
mkdir -p "$(dirname "$HOOK")"
if [ -e "$HOOK" ] && [ ! -L "$HOOK" ]; then
  if ! grep -q "quality_gate" "$HOOK" 2>/dev/null; then
    mv "$HOOK" "$HOOK.bak-before-quality-gate"
    echo "hook existant sauvegardé : $HOOK.bak-before-quality-gate"
  fi
fi
# Absolute symlink so it works from every worktree of this repo.
ln -sfn "$(cd "$(dirname "$SRC")" && pwd)/$(basename "$SRC")" "$HOOK"
chmod +x "$SRC"
echo "pre-push installé -> $HOOK"
echo "Le hook ne bloque que les push vers main / master."
