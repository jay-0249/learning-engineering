#!/usr/bin/env bash
# Install the design/testing skills used to review this site into .claude/skills/,
# pinned to the exact commits that were reviewed (29 Nov 2026). Safe to re-run.
#   webapp-testing  - Anthropic, Apache-2.0  (browser testing with Playwright)
#   impeccable      - pbakaus/impeccable, Apache-2.0 (design audit/critique/polish).
#                     Skill only; its auto "design hook" is NOT installed. Its launcher
#                     downloads a checksum-verified engine from GitHub releases on first use.
#   taste-skill     - Leonxlnx/taste-skill, MIT (design-taste-frontend). ~40 MB, so it is
#                     git-ignored and installed by this script instead of committed.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/.claude/skills"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
fetch() { # repo commit dir
  git -C "$TMP" init -q "$3"
  git -C "$TMP/$3" remote add origin "https://github.com/$1"
  git -C "$TMP/$3" fetch -q --depth 1 origin "$2"
  git -C "$TMP/$3" checkout -q FETCH_HEAD
}
mkdir -p "$DEST"
fetch anthropics/skills e4bb5d960d87126ff3b3a8af1a104b7db67560ba a
fetch pbakaus/impeccable 89dd7ea1627fa5a68fc528212293fa9e46ee8972 b
fetch Leonxlnx/taste-skill 952435f63acece7d2fcb4b4d3c1786c1c43603e0 c
for name in webapp-testing impeccable taste-skill; do
  case "$name" in
    webapp-testing) src="$TMP/a/skills/webapp-testing" ;;
    impeccable)     src="$TMP/b/.claude/skills/impeccable" ;;
    taste-skill)    src="$TMP/c/skills/taste-skill" ;;
  esac
  target="$DEST/$name"
  if [ -e "$target" ]; then mv "$target" "$target.old.$$"; fi
  cp -R "$src" "$target"
  rm -rf "$target.old.$$"
  echo "installed $name"
done
