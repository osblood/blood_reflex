#!/usr/bin/env bash
# The installed program as a real service, under hero_proc and with the real hero_router.
# First: make run. It stores one flow with a name of its own, runs it, and takes both away again.
set -euo pipefail
bin=${PATH_BIN:-$HOME/hero/bin}/hreflex
# blood_reflex, or hero_reflex where it took that place.
name=$("$bin" --version | cut -d" " -f1)
sockets=${PATH_SOCKETS:-$HOME/hero/var/sockets}/local
fail() { echo "WRONG: $*" >&2; exit 1; }
code() { local c=0; "$bin" "$@" >/dev/null 2>&1 || c=$?; echo $c; }
# call DOMAIN METHOD PARAMS: through the router, as every caller does. Gives the result.
call() {
  local got
  got=$(jq -nc --arg m "$2" --argjson p "$3" '{jsonrpc:"2.0",id:1,method:$m,params:$p}' |
    curl -sS -m 30 --unix-socket "$sockets/hero_router/rpc.sock" "http://x/local/$name/api/$1/rpc" -H 'Content-Type: application/json' --data-binary @-)
  jq -ce 'if .error then error(.error.message) else .result end' <<<"$got" || fail "$1.$2: $got"
}
await() { for _ in $(seq 100); do [ "$(call system system_ping '{}' 2>/dev/null)" = '"pong"' ] && return; sleep 0.1; done; fail "it does not answer through the router"; }

[ "$(code --status)" = 0 ] || fail "it does not run: make run"
[ "$(code --nonsense)" = 2 ] || fail "a wrong command is not 2"
await

flow="test_integration_$$"
text=$(printf 'flow %s "Of the integration test"\ninput n: int = 4\n\na = n * 2\nb = a + 1\noutput b\n' "$flow")
sid=$(call define flow_import "$(jq -nc --arg c "$text" '{req:{format:"hflow",content:$c,overwrite:true,note:""}}')" | jq -er .flow_sid)
trap 'call define flow_remove "$(jq -nc --arg s "$sid" "{flow_sid:\$s}")" >/dev/null 2>&1 || true' EXIT
run=$(call run run_flow "$(jq -nc --arg s "$sid" '{req:{flow_sid:$s}}')" | jq -er .run_sid)
state=$(call run run_wait "$(jq -nc --arg r "$run" '{req:{run_sid:$r,timeout_ms:20000}}')" | jq -r .status)
[ "$state" = succeeded ] || fail "the run ended $state"

"$bin" --restart >/dev/null; await
[ "$(call define flow_get "$(jq -nc --arg s "$sid" '{sid:$s}')" | jq -r .name)" = "$flow" ] || fail "the flow is gone after a restart"
[ "$(call run run_inspect "$(jq -nc --arg r "$run" '{run_sid:$r}')" | jq -r .run.status)" = succeeded ] || fail "the run is gone after a restart"

"$bin" --stop >/dev/null
[ ! -e "$sockets/$name/rpc_bin.sock" ] || fail "a stopped server left its socket"
[ "$(code --status)" = 3 ] || fail "--status of a stopped service is not 3"
"$bin" --start >/dev/null; await
echo "all good"
