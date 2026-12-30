#!/usr/bin/env bash
# Creates and configures GitHub repos and their GitLab replicas with Terraform. See README.md for the setup.
#
# Usage: ./repos.sh plan | apply | secrets
#
# Tokens come from the environment, or from the macOS keychain. GitHub itself uses your gh login.
set -euo pipefail

readonly PROJECTS="${REPOS_PROJECTS:-$HOME/.config/repos/projects.tfvars}"
readonly STATE_DIR="${REPOS_STATE_DIR:-$HOME/.local/state/repos}"

main() {
  cd "$(dirname "$(realpath "$0")")"
  case "${1:-}" in
    plan | apply) run_terraform "$1" ;;
    secrets) store_secrets ;;
    *) echo "Usage: $0 plan | apply | secrets" >&2; exit 2 ;;
  esac
}

run_terraform() {
  local status_token
  checked_owner >/dev/null
  GITLAB_TOKEN="$(token GITLAB_TOKEN)"
  GITHUB_TOKEN="$(gh auth token)"
  export GITLAB_TOKEN GITHUB_TOKEN
  status_token="$(read_token GITHUB_STATUS_TOKEN)"
  [[ -z "$status_token" ]] || export TF_VAR_github_status_token="$status_token"
  init
  terraform "$1" -var-file="$PROJECTS"
}

# Terraform doesn't do this because the GitHub provider would write the token to the state in clear text.
store_secrets() {
  local mirror_token owner names name
  owner="$(checked_owner)"
  mirror_token="$(token GITLAB_MIRROR_TOKEN)"
  init
  names="$(terraform output -json projects | jq -r '.[]')"
  for name in $names; do
    printf '%s' "$mirror_token" | gh secret set GITLAB_MIRROR_TOKEN --repo "$owner/$name"
  done
}

# Prints github_owner from the projects file. Stops if gh uses another account, for example the work one.
checked_owner() {
  local owner login
  [[ -f "$PROJECTS" ]] || die "missing $PROJECTS: copy projects.example.tfvars there"
  owner="$(sed -nE 's/^[[:space:]]*github_owner[[:space:]]*=[[:space:]]*"([^"]+)".*/\1/p' "$PROJECTS")"
  [[ -n "$owner" ]] || die "missing github_owner in $PROJECTS"
  login="$(gh api user --jq .login)"
  [[ "$login" == "$owner" ]] || die "gh uses the account $login, not $owner: run gh auth switch --user $owner"
  printf '%s' "$owner"
}

init() {
  umask 077
  mkdir -p "$STATE_DIR"
  terraform init -input=false -backend-config="path=$STATE_DIR/terraform.tfstate" >/dev/null
}

token() {
  local value
  value="$(read_token "$1")"
  [[ -n "$value" ]] || die "missing $1: see README.md"
  printf '%s' "$value"
}

read_token() {
  if [[ -n "${!1:-}" ]]; then
    printf '%s' "${!1}"
  else
    security find-generic-password -a "$USER" -s "$1" -w 2>/dev/null || true
  fi
}

die() {
  echo "ERROR: $*" >&2
  exit 1
}

main "$@"
