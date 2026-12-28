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
check /assets/bus-preview/bus-3d.html 301 "$origin/docs/assembly/"
check /assets/bus-preview/bus-3d 301 "$origin/docs/assembly/"
check /docs/overview/ordering/ 301 "$origin/docs/build/ordering/"
check /docs/overview/mounting-legs/ 301 "$origin/docs/build/mounting-legs/"
check /docs/overview/case-fit 301 "$origin/docs/verification/case-fit/"
check /docs/inbox/current-status/ 301 "$origin/docs/overview/current-status/"
check /docs/build/ordering/ 200
check /docs/verification/bench-acceptance/ 200
check /models/zudo-bus.stage.json 200
check /models/zudo-bus.glb 200
check /docs/components/records/c4749189/ 200
check /missing-doc-smoke-test/ 404
