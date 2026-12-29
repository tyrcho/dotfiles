#!/usr/bin/env bash
# Link the config layers of this repo, and of an optional second repo, into $HOME.
#
# Usage: install.sh [--dry-run] [--overlay DIR] [PROFILE...]
#
#   install.sh perso                       common + macos (or linux) + perso
#   install.sh --overlay ~/dotfiles-work   common + macos (or linux), then the same layers of DIR
#
# A layer is a folder that mirrors $HOME: common/.vimrc becomes ~/.vimrc. Only
# its dotfiles and its Library folder are installed. Safe to run again: links in
# place are left alone, anything else found at a target moves to
# ~/.dotfiles-backup/<timestamp>/. Two layers giving the same file is an error.
#
# Special cases:
#   ~/.zshrc, ~/.gitconfig, ~/.ssh/config stay local files, since other tools
#     write into them. They load ~/.config/zsh/*.zsh, ~/.config/git/config (git
#     reads it by itself) and ~/.ssh/config.d/*.conf.
#   ~/.claude/settings.json is merged from the .claude/settings.json of every layer.
#   A layer's local-files lists paths that this machine keeps as local files, one
#     per line: no layer links them. Its post-install.sh can make them load the shared ones.
#   A layer's post-install.sh runs at the end.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
BACKUP="$HOME/.dotfiles-backup/$(date +%Y%m%d-%H%M%S)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
DRY_RUN=0
OVERLAY=""
PROFILES=()
LAYERS=()

main() {
  parse_args "$@"
  [ "$REPO" != "$(cd "$HOME" && pwd -P)" ] || die "clone the repo outside \$HOME itself, for example in ~/dotfiles"
  command -v jq >/dev/null || die "jq is needed to build ~/.claude/settings.json"
  select_layers
  echo "Layers: ${LAYERS[*]}"
  list_links >"$WORK/links"
  skip_local_files
  check_conflicts
  remove_dead_links
  while IFS=$'\t' read -r rel src; do link "$src" "$rel"; done <"$WORK/links"
  local_zshrc
  local_gitconfig
  local_ssh_config
  claude_settings
  post_install
  [ ! -d "$BACKUP" ] || echo "Replaced files are in $BACKUP"
}

usage() { sed -n '2,/^set -/{/^set -/d;s/^# \{0,1\}//p;}' "${BASH_SOURCE[0]}"; }
die() { echo "error: $*" >&2; exit 1; }
run() { if [ "$DRY_RUN" = 1 ]; then echo "  (dry run) $*"; else "$@"; fi; }

parse_args() {
  while [ $# -gt 0 ]; do
    case "$1" in
      -n | --dry-run) DRY_RUN=1 ;;
      --overlay)
        [ -d "${2:-}" ] || die "--overlay needs an existing folder"
        OVERLAY="$(cd "$2" && pwd -P)"
        shift
        ;;
      -h | --help) usage; exit 0 ;;
      -*) usage >&2; exit 2 ;;
      *) PROFILES+=("$1") ;;
    esac
    shift
  done
}

select_layers() {
  local os=linux root name
  [ "$(uname -s)" != Darwin ] || os=macos
  for name in ${PROFILES[@]+"${PROFILES[@]}"}; do
    [ -d "$REPO/$name" ] || [ -d "${OVERLAY:-/nonexistent}/$name" ] || die "no layer named $name"
  done
  for root in "$REPO" ${OVERLAY:+"$OVERLAY"}; do
    for name in common "$os" ${PROFILES[@]+"${PROFILES[@]}"}; do
      [ ! -d "$root/$name" ] || LAYERS+=("$root/$name")
    done
  done
}

# Print "<path in $HOME><tab><source>" for each link. Neovim config and skills are
# linked as whole folders, everything else file by file.
list_links() {
  local layer rel
  for layer in "${LAYERS[@]}"; do
    (
      cd "$layer"
      find . \( -path './.config/nvim' -o -path './.claude/skills/*' -o -path './.agents/skills/*' \) -prune -print \
        -o \( -type f -o -type l \) -print
    ) | sed 's|^\./||' | sort | while IFS= read -r rel; do
      case "$rel" in
        .claude/settings.json | *.DS_Store) ;;
        .* | Library/*) printf '%s\t%s\n' "$rel" "$layer/$rel" ;;
      esac
    done
  done
}

skip_local_files() {
  local layer
  for layer in "${LAYERS[@]}"; do
    [ ! -f "$layer/local-files" ] || cat "$layer/local-files"
  done >"$WORK/local"
  awk -F'\t' -v list="$WORK/local" '
    BEGIN { while ((getline path < list) > 0) skip[path] = 1 }
    !($1 in skip)' "$WORK/links" >"$WORK/kept"
  mv "$WORK/kept" "$WORK/links"
}

check_conflicts() {
  local dup
  dup="$(cut -f1 "$WORK/links" | sort | uniq -d)"
  [ -z "$dup" ] || die "several layers provide:
$dup"
}

is_ours() {
  case "$1" in "$REPO"/*) return 0 ;; esac
  [ -n "$OVERLAY" ] && case "$1" in "$OVERLAY"/*) return 0 ;; esac
  return 1
}

# Remove links into the repos whose source is gone (file moved or deleted, or old layout).
remove_dead_links() {
  local link
  {
    find "$HOME" -maxdepth 1 -type l
    for dir in .agents .claude .codex .config .local/bin .pi .ssh Library/LaunchAgents; do
      [ ! -d "$HOME/$dir" ] || find "$HOME/$dir" -maxdepth 5 -type l
    done
  } >"$WORK/found" 2>/dev/null || true
  while IFS= read -r link; do
    if [ ! -e "$link" ] && is_ours "$(readlink "$link")"; then
      echo "remove  $link (source is gone)"
      run rm "$link"
    fi
  done <"$WORK/found"
}

# A parent folder that is itself a link into a repo (old layout) would make us write into the repo.
unlink_parents() {
  local path="$HOME" part rest="$1"
  while [ "$rest" != "${rest#*/}" ]; do
    part="${rest%%/*}"
    rest="${rest#*/}"
    path="$path/$part"
    if [ -L "$path" ] && is_ours "$(readlink "$path")"; then
      echo "remove  $path (folder link from the old layout)"
      run rm "$path"
    fi
  done
}

