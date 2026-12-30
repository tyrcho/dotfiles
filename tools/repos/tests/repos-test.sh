#!/usr/bin/env bash
# Checks the secret that repos.sh stores, and that it stops when gh uses another account than github_owner. gh and terraform are fake.
set -euo pipefail
REPOS="$(cd "$(dirname "$0")/.." && pwd -P)/repos.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export PATH="$TMP/bin:$PATH" CALLS="$TMP/calls" REPOS_PROJECTS="$TMP/projects.tfvars" REPOS_STATE_DIR="$TMP/state"
export GITLAB_TOKEN=fake GITLAB_MIRROR_TOKEN=fake GITHUB_STATUS_TOKEN=fake

main() {
  fake_commands
  echo 'github_owner = "me" # comment' >"$REPOS_PROJECTS"
  for command in plan apply secrets; do
    accepts "$command" me
    refuses "$command" someone-else "gh uses the account someone-else"
  done
  stores_the_mirror_token
  echo 'projects = {}' >"$REPOS_PROJECTS"
  refuses plan me "missing github_owner"
}

fake_commands() {
  mkdir "$TMP/bin"
  cat >"$TMP/bin/gh" <<'SH'
#!/bin/sh
case "$1" in
  api) echo "$FAKE_LOGIN" ;;
  auth) echo fake ;;
  *) echo "gh $*" >>"$CALLS" ;;
esac
SH
  cat >"$TMP/bin/terraform" <<'SH'
#!/bin/sh
echo "terraform $*" >>"$CALLS"
[ "$1" != output ] || echo '["my-app"]'
SH
  chmod +x "$TMP/bin/"*
}

accepts() {
  : >"$CALLS"
  FAKE_LOGIN="$2" "$REPOS" "$1" >"$TMP/log" 2>&1 || fail "$1 refused the right account"
  [[ -s "$CALLS" ]] || fail "$1 did nothing"
  echo "ok: $1 accepts the right account"
}

stores_the_mirror_token() {
  accepts secrets me
  grep -qx "gh secret set GITLAB_MIRROR_TOKEN --repo me/my-app" "$CALLS" || fail "secrets used another name or repo"
  echo "ok: secrets stores GITLAB_MIRROR_TOKEN"
}

refuses() {
  : >"$CALLS"
  ! FAKE_LOGIN="$2" "$REPOS" "$1" >"$TMP/log" 2>&1 || fail "$1 ran, expected: $3"
  grep -q "$3" "$TMP/log" || fail "$1 gave no message: $3"
  [[ ! -s "$CALLS" ]] || fail "$1 made calls before it stopped"
  echo "ok: $1 stops: $3"
}

fail() { echo "FAIL: $*" >&2; cat "$TMP/log" >&2; exit 1; }

main
