#!/usr/bin/env bash
# Obsidian CLI (enable it in Obsidian: Settings > General > Advanced) and gitlab-to-github on PATH.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
OBSIDIAN=/Applications/Obsidian.app/Contents/MacOS/obsidian-cli
mkdir -p "$HOME/.local/bin"
if [ -x "$OBSIDIAN" ]; then ln -sf "$OBSIDIAN" "$HOME/.local/bin/obsidian"; fi
ln -sf "$REPO/tools/gitlab-to-github/gitlab-to-github-keychain.sh" "$HOME/.local/bin/gitlab-to-github"
