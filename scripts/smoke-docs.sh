#!/usr/bin/env bash
set -euo pipefail

origin=https://zudo-bus.zudolab.dev
check() {
  local path="$1" expected="$2" status
  for delay in 0 1 2 4 8 16 32; do
    sleep "$delay"
    status="$(curl --silent --show-error --max-time 12 --output /dev/null --write-out '%{http_code}' "$origin$path" || true)"
    if [ "$status" = "$expected" ]; then
      printf '%s %s\n' "$status" "$path"
      return 0
    fi
  done
  printf 'Expected %s for %s, got %s\n' "$expected" "$path" "$status" >&2
  return 1
}
check / 200
check /docs/assembly/ 200
check '/assets/bus-preview/bus-3d.html?ref=Q3' 200
check /docs/components/records/c4749189/ 200
check /missing-doc-smoke-test/ 404
