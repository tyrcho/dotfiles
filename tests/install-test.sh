#!/usr/bin/env bash
# Runs install.sh in throwaway home folders. Needs jq, zsh and git.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
TMP="$(cd "$(mktemp -d)" && pwd -P)"
trap 'rm -rf "$TMP"' EXIT
export GIT_CONFIG_NOSYSTEM=1
unset XDG_CONFIG_HOME GIT_CONFIG_GLOBAL ZDOTDIR

main() {
  fresh_home
  second_run_changes_nothing
  dry_run_writes_nothing
  old_layout
  overlay
  local_files
  conflict
  home_checkout_refused
  echo "all tests passed"
}

fail() { echo "FAIL: $*" >&2; exit 1; }
check() { local label="$1"; shift; "$@" || fail "$label"; echo "ok: $label"; }
equal() { [ "$1" = "$2" ] || { echo "got '$1', expected '$2'" >&2; return 1; }; }
new_home() { export HOME="$TMP/$1"; mkdir -p "$HOME"; cp -R "$SRC" "$HOME/dotfiles"; }
snapshot() { (cd "$HOME" && find . -path ./dotfiles -prune -o \( -type f -exec cksum {} + \) -o -type l -exec ls -l {} + | sort); }
install() { "$HOME/dotfiles/install.sh" "$@" >"$TMP/log" 2>&1 || { cat "$TMP/log" >&2; return 1; }; }

fresh_home() {
  new_home fresh
  install perso
  check "file linked" equal "$(readlink "$HOME/.vimrc")" "$HOME/dotfiles/common/.vimrc"
  check "skill linked as a folder" test -L "$HOME/.claude/skills/github"
  check "codex reads CLAUDE.md" grep -q "Global Instructions" "$HOME/.codex/AGENTS.md"
  check "settings merged" jq -e '.model and .enabledPlugins and .hooks' "$HOME/.claude/settings.json" >/dev/null
  check "git alias active" equal "$(cd / && git config alias.amend)" "commit --amend --no-edit"
  git config --global user.email me@example.com
  check "git writes stay local" git -C "$HOME" grep --no-index -q me@example.com -- .gitconfig
  check "zsh loads the layers" equal "$(zsh -c 'source ~/.zshrc 2>/dev/null; whence -w obsidian')" "obsidian: function"
  check "no error in zsh startup" equal "$(zsh -c 'source ~/.zshrc' 2>&1)" ""
  mkdir -p "$TMP/bin" && printf '#!/bin/sh\n' >"$TMP/bin/fzf" && chmod +x "$TMP/bin/fzf"
  # shellcheck disable=SC2016 # expanded by zsh, not here
  check "shell started with arguments runs its command" equal \
    "$(PATH="$TMP/bin:$PATH" zsh -ic '"$0" "$@"' echo a b 2>/dev/null </dev/null)" "a b"
  check "ssh includes the layer" equal "$(head -1 "$HOME/.ssh/config")" "Include ~/.ssh/config.d/*.conf"
  check "ssh layer linked" test -e "$HOME/.ssh/config.d/perso.conf"
}

second_run_changes_nothing() {
  local before
  before="$(snapshot)"
  install perso
  check "second run changes nothing" equal "$(snapshot)" "$before"
}

dry_run_writes_nothing() {
  new_home dry
  install --dry-run perso
  check "dry run writes nothing" equal "$(snapshot)" ""
}

# The personal-laptop branch linked whole folders and .zshrc, .gitconfig from the repo root.
old_layout() {
  new_home old
  mkdir -p "$HOME/.claude" "$HOME/.ssh"
  ln -s "$HOME/dotfiles/.zshrc" "$HOME/.zshrc"
  ln -s "$HOME/dotfiles/.gitconfig" "$HOME/.gitconfig"
  ln -s "$HOME/dotfiles/.ssh/config" "$HOME/.ssh/config"
  ln -s "$HOME/dotfiles/.claude/rules" "$HOME/.claude/rules"
  ln -s "$HOME/dotfiles/common/.claude/hooks" "$HOME/.claude/hooks"
  printf '[user]\n\temail = old@example.com\n' >"$HOME/.gitconfig.local"
  echo mine >"$HOME/.vimrc"
  install perso
  check "old folder link replaced" test ! -L "$HOME/.claude/rules"
  check "live folder link replaced" test ! -L "$HOME/.claude/hooks"
  check "repo not modified" equal "$(git -C "$HOME" diff --no-index --stat "$SRC/common" "$HOME/dotfiles/common")" ""
  check "local files are not links" test ! -L "$HOME/.zshrc" -a ! -L "$HOME/.gitconfig" -a ! -L "$HOME/.ssh/config"
  check "email kept" equal "$(cd / && git config user.email)" "old@example.com"
  check "own file backed up" equal "$(cat "$HOME"/.dotfiles-backup/*/.vimrc)" "mine"
}

overlay() {
  new_home work
  mkdir -p "$HOME/work/common/.claude/rules/work" "$HOME/work/common/.config/zsh"
  echo rule >"$HOME/work/common/.claude/rules/work/team.md"
  echo 'extra_plugins=(aws)' >"$HOME/work/common/.config/zsh/05-work.zsh"
  echo '{"model":"other","permissions":{"allow":["Bash(jira:*)"]}}' >"$HOME/work/common/.claude/settings.json"
  echo 'export FROM_TOOL=1' >"$HOME/.zshrc"
  install --overlay "$HOME/work"
  check "overlay rule next to common ones" test -e "$HOME/.claude/rules/work/team.md" -a -e "$HOME/.claude/rules/writing-style.md"
  check "overlay wins on a single value" equal "$(jq -r .model "$HOME/.claude/settings.json")" "other"
  check "permissions are joined" jq -e '.permissions.allow | index("Bash(jira:*)") and index("Bash(git:*)")' "$HOME/.claude/settings.json" >/dev/null
  check "existing zshrc kept, plugin added" equal "$(zsh -c 'source ~/.zshrc 2>/dev/null; echo $FROM_TOOL ${plugins[(r)aws]}')" "1 aws"
  check "no perso layer" test ! -e "$HOME/.config/zsh/50-obsidian.zsh"
}

local_files() {
  new_home local
  mkdir -p "$HOME/work/common"
  echo .tmux.conf >"$HOME/work/common/local-files"
  echo mine >"$HOME/.tmux.conf"
  install --overlay "$HOME/work"
  check "listed file stays local" equal "$(cat "$HOME/.tmux.conf")" "mine"
  check "other files still linked" test -L "$HOME/.vimrc"
}

conflict() {
  export HOME="$TMP/work"
  echo x >"$HOME/work/common/.vimrc"
  if "$HOME/dotfiles/install.sh" --overlay "$HOME/work" >"$TMP/log" 2>&1; then fail "conflict accepted"; fi
  check "conflict named" grep -q '^\.vimrc$' "$TMP/log"
}

home_checkout_refused() {
  export HOME="$TMP/work/dotfiles"
  if "$HOME/install.sh" >"$TMP/log" 2>&1; then fail "install into the checkout accepted"; fi
  echo "ok: checkout used as home refused"
}

main
