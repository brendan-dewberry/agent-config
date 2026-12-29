#!/usr/bin/env bash
# Check an existing implementation worker without logging in or starting work.
set -eu -o pipefail
export PATH="$HOME/.local/bin:$PATH" GIT_TERMINAL_PROMPT=0

case "${1:-}" in
  dew-0[1-5]) ;;
  *) echo "Usage: check-worker.sh dew-0N [expected-agent-config-sha]" >&2; exit 2 ;;
esac
if [[ ${CODER_WORKSPACE_NAME:-} != "$1" || ${CODER:-} != true ]]; then
  echo "Run on the named Coder worker." >&2
  exit 2
fi

failed=0
check() {
  local name=$1
  shift
  if "$@" >/dev/null 2>&1; then
    printf 'ok    %s\n' "$name"
  else
    printf 'check %s\n' "$name"
    failed=1
  fi
}

check_connect() {
  timeout 15 t3 connect status --json | jq -e '.linked and .authenticated and (.revoked | not)'
}

check_subscription() {
  timeout 10 codex login status 2>&1 | grep '^Logged in using ChatGPT'
}

check_claude_subscription() {
  timeout 10 claude auth status --json |
    jq -e '.loggedIn == true and .authMethod == "claude.ai"'
}

config="$HOME/Repo/agent-config"
revision=$(git -C "$config" rev-parse HEAD)
cd "$HOME/project"
printf '%s  agent-config %s  redo %s\n' "$1" "$revision" "$(git rev-parse HEAD)"
df -h --output=size,avail,pcent "$HOME"
git status --short --branch
git log --branches --not --remotes --format='local commit %H' -n 5

if [[ -n ${2:-} ]]; then
  check 'agent-config revision' test "$revision" = "$2"
fi
check 'worker rules' test "$HOME/.agents/worker.md" -ef "$config/instructions/worker.md"
check 'personal Redo rules' test AGENTS.local.md -ef "$config/instructions/redo.md"
check 'slot tools' test "$HOME/.local/bin/workers" -ef "$config/tools/coder/workers"
for tool in bazel bazelisk; do
  check "$tool guard" test "$(command -v "$tool" || true)" -ef "$config/tools/coder/cloud-only"
done
check 'T3 name' test "$(timeout 10 t3 environment name 2>/dev/null || true)" = "$1"
check 'T3 Connect' check_connect
check 'Codex subscription' check_subscription
if command -v claude >/dev/null 2>&1; then
  check 'Claude subscription' check_claude_subscription
else
  echo 'check Claude CLI (missing)'
  failed=1
fi
check 'GitLab API' timeout 20 glab api --hostname gitlab.redo.builders projects/6 --silent
if origin=$(git remote get-url origin) && [[ ${origin%.git} == https://gitlab.redo.builders/redo/redoapp/product/redo ]]; then
  check 'GitLab main' timeout 25 git ls-remote --exit-code origin refs/heads/main
else
  echo 'check GitLab origin'
  failed=1
fi
check 'Cloud Buddy access' timeout 30 .agents/skills/cloud-buddy/scripts/buddy.sh doctor
exit "$failed"
