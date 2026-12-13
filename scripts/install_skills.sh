#!/usr/bin/env bash
# Install RAZ Vector agent skills into a skills directory.
#
# Usage:
#   bash scripts/install_skills.sh                 # -> ~/.agents/skills
#   bash scripts/install_skills.sh /path/to/skills # -> custom target
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/skills"
DEST="${1:-$HOME/.agents/skills}"

if [ ! -d "$SRC" ]; then
  echo "error: skills source not found at $SRC" >&2
  exit 1
fi

mkdir -p "$DEST"

for skill in "$SRC"/*/; do
  name="$(basename "$skill")"
  if [ -e "$DEST/$name" ]; then
    backup="$DEST/$name.bak.$(date +%Y%m%d%H%M%S)"
    echo "• existing '$name' moved to $backup"
    mv "$DEST/$name" "$backup"
  fi
  cp -R "$skill" "$DEST/$name"
  echo "✓ installed $name -> $DEST/$name"
done

echo
echo "Done. Reload your agent harness so it picks up the new skills."
echo "Installed: $(find "$DEST" -maxdepth 1 -mindepth 1 -type d -name 'raz-*' | wc -l) RAZ skill(s) in $DEST"
