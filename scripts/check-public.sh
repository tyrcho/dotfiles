#!/usr/bin/env bash
# This repo is public: fail if a tracked file holds employer content or something that looks like a secret.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

WORK_CONTENT='(?i)datadog|ddoghq|_ddog\b|ddbuild|dogweb|dd-source|dogpark|\bclobs\b|/Users/michel\.daviot|\.atlassian\.net'
SECRETS='gh[pousr]_[A-Za-z0-9]{30}|github_pat_[A-Za-z0-9_]{30}|glpat-[A-Za-z0-9_-]{20}|xox[abprs]-[A-Za-z0-9-]{10}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|sk-[A-Za-z0-9_-]{30}|-----BEGIN [A-Z ]*PRIVATE KEY'

status=0
scan() { # label, pattern
  if git grep -nIP -e "$2" -- . ':!scripts/check-public.sh'; then
    echo "^ $1 found" >&2
    status=1
  fi
}
scan "work content" "$WORK_CONTENT"
scan "possible secret" "$SECRETS"
[ $status = 0 ] && echo "ok: nothing private found"
exit $status
