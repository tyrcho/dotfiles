#!/usr/bin/env bash
# Creates and configures GitHub repos and their GitLab replicas with Terraform.
#
# Usage: ./repos.sh plan | apply | secrets
#
#   plan      Show what would change.
#   apply     Change it, after you confirm.
#   secrets   Store the GITLAB_TOKEN secret in each GitHub repo. Run it after the first apply and after a token change.
#             Terraform doesn't do it because the GitHub provider would write the token to the state in clear text.
#
# Needs terraform 1.11 or later, gh (logged in) and jq.
#
# List the projects in ~/.config/repos/projects.tfvars (see projects.example.tfvars). The state is in
# ~/.local/state/repos/, outside this public repo, and holds no token. If it is lost, set import_github and
# import_gitlab for each project and apply again.
#
# Tokens come from the environment, or from the macOS keychain. Store each one once (the value is prompted, not echoed):
#   security add-generic-password -U -a "$USER" -s GITLAB_TOKEN -w          # GitLab, scope api: used by Terraform only
#   security add-generic-password -U -a "$USER" -s GITLAB_MIRROR_TOKEN -w   # GitLab, scope write_repository: the secret
#   security add-generic-password -U -a "$USER" -s GITHUB_STATUS_TOKEN -w   # GitHub, "Commit statuses: write": optional
# GitHub itself uses your gh login.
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
  [[ -f "$PROJECTS" ]] || die "missing $PROJECTS: copy projects.example.tfvars there"
  GITLAB_TOKEN="$(token GITLAB_TOKEN)"
  GITHUB_TOKEN="$(gh auth token)"
  TF_VAR_github_owner="$(gh api user --jq .login)"
  export GITLAB_TOKEN GITHUB_TOKEN TF_VAR_github_owner
  status_token="$(read_token GITHUB_STATUS_TOKEN)"
  [[ -z "$status_token" ]] || export TF_VAR_github_status_token="$status_token"
  init
  terraform "$1" -var-file="$PROJECTS"
}

store_secrets() {
  local mirror_token owner names name
  mirror_token="$(token GITLAB_MIRROR_TOKEN)"
  owner="$(gh api user --jq .login)"
  init
  names="$(terraform output -json projects | jq -r '.[]')"
  for name in $names; do
    printf '%s' "$mirror_token" | gh secret set GITLAB_TOKEN --repo "$owner/$name"
  done
}

init() {
  umask 077
  mkdir -p "$STATE_DIR"
  terraform init -input=false -backend-config="path=$STATE_DIR/terraform.tfstate" >/dev/null
}

token() {
  local value
  value="$(read_token "$1")"
  [[ -n "$value" ]] || die "missing $1: see the top of $0"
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
