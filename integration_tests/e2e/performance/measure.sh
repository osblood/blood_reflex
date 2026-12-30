#!/usr/bin/env bash
# Inside a box. Every line it prints is JSON.
#   measure.sh start WHO "COMMAND"             the router, then hero_reflex: how long until it answers, and what it takes at rest
#   measure.sh prepare WHO FLOWS               stores the flows
#   measure.sh run WHO CASE CONNECTIONS SECONDS  one run of load
#   measure.sh rest WHO SECONDS                what it keeps after the load
# hero_reflex has processors 2,3,10,11 (two whole cores), the router 5,7,13,15, the load 6,14, hero_proc 4,12.
set -euo pipefail
S=$HOME/hero/var/sockets/local/hero_router/rpc.sock
call() { jq -nc --arg m "$2" --argjson p "$3" '{jsonrpc:"2.0",id:1,method:$m,params:$p}' | curl -sS -m 60 --unix-socket "$S" "http://x/local/hero_reflex/api/$1/rpc" -H 'Content-Type: application/json' --data-binary @-; }
pid() { pgrep -o -x 'hero_reflex|hreflex'; }
ticks() { sed 's/.*) //' "/proc/$1/stat" | awk '{print $12 + $13}'; }
now() { date +%s%N; }
# own: what only this process has and no file can give back, also when swapped out. total: RSS. peak: the highest total.
mem() { awk '/^Rss:/ {r=$2} /^Private_Dirty:/ {o=$2} /^Swap:/ {o+=$2} /^VmHWM:/ {p=$2} /^Threads:/ {t=$2} END {if (r>p) p=r; printf "{\"own_mb\":%.1f,\"total_mb\":%.1f,\"peak_mb\":%.1f,\"threads\":%d}", o/1024, r/1024, p/1024, t}' "/proc/$1/smaps_rollup" "/proc/$1/status"; }
disk() { { du -cs --apparent-size "$HOME/hero/var/osis" "$HOME/hero/var/hero_reflex" "$HOME/reflex" 2>/dev/null | awk '/total/ {printf "%.1f", $1 / 1024}'; } || true; }
# What a case asks: sets d(omain), m(ethod), p(arams), and for `load` WANT, THEN_PATH and THEN_BODY.
pick() {
  local what=$1; unset WANT THEN_PATH THEN_BODY; m= d= p='{}'
  starts() { d=run m=run_flow p=$(jq -nc --arg f "$(cat "$HOME/$1.sid")" '{req:{flow_sid:$f}}'); export THEN_PATH=/local/hero_reflex/api/run/rpc THEN_BODY='{"jsonrpc":"2.0","id":2,"method":"run_wait","params":{"req":{"run_sid":"@","timeout_ms":20000}}}' WANT='"status":"succeeded"'; }
  case $what in
  ping) d=system m=system_ping ;;
  flow_get) d=define m=flow_get p=$(jq -nc --arg s "$(cat "$HOME/big.sid")" '{sid:$s}') ;;
  list) d=define m=flow_overview p='{"req":{"query":"test_perf_many","limit":100}}' ;;
  check) d=check m=check_document p=$(jq -c '{req:{format:"hflow",content:.req.content,save:false}}' "$HOME/big.import") WANT='"valid":true' ;;
  import) d=define m=flow_import p=$(cat "$HOME/math.import") WANT='"flow_sid"' ;;
  events) d=run m=run_events p=$(jq -nc --arg r "$(cat "$HOME/run.sid")" '{req:{run_sid:$r,limit:2000}}') ;;
  log_insert) d=logging m=log_insert p='{"entry":{"src":"test.perf","level":"info","message":"a line of the performance test"}}' ;;
  log_find) d=logging m=log_find p='{"query":{"src":"test.perf","limit":50}}' ;;
  run_*) starts "${what#run_}" ;;
  esac
  [ -z "${WANT:-}" ] || export WANT
}
# stability.sh reads this file for what stands above.
[ -z "${ONLY_NAMES:-}" ] || return 0
case $1 in
start)
  for _ in $(seq 100); do hero_proc system ping >/dev/null 2>&1 && break; sleep 0.1; done
  hero_proc -q service add router
  hero_proc -q service add-job router router --exec "exec taskset -c 5,7,13,15 /opt/hero/bin/hero_router --server" --restart always
  hero_proc -q service start router
  until curl -s -m 2 --unix-socket "$S" http://x/health >/dev/null; do sleep 0.05; done
  sleep 3; mkdir -p "$HOME/reflex"
  hero_proc -q service add reflex
  hero_proc -q service add-job reflex reflex --exec "exec taskset -c 2,3,10,11 /opt/hero/bin/$3" --restart never
  T=$(now); hero_proc -q service start reflex; end=$(($(date +%s) + 60))
  until [ "$(call system system_ping '{}' 2>/dev/null | jq -r .result 2>/dev/null)" = pong ]; do [ "$(date +%s)" -lt $end ] || { echo "it does not answer: $(call system system_ping '{}')" >&2; hero_proc service logs reflex -n 20 >&2; exit 1; }; sleep 0.01; done
  ms=$((($(now) - T) / 1000000)); sleep 8; P=$(pid); a=$(ticks "$P"); sleep 5; b=$(ticks "$P")
  mem "$P" | jq -c --arg w "$2" --argjson ms $ms --argjson c $((b - a)) --argjson f "$(stat -Lc %s "/proc/$P/exe")" '{step:"start", who:$w, start_ms:$ms, idle_cpu_percent:($c / 5), program_mb:($f / 1048576 | floor)} + .' ;;
