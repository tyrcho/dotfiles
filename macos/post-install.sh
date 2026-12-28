#!/usr/bin/env bash
# Zed CLI on PATH, and Zed as the default app for text and code files.
set -euo pipefail
ZED=/Applications/Zed.app/Contents/MacOS/cli
if [ -x "$ZED" ]; then
  mkdir -p "$HOME/.local/bin"
  ln -sf "$ZED" "$HOME/.local/bin/zed"
  if command -v duti >/dev/null; then duti "$HOME/.config/duti/zed.duti" || true; fi
fi
