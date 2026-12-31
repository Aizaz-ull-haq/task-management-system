#!/bin/sh
# Waits until the site is healthy AND runs the expected version.
# Usage: verify.sh URL EXPECTED_VERSION
set -eu
attempt=1
while [ "$attempt" -le 60 ]; do
  answer=$(curl -s -m 10 "$1/health" || true)
  echo "Attempt $attempt: $(printf '%s' "$answer" | head -c 200)"
  case "$answer" in
    *'"status":"ok"'*"\"version\":\"$2\""*) echo "Verified: $1 runs $2"; exit 0 ;;
  esac
  attempt=$((attempt + 1)); sleep 5
done
echo "The site did not become healthy with version $2" >&2
exit 1