prepare)
  flow() { jq -nc --arg c "$2" '{req:{format:"hflow",content:$c,overwrite:true,note:""}}' > "$HOME/$1.import"; call define flow_import "$(cat "$HOME/$1.import")" | jq -er '.result.flow_sid' > "$HOME/$1.sid" || { call define flow_import "$(cat "$HOME/$1.import")" >&2; exit 1; }; }
  flow math $'flow test_perf_math "Only sums"\ninput n: int = 4\n\na = n * 2\nb = a + 1\nc = b * a\nd = \'sum \' + string(c)\noutput d\n'
  calls=$'flow test_perf_calls "Twenty calls, one after the other"\n\nc0 = hero_proc.system.ping()\n'; for i in $(seq 19); do calls+=$"c$i = hero_proc.system.ping()"$'\n    after c'$((i - 1))$'\n'; done
  flow calls "$calls"$'output c19\n'
  flow each $'flow test_perf_each "Fifty rounds, eight at a time"\ninput n: int = 50\n\nxs = lists.range(n)\nout = each xs -> one(n=item)\n    parallel 8\n    mode collect\noutput k = size(out)\n\nflow one "One"\ninput n: int\np = hero_proc.system.ping()\nm = n + 1\n    after p\noutput m\n'
  big=$'flow test_perf_big "Sixty steps"\ninput n: int = 1\n\ns0 = n + 1\n'; for i in $(seq 59); do case $((i % 3)) in 0) big+="s$i = hero_proc.system.ping()"$'\n    after s'$((i - 1))$'\n' ;; 1) big+="s$i = s$((i / 3 * 3 == 0 ? 0 : i - 0 - 1)) == true ? $i : n"$'\n' ;; 2) big+="s$i = s$((i - 1)) + $i"$'\n' ;; esac; done
  flow big "$(sed -E 's/^s1 = .*/s1 = n + 1/' <<<"$big")"$'\noutput s59\n'
  for i in $(seq "$3"); do echo "$i"; done | xargs -P 8 -I{} bash -c 'jq -nc --arg c "$(printf "flow test_perf_many_{} \"One of many\"\ninput n: int = {}\n\na = n * 2\nb = a + {}\noutput b\n")" "{jsonrpc:\"2.0\",id:1,method:\"flow_import\",params:{req:{format:\"hflow\",content:\$c,overwrite:true,note:\"\"}}}" | curl -sS -m 60 --unix-socket "'"$S"'" http://x/local/hero_reflex/api/define/rpc --data-binary @- | jq -e .result.flow_sid >/dev/null'
  R=$(call run run_flow "$(jq -nc --arg f "$(cat "$HOME/each.sid")" '{req:{flow_sid:$f}}')" | jq -er .result.run_sid); echo "$R" > "$HOME/run.sid"
  got=$(call run run_wait "$(jq -nc --arg r "$R" '{req:{run_sid:$r,timeout_ms:20000}}')" | jq -r .result.status); [ "$got" = succeeded ] || { echo "the run ended $got" >&2; exit 1; }
  mem "$(pid)" | jq -c --arg w "$2" --argjson n "$3" --argjson d "$(disk)" '{step:"prepared", who:$w, flows:$n, disk_mb:$d} + .' ;;
run)
  who=$2 what=$3 conns=$4 secs=$5; pick "$what"
  P=$(pid) H=$(pgrep -o -f '^hero_proc --server') R=$(pgrep -o -x hero_router)
  a=$(ticks "$P") h=$(ticks "$H") r=$(ticks "$R")
  out=$(taskset -c 6,14 load "$S" "/local/hero_reflex/api/$d/rpc" "$(jq -nc --arg m "$m" --argjson p "$p" '{jsonrpc:"2.0",id:1,method:$m,params:$p}')" "$conns" "$secs") || { echo "$what: $out" >&2; exit 1; }
  b=$(ticks "$P") i=$(ticks "$H") q=$(ticks "$R")
  mem "$P" | jq -c --argjson o "$out" --arg w "$who" --arg c "$what" --argjson u $((b - a)) --argjson v $((i - h)) --argjson x $((q - r)) --argjson s "$secs" \
    '$o + {step:"run", who:$w, case:$c, cpu_us:(if $o.good > 0 then $u * 10000 / ($o.good * ($s + 0.5) / $s) else 0 end), cores:($u / 100 / ($s + 0.5)), proc_cores:($v / 100 / ($s + 0.5)), router_cores:($x / 100 / ($s + 0.5))} + .' ;;
rest)
  sleep "$3"; P=$(pid); a=$(ticks "$P"); sleep 5; b=$(ticks "$P")
  mem "$P" | jq -c --arg w "$2" --argjson c $((b - a)) --argjson d "$(disk)" '{step:"rest", who:$w, cpu_percent:($c / 5), disk_mb:$d} + .' ;;
esac