backup() {
  echo "backup  ~/$1"
  run mkdir -p "$BACKUP/$(dirname "$1")"
  run mv "$HOME/$1" "$BACKUP/$1"
}

link() {
  local src="$1" rel="$2" dst="$HOME/$2"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return; fi
  unlink_parents "$rel"
  if [ -e "$dst" ] || [ -L "$dst" ]; then backup "$rel"; fi
  echo "link    ~/$rel"
  run mkdir -p "$(dirname "$dst")"
  run ln -s "$src" "$dst"
}

# Turn a link left by the old layout into a missing file, so that a local one can be created.
drop_old_link() {
  if [ -L "$HOME/$1" ] && is_ours "$(readlink "$HOME/$1")"; then
    echo "remove  ~/$1 (becomes a local file)"
    run rm "$HOME/$1"
  fi
}

write_file() {
  if [ "$DRY_RUN" = 1 ]; then echo "  (dry run) write $1"; cat >/dev/null; else cat >"$1"; fi
}

local_zshrc() {
  # shellcheck disable=SC2016 # expanded by zsh, not here
  local loader='for f in ~/.config/zsh/*.zsh(N); do source "$f"; done; unset f'
  drop_old_link .zshrc
  if [ -f "$HOME/.zshrc" ] && grep -qF '.config/zsh/*.zsh' "$HOME/.zshrc"; then return; fi
  if [ -s "$HOME/.zshrc" ]; then
    echo "WARNING ~/.zshrc has its own content: remove what the layers now provide"
    [ "$DRY_RUN" = 1 ] || { mkdir -p "$BACKUP"; cp "$HOME/.zshrc" "$BACKUP/.zshrc"; }
  fi
  echo "write   ~/.zshrc (load ~/.config/zsh)"
  { [ ! -f "$HOME/.zshrc" ] || cat "$HOME/.zshrc"; printf '\n# dotfiles layers\n%s\n' "$loader"; } >"$WORK/zshrc"
  write_file "$HOME/.zshrc" <"$WORK/zshrc"
}

# Without ~/.gitconfig, `git config --global` would write into the linked ~/.config/git/config.
local_gitconfig() {
  drop_old_link .gitconfig
  if [ ! -e "$HOME/.gitconfig" ]; then
    echo "write   ~/.gitconfig (empty, local)"
    printf '# Local to this machine. Shared settings are in ~/.config/git/config.\n' | write_file "$HOME/.gitconfig"
  fi
  if [ "$DRY_RUN" = 0 ] && [ -z "$(cd / && git config --global --includes user.email || git config --file "$HOME/.config/git/config" --includes user.email || true)" ]; then
    echo "TODO    git config --global user.email you@example.com"
  fi
}

local_ssh_config() {
  grep -q '^\.ssh/config\.d/' "$WORK/links" || return 0
  drop_old_link .ssh/config
  [ "$DRY_RUN" = 1 ] || { mkdir -p "$HOME/.ssh"; chmod 700 "$HOME/.ssh"; }
  if [ -f "$HOME/.ssh/config" ] && grep -q '^Include .*config\.d/\*' "$HOME/.ssh/config"; then return; fi
  echo "write   ~/.ssh/config (include config.d)"
  { printf 'Include ~/.ssh/config.d/*.conf\n'; [ ! -f "$HOME/.ssh/config" ] || { echo; cat "$HOME/.ssh/config"; }; } >"$WORK/ssh"
  write_file "$HOME/.ssh/config" <"$WORK/ssh"
  [ "$DRY_RUN" = 1 ] || chmod 600 "$HOME/.ssh/config"
}

claude_settings() {
  local dst="$HOME/.claude/settings.json" parts=() layer
  drop_old_link .claude/settings.json
  # On Linux the existing file may be managed by the machine: keep its keys.
  if [ "$(uname -s)" = Linux ] && [ -f "$dst" ]; then parts+=("$dst"); fi
  for layer in "${LAYERS[@]}"; do
    [ ! -f "$layer/.claude/settings.json" ] || parts+=("$layer/.claude/settings.json")
  done
  [ ${#parts[@]} -gt 0 ] || return 0
  jq -s -f "$REPO/scripts/merge-settings.jq" "${parts[@]}" >"$WORK/settings.json"
  if [ -f "$dst" ]; then
    if diff <(jq -S . "$dst") <(jq -S . "$WORK/settings.json"); then return; fi
    backup .claude/settings.json
  fi
  echo "write   ~/.claude/settings.json"
  [ "$DRY_RUN" = 1 ] || mkdir -p "$HOME/.claude"
  write_file "$dst" <"$WORK/settings.json"
}

post_install() {
  local layer
  for layer in "${LAYERS[@]}"; do
    [ -x "$layer/post-install.sh" ] || continue
    echo "run     $layer/post-install.sh"
    run "$layer/post-install.sh"
  done
}

main "$@"
