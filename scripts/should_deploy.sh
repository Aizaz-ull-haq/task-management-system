#!/bin/sh
# Decides which pipeline deploys, so the two never deploy at the same time.
# Usage: should_deploy.sh github|jenkins      Prints true or false.
# Rule 1: deploy-target.txt in this commit names the one pipeline that deploys it.
# Rule 2: the commit must still be the newest one on main.
set -eu
target=$(tr -d '[:space:]' < deploy-target.txt)
case "$target" in
  github | jenkins) ;;
  *) echo "deploy-target.txt must contain github or jenkins" >&2; exit 1 ;;
esac
newest=$(git ls-remote https://github.com/Aizaz-ull-haq/task-management-system.git refs/heads/main | cut -f1)
[ -n "$newest" ] || { echo "Could not read the newest commit on main" >&2; exit 1; }
if [ "$target" != "$1" ]; then
  echo "This commit is deployed by $target, not $1" >&2; echo false
elif [ "$(git rev-parse HEAD)" != "$newest" ]; then
  echo "A newer commit is on main, so this one is not deployed" >&2; echo false
else
  echo true
fi
