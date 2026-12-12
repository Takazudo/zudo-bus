#!/usr/bin/env bash
set -euo pipefail

origin=https://zudo-bus.zudolab.dev
check() {
  local path="$1" expected="$2" location="${3:-}" actual
  for delay in 0 1 2 4 8 16 32; do
    sleep "$delay"
    actual="$(curl --silent --show-error --max-time 12 --output /dev/null --write-out '%{http_code}:%{redirect_url}' "$origin$path" || true)"
    if [ "$actual" = "$expected:$location" ]; then
      printf '%s %s\n' "$expected" "$path"
      return 0
    fi
  done
  printf 'Expected %s:%s for %s, got %s\n' "$expected" "$location" "$path" "$actual" >&2
  return 1
}
check / 200
check /docs/assembly/ 200
check '/assets/bus-preview/bus-3d.html?ref=Q3' 307 "$origin/assets/bus-preview/bus-3d?ref=Q3"
check '/assets/bus-preview/bus-3d?ref=Q3' 200
check /docs/components/records/c4749189/ 200
check /missing-doc-smoke-test/ 404
